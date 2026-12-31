"""Coordinated reads for the selected NIBE register set."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from types import MappingProxyType
from typing import Mapping

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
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
    1043: (0, 10),
}
CONTROL_REGISTERS: dict[int, RegisterSpec] = {
    spec.address: spec
    for spec in REGISTERS
    if spec.register_type == RegisterType.HOLDING and spec.address in CONTROL_WRITE_RANGES
}


@dataclass(frozen=True, slots=True)
class NibeSnapshot:
    """Values from one update cycle."""

    readings: Mapping[str, RegisterReading]
    updated_at: datetime
    failed_blocks: tuple[str, ...] = ()
    thermal_energy_since_setup_kwh: float = 0.0
    electrical_energy_since_setup_kwh: float = 0.0
    energy_tracking_started_at: str | None = None
    energy_tracking_ready: bool = False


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
        self._energy_store = Store(
            hass, 1, f"{DOMAIN}_{entry.entry_id}_energy_tracking"
        )
        self._energy_tracker: dict[str, object] | None = None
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
        updated_at = datetime.now().astimezone()
        thermal_kwh, electrical_kwh, started_at, tracking_ready = (
            await self._async_update_energy_tracker(readings, updated_at)
        )
        return NibeSnapshot(
            readings=MappingProxyType(readings),
            updated_at=updated_at,
            failed_blocks=tuple(failures),
            thermal_energy_since_setup_kwh=thermal_kwh,
            electrical_energy_since_setup_kwh=electrical_kwh,
            energy_tracking_started_at=started_at,
            energy_tracking_ready=tracking_ready,
        )

    async def _async_update_energy_tracker(
        self,
        readings: Mapping[str, RegisterReading],
        now: datetime,
    ) -> tuple[float, float, str | None, bool]:
        """Accumulate matched thermal and electrical energy between good samples."""
        if self._energy_tracker is None:
            loaded = await self._energy_store.async_load()
            self._energy_tracker = loaded if isinstance(loaded, dict) else {}
            self._energy_tracker.setdefault("thermal_kwh", 0.0)
            self._energy_tracker.setdefault("electrical_kwh", 0.0)
            self._energy_tracker.setdefault("previous_dhw_kwh", None)
            self._energy_tracker.setdefault("previous_heating_kwh", None)
            self._energy_tracker.setdefault("previous_power_w", None)
            self._energy_tracker.setdefault("previous_sample_at", None)
            self._energy_tracker.setdefault("started_at", None)
            self._energy_tracker.setdefault("ready", False)

        tracker = self._energy_tracker
        thermal_readings = (readings.get("total_thermal_dhw"), readings.get("total_thermal_heating"))
        power_reading = readings.get("electrical_power_official")
        values_valid = (
            all(
                reading is not None
                and reading.error is None
                and reading.value is not None
                for reading in thermal_readings
            )
            and power_reading is not None
            and power_reading.error is None
            and power_reading.value is not None
        )

        if values_valid:
            if not tracker.get("ready"):
                tracker["started_at"] = now.isoformat()
            dhw_now = float(thermal_readings[0].value)  # type: ignore[union-attr]
            heating_now = float(thermal_readings[1].value)  # type: ignore[union-attr]
            power_now = float(power_reading.value)  # type: ignore[union-attr]
            previous_dhw = tracker.get("previous_dhw_kwh")
            previous_heating = tracker.get("previous_heating_kwh")
            previous_power = tracker.get("previous_power_w")
            previous_sample = tracker.get("previous_sample_at")
            interval_seconds: float | None = None
            if isinstance(previous_sample, str):
                try:
                    interval_seconds = (
                        now - datetime.fromisoformat(previous_sample)
                    ).total_seconds()
                except ValueError:
                    interval_seconds = None

            if (
                isinstance(previous_dhw, (int, float))
                and isinstance(previous_heating, (int, float))
                and isinstance(previous_power, (int, float))
                and interval_seconds is not None
                and 0 < interval_seconds <= 120
                and dhw_now >= float(previous_dhw)
                and heating_now >= float(previous_heating)
            ):
                tracker["thermal_kwh"] = float(tracker["thermal_kwh"]) + (
                    dhw_now
                    - float(previous_dhw)
                    + heating_now
                    - float(previous_heating)
                )
                average_power_w = (float(previous_power) + power_now) / 2
                tracker["electrical_kwh"] = float(tracker["electrical_kwh"]) + (
                    average_power_w * interval_seconds / 3_600_000
                )

            tracker["previous_dhw_kwh"] = dhw_now
            tracker["previous_heating_kwh"] = heating_now
            tracker["previous_power_w"] = power_now
            tracker["previous_sample_at"] = now.isoformat()
            tracker["ready"] = True
        else:
            # Do not compare counters across an unknown interval or a failed source.
            tracker["previous_dhw_kwh"] = None
            tracker["previous_heating_kwh"] = None
            tracker["previous_power_w"] = None
            tracker["previous_sample_at"] = None

        state_to_save = dict(tracker)
        self._energy_store.async_delay_save(lambda: state_to_save, delay=5)
        return (
            float(tracker["thermal_kwh"]),
            float(tracker["electrical_kwh"]),
            str(tracker["started_at"]) if tracker["started_at"] else None,
            bool(tracker["ready"]),
        )

    @property
    def runtime_offset(self) -> int:
        """Return the absolute local adjustment in hours."""
        return int(self.entry.options.get(CONF_RUNTIME_OFFSET, 0))

    def writes_enabled(self, device: DeviceKey) -> bool:
        """Respect the v0.5 opt-in until each device has its own setting."""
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

        LOGGER.info("Writing opt-in NIBE holding register %s value %s", address, value)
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
