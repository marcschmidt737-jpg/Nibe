"""Coordinated reads for the selected NIBE register set."""

from __future__ import annotations

import asyncio
import logging
import math
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from types import MappingProxyType
from typing import Mapping

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util
from modbus_connection import ModbusError, ModbusUnit

from .const import (
    CONF_DHW_RUNTIME_OFFSET,
    CONF_RUNTIME_OFFSET,
    CONF_WORD_ORDER,
    DEFAULT_UPDATE_SECONDS,
    DOMAIN,
    FILTER_ALARM_CODE,
    HOT_WATER_MODES,
    VENTILATION_MODES,
    DeviceKey,
    RegisterType,
)
from .modbus import (
    RegisterDecodeError,
    RegisterReading,
    build_read_plan,
    decode_words,
    read_block,
)
from .registers import (
    CURVE_LIMITS, CURVE_POINTS, DHW_TEMPERATURES, REGISTERS, REGISTERS_BY_KEY, RegisterSpec,
)

LOGGER = logging.getLogger(__name__)
# H206 is an input command. Read it only to verify an explicit write.
POLL_REGISTERS = tuple(spec for spec in REGISTERS if spec.key != "room_target")
# Keep a missing I1493 from taking out the I1489/I1491 lifetime counters.
DHW_RUNTIME = REGISTERS_BY_KEY["compressor_runtime_dhw"]
READ_PLAN = (
    build_read_plan(tuple(s for s in POLL_REGISTERS if s != DHW_RUNTIME))
    + build_read_plan((DHW_RUNTIME,))
    + build_read_plan(CURVE_LIMITS)
)
AUTO_ROOM_TARGET_C = 20
CUSTOM_CURVE_PLAN = build_read_plan(CURVE_POINTS)
ALARM_RESET_REGISTER = 22
CONTROL_MODES = {56: HOT_WATER_MODES, 104: VENTILATION_MODES}
DHW_ADDRESSES = frozenset(spec.address for spec in DHW_TEMPERATURES)
# (lower, upper, minimum gap in tenths). The observed normal stop must
# exceed the low stop by more than 1 °C. Never adjust a neighbour implicitly.
DHW_LIMITS = (
    (60, 59, 1), (59, 58, 1),
    (64, 63, 11), (63, 62, 1), (64, 62, 10),
    (60, 64, 1), (59, 63, 1), (58, 62, 1),
)
# Bounds are in signed raw register units, before applying the CSV divisor.
CONTROL_WRITE_RANGES = {
    26: (0, 15),
    30: (-10, 10),
    119: (1, 24),
    140: (-400, 200),
    141: (10, 250),
    202: (0, 1),
    206: (160, 250),
    210: (0, 60),
    697: (1, 1),
    1069: (0, 1),
    1070: (0, 1),
    1021: (0, 100),
    1022: (0, 100),
    1023: (0, 100),
    1024: (0, 100),
    1025: (1, 100),
    1038: (0, 100),
    1039: (0, 100),
    1040: (0, 100),
    1041: (0, 100),
    1042: (1, 100),
    1044: (2, 10),
    **{address: (50, 700) for address in DHW_ADDRESSES},
}
CONTROL_REGISTERS: dict[int, RegisterSpec] = {
    spec.address: spec
    for spec in REGISTERS
    if spec.register_type == RegisterType.HOLDING
    and spec.device in (DeviceKey.VVM, DeviceKey.ERS)
    and (spec.address in CONTROL_WRITE_RANGES or spec.address in CONTROL_MODES)
}


def dhw_bounds(address: int, values: Mapping[int, int]) -> tuple[int, int]:
    """Constrain one setting using actual adjacent temperatures in tenths."""
    low, high = CONTROL_WRITE_RANGES[address]
    for lower, upper, gap in DHW_LIMITS:
        if address == lower:
            high = min(high, values[upper] - gap)
        elif address == upper:
            low = max(low, values[lower] + gap)
    # Keep fractional values read from older configurations intact. Round
    # only the allowed write interval inward to whole degrees.
    return ((low + 9) // 10) * 10, (high // 10) * 10


def setting_raw_value(spec: RegisterSpec, value: float) -> int:
    """Validate a displayed value and return whole units at the register scale."""
    if (
        spec.register_type != RegisterType.HOLDING
        or CONTROL_REGISTERS.get(spec.address) != spec
        or spec.address not in CONTROL_WRITE_RANGES
    ):
        raise HomeAssistantError("Dieses NIBE-Register ist kein freigegebenes Zahlenfeld.")
    low, high = CONTROL_WRITE_RANGES[spec.address]
    if (
        type(value) not in (int, float)
        or not low / spec.divisor <= value <= high / spec.divisor
    ):
        raise HomeAssistantError("Wert außerhalb des zulässigen NIBE-Einstellbereichs.")
    scaled = value * spec.divisor
    raw = round(scaled)
    if spec.address in DHW_ADDRESSES and raw % spec.divisor:
        raise HomeAssistantError("Brauchwassertemperaturen nur in ganzen Grad eingeben.")
    if not math.isclose(scaled, raw, rel_tol=0, abs_tol=1e-8):
        raise HomeAssistantError("Ungültige Schrittweite für diese NIBE-Einstellung.")
    return raw


@dataclass(frozen=True, slots=True)
class DailyRuntime:
    """Paired controller counters for one local day, unaffected by calibration."""

    since: str
    initial_hours: int
    initial_starts: int
    hours: int
    starts: int
    word_order: str

    @property
    def elapsed_hours(self) -> int:
        return self.hours - self.initial_hours

    @property
    def new_starts(self) -> int:
        return self.starts - self.initial_starts


@dataclass(frozen=True, slots=True)
class NibeSnapshot:
    """Values from one update cycle."""

    readings: Mapping[str, RegisterReading]
    updated_at: datetime
    failed_blocks: tuple[str, ...] = ()
    daily_runtime: DailyRuntime | None = None


class NibeCoordinator(DataUpdateCoordinator[NibeSnapshot]):
    """Read selected register blocks once for all NIBE entities."""

    # Session-local feedback for climate only. Never populate the number box.
    last_room_target: float | None = None

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        unit: ModbusUnit,
    ) -> None:
        self.entry = entry
        self.unit = unit
        self._filter_reset_lock = asyncio.Lock()
        self._control_lock = asyncio.Lock()
        self._runtime_store = Store(
            hass, 1, f"{DOMAIN}_{entry.entry_id}_daily_runtime"
        )
        self._daily_runtime: DailyRuntime | None = None
        self._runtime_loaded = False
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_UPDATE_SECONDS),
        )

    async def _async_update_data(self) -> NibeSnapshot:
        """Read each contiguous input/holding block and isolate block failures."""
        readings: dict[str, RegisterReading] = {}
        failures: list[str] = []
        successful_blocks = 0
        word_order = self.entry.options.get(CONF_WORD_ORDER, "little")

        for block in READ_PLAN + CUSTOM_CURVE_PLAN:
            if block in CUSTOM_CURVE_PLAN and readings["heating_curve"].value != 0:
                continue
            block_name = f"{block.register_type.value}:{block.start}+{block.count}"
            try:
                words = await read_block(self.unit, block)
                if len(words) != block.count:
                    raise RegisterDecodeError(
                        f"Expected {block.count} words, received {len(words)}"
                    )
                successful_blocks += 1
            except (ModbusError, OSError, TimeoutError, RegisterDecodeError) as err:
                failures.append(block_name)
                LOGGER.warning("NIBE register block %s failed: %s", block_name, err)
                for spec in block.specs:
                    readings[spec.key] = RegisterReading(
                        spec=spec,
                        raw_words=(),
                        raw_value=None,
                        value=None,
                        error=str(err),
                    )
                continue

            for spec in block.specs:
                offset = spec.address - block.start
                raw_words = tuple(words[offset : offset + spec.width])
                try:
                    raw_value, value = decode_words(
                        spec, raw_words, word_order=word_order
                    )
                except RegisterDecodeError as err:
                    LOGGER.warning("NIBE register %s could not be decoded: %s", spec.key, err)
                    readings[spec.key] = RegisterReading(
                        spec=spec,
                        raw_words=raw_words,
                        raw_value=None,
                        value=None,
                        error=str(err),
                    )
                    continue
                if raw_value in spec.invalid_raw_values:
                    error = f"NIBE returned invalid raw value {raw_value}"
                    LOGGER.warning("NIBE register %s: %s", spec.key, error)
                    readings[spec.key] = RegisterReading(
                        spec=spec,
                        raw_words=raw_words,
                        raw_value=raw_value,
                        value=None,
                        error=error,
                    )
                    continue
                readings[spec.key] = RegisterReading(
                    spec=spec,
                    raw_words=raw_words,
                    raw_value=raw_value,
                    value=value,
                )

        if successful_blocks == 0:
            raise UpdateFailed("No NIBE register block could be read")
        updated_at = dt_util.now()
        day = await self._async_daily_runtime(readings, updated_at, word_order)
        return NibeSnapshot(
            readings=MappingProxyType(readings),
            updated_at=updated_at,
            failed_blocks=tuple(failures),
            daily_runtime=day,
        )

    async def _async_daily_runtime(
        self,
        readings: Mapping[str, RegisterReading],
        now: datetime,
        word_order: str,
    ) -> DailyRuntime | None:
        """Use the first valid counter pair of the local day as the baseline."""
        runtime = readings["compressor_runtime"]
        starts = readings["compressor_starts"]
        if (
            runtime.error or starts.error
            or runtime.raw_value is None or starts.raw_value is None
        ):
            return None

        if not self._runtime_loaded:
            try:
                stored = await self._runtime_store.async_load()
                if isinstance(stored, dict):
                    restored = DailyRuntime(**stored)
                    if (
                        isinstance(restored.since, str)
                        and 0 <= restored.initial_hours <= restored.hours
                        and 0 <= restored.initial_starts <= restored.starts
                    ):
                        self._daily_runtime = restored
            except (TypeError, ValueError, OSError, HomeAssistantError):
                LOGGER.warning("Could not restore NIBE daily runtime, starting a new interval")
            self._runtime_loaded = True

        previous = self._daily_runtime
        hours = runtime.raw_value
        count = starts.raw_value
        if (
            previous is None
            or previous.since[:10] != now.date().isoformat()
            or previous.word_order != word_order
            or hours < previous.hours
            or count < previous.starts
        ):
            day = DailyRuntime(now.isoformat(), hours, count, hours, count, word_order)
        else:
            day = DailyRuntime(
                previous.since, previous.initial_hours, previous.initial_starts,
                hours, count, word_order,
            )

        if day != previous:
            try:
                await self._runtime_store.async_save(asdict(day))
            except (OSError, HomeAssistantError):
                LOGGER.warning("Could not persist NIBE daily runtime")
            self._daily_runtime = day
        return day

    @property
    def runtime_offset(self) -> int:
        """Return the absolute local adjustment in hours."""
        return int(self.entry.options.get(CONF_RUNTIME_OFFSET, 0))

    @property
    def dhw_runtime_offset(self) -> int:
        """Local adjustment for I1493 alone."""
        return int(self.entry.options.get(CONF_DHW_RUNTIME_OFFSET, 0))

    @property
    def alarm_codes(self) -> dict[str, int]:
        """Only report alarm numbers read successfully in this snapshot."""
        codes: dict[str, int] = {}
        if self.data is not None and self.last_update_success:
            for key in ("alarm_number", "alarm_number_general"):
                reading = self.data.readings.get(key)
                if (
                    reading is not None
                    and not reading.error
                    and reading.raw_value is not None
                    and reading.raw_value >= 0
                ):
                    codes[str(reading.spec.address)] = reading.raw_value
        return codes

    @staticmethod
    def _only_filter_alarm(codes: tuple[int, ...]) -> bool:
        """Both alarm slots must be present, with no other alarm code."""
        return (
            len(codes) == 2
            and FILTER_ALARM_CODE in codes
            and all(code in (0, FILTER_ALARM_CODE) for code in codes)
        )

    @property
    def filter_reset_available(self) -> bool:
        """The generic reset must never be exposed as an unrestricted action."""
        return self._only_filter_alarm(tuple(self.alarm_codes.values()))

    async def async_reset_filter_alarm(self) -> None:
        """Pulse H22 only for an isolated filter reminder. Never retry a reset."""
        if self._filter_reset_lock.locked() or not self.filter_reset_available:
            raise HomeAssistantError(
                "Filterreset gesperrt. Es muss ausschließlich die Filtermeldung 222 "
                "anstehen und es darf kein Reset laufen."
            )
        async with self._filter_reset_lock:
            try:
                # Match the NIBE reset edge used by Home Assistant. Recheck
                # directly before each write, even on a service call.
                for value in (0, 1):
                    codes = await self.unit.read_input_registers(1975, 2)
                    if not self._only_filter_alarm(tuple(codes)):
                        raise HomeAssistantError(
                            "Reset gestoppt. I1975 und I1976 melden keinen eindeutigen Filteralarm 222."
                        )
                    await self.unit.write_register(ALARM_RESET_REGISTER, value)
            except (ModbusError, OSError, TimeoutError) as err:
                raise HomeAssistantError(
                    "Filterreset nicht bestätigt. Bitte die Alarme am Regler prüfen."
                ) from err
            finally:
                await self.async_request_refresh()

    async def async_write_control_register(self, address: int, value: int) -> None:
        """Allow only explicitly supported holding addresses and values."""
        if type(address) is not int or address not in CONTROL_REGISTERS:
            raise HomeAssistantError(f"Writing NIBE holding register {address} is disabled")
        if type(value) is not int:
            raise HomeAssistantError("NIBE controls require an integer")
        if address in DHW_ADDRESSES and value % CONTROL_REGISTERS[address].divisor:
            raise HomeAssistantError("Brauchwassertemperaturen nur in ganzen Grad eingeben.")
        if address in CONTROL_MODES:
            if value not in CONTROL_MODES[address]:
                raise HomeAssistantError(f"Invalid NIBE mode {value} for register {address}")
        else:
            minimum, maximum = CONTROL_WRITE_RANGES[address]
            if not minimum <= value <= maximum:
                raise HomeAssistantError(
                    f"NIBE holding register {address} requires {minimum}–{maximum}"
                )

        # A selector and its climate/boiler counterpart can target the same
        # address. Never interleave a second write with the first readback.
        if address in (202, 206):
            try:
                async with self._control_lock:
                    await self._async_write_room_control(address, value)
            finally:
                # The first command may have succeeded even if the second failed.
                await self.async_request_refresh()
            return
        async with self._control_lock:
            if address in DHW_ADDRESSES:
                await self._async_check_temperatures(address, value)
            await self._async_write_and_verify(CONTROL_REGISTERS[address], value)
        await self.async_request_refresh()

    async def _async_write_room_control(self, address: int, value: int) -> None:
        """Serialize target changes and both thermostat transitions."""
        influence = CONTROL_REGISTERS[202]
        target = CONTROL_REGISTERS[206]
        try:
            mode = tuple(await self.unit.read_holding_registers(202, 1))
        except (ModbusError, OSError, TimeoutError) as err:
            raise HomeAssistantError("Raumeinfluss konnte nicht geprüft werden.") from err
        if address == 202 and mode == (value,):
            # Already in the requested mode. Preserve any manual setpoint.
            return
        if address == 202 and value == 1:
            if mode != (0,):
                raise HomeAssistantError("Raumeinfluss ist nicht eindeutig. Heizen nicht aktiviert.")
            bt50 = REGISTERS_BY_KEY["room_sensor_1_1"]
            try:
                words = await self.unit.read_input_registers(bt50.address, bt50.width)
                raw_bt50, temperature = decode_words(bt50, tuple(words))
            except (ModbusError, OSError, TimeoutError, RegisterDecodeError) as err:
                raise HomeAssistantError("BT50 konnte nicht gelesen werden.") from err
            if raw_bt50 in bt50.invalid_raw_values or not 16 <= temperature <= 25:
                raise HomeAssistantError("BT50 muss zum Start der Raumregelung 16 bis 25 °C liefern.")
            raw = setting_raw_value(target, temperature)
            self.last_room_target = None
            await self._async_write_and_verify(influence, 1)
            try:
                await self._async_write_and_verify(target, raw)
            except HomeAssistantError as err:
                raise HomeAssistantError(
                    "Raumeinfluss aktiv, BT50-Sollwert unbestätigt. Bitte am Regler prüfen."
                ) from err
            self.last_room_target = raw / target.divisor
            return
        if mode != (1,):
            raise HomeAssistantError("Raumtemperatur Soll benötigt aktiven Raumeinfluss.")

        raw = setting_raw_value(target, AUTO_ROOM_TARGET_C) if address == 202 else value
        self.last_room_target = None
        try:
            await self._async_write_and_verify(target, raw)
        except HomeAssistantError as err:
            if address == 202:
                raise HomeAssistantError(
                    "20 °C nicht bestätigt. Wechsel auf Auto abgebrochen. Bitte am Regler prüfen."
                ) from err
            raise
        self.last_room_target = raw / target.divisor
        if address == 202:
            try:
                await self._async_write_and_verify(influence, 0)
            except HomeAssistantError as err:
                raise HomeAssistantError(
                    "20 °C bestätigt. Umschaltung auf Auto unbestätigt. Bitte am Regler prüfen."
                ) from err

    async def _async_check_temperatures(self, address: int, value: int) -> None:
        """Check live dependencies inside the write lock, even on service calls."""
        try:
            values = {}
            for base in (58, 62):
                words = await self.unit.read_holding_registers(base, 3)
                if len(words) != 3 or any(type(w) is not int or not 50 <= w <= 700 for w in words):
                    raise HomeAssistantError("Ungültige Brauchwassertemperaturen. Änderung gesperrt.")
                values.update(enumerate(words, base))
        except (ModbusError, OSError, TimeoutError) as err:
            raise HomeAssistantError("NIBE konnte die Freigabe nicht prüfen.") from err
        low, high = dhw_bounds(address, values)
        if not low <= value <= high:
            raise HomeAssistantError(
                f"Brauchwasser H{address} muss zu den anderen Stufen passen "
                f"({low / 10:.1f} bis {high / 10:.1f} °C)."
            )

    async def _async_write_and_verify(self, spec: RegisterSpec, value: int) -> None:
        """Perform one previously validated write and verify its raw value."""
        address = spec.address
        LOGGER.info("Writing NIBE holding register %s value %s", address, value)
        try:
            # Sign-extend negative s8 offsets and s16 temperatures to one word.
            await self.unit.write_register(address, value & 0xFFFF)
            readback = await self.unit.read_holding_registers(address, 1)
            actual, _ = decode_words(spec, tuple(readback))
        except (ModbusError, OSError, TimeoutError, RegisterDecodeError) as err:
            raise HomeAssistantError(
                f"NIBE holding register {address} write/readback failed"
            ) from err
        if actual != value:
            raise HomeAssistantError(
                f"NIBE holding register {address} readback did not match"
            )
