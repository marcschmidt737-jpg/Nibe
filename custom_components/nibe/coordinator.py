"""Coordinated reads for the selected NIBE register set."""

from __future__ import annotations

import logging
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
    CONF_ENABLE_VERIFIED_CONTROLS,
    CONF_RUNTIME_OFFSET,
    CONF_WORD_ORDER,
    DEFAULT_UPDATE_SECONDS,
    DOMAIN,
    WRITE_OPTIONS,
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
from .registers import REGISTERS, RegisterSpec

LOGGER = logging.getLogger(__name__)
READ_PLAN = build_read_plan(REGISTERS)
CONTROL_WRITE_RANGES = {
    56: (0, 2),
    104: (0, 4),
    119: (1, 24),
    225: (30, 120),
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
}
CONTROL_REGISTERS: dict[int, RegisterSpec] = {
    spec.address: spec
    for spec in REGISTERS
    if spec.register_type == RegisterType.HOLDING and spec.address in CONTROL_WRITE_RANGES
}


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

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        unit: ModbusUnit,
    ) -> None:
        self.entry = entry
        self.unit = unit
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

        for block in READ_PLAN:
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

    def writes_enabled(self, device: DeviceKey) -> bool:
        """ERS controls are always available. Only VVM has an access switch."""
        if device == DeviceKey.ERS:
            return True
        key = WRITE_OPTIONS.get(device)
        if key is None:
            return False
        options = self.entry.options
        return options.get(key, options.get(CONF_ENABLE_VERIFIED_CONTROLS, False)) is True

    async def async_write_control_register(self, address: int, value: int) -> None:
        """Resolve the owner from the holding address for every write."""
        spec = CONTROL_REGISTERS.get(address)
        if spec is None or not self.writes_enabled(spec.device):
            raise HomeAssistantError(f"Writing NIBE holding register {address} is disabled")
        minimum, maximum = CONTROL_WRITE_RANGES[address]
        if type(value) is not int or not minimum <= value <= maximum:
            raise HomeAssistantError(
                f"NIBE holding register {address} requires {minimum}–{maximum}"
            )

        LOGGER.info("Writing NIBE holding register %s value %s", address, value)
        try:
            await self.unit.write_register(address, value)
            readback = await self.unit.read_holding_registers(address, 1)
        except (ModbusError, OSError, TimeoutError) as err:
            raise HomeAssistantError(
                f"NIBE holding register {address} write/readback failed"
            ) from err
        if len(readback) != 1 or readback[0] != value:
            raise HomeAssistantError(
                f"NIBE holding register {address} readback did not match"
            )
        await self.async_request_refresh()
