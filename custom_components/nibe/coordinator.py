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
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from modbus_connection import ModbusError, ModbusUnit

from .const import (
    CONF_ENABLE_VERIFIED_CONTROLS,
    CONF_WORD_ORDER,
    DEFAULT_UPDATE_SECONDS,
    DOMAIN,
)
from .modbus import (
    RegisterDecodeError,
    RegisterReading,
    build_read_plan,
    decode_words,
    read_block,
)
from .registers import REGISTERS

LOGGER = logging.getLogger(__name__)
READ_PLAN = build_read_plan(REGISTERS)
CONTROL_WRITE_RANGES = {
    56: (0, 2),
    119: (1, 24),
    225: (30, 120),
    697: (0, 1),
    1069: (0, 1),
    1070: (0, 1),
}


@dataclass(frozen=True, slots=True)
class NibeSnapshot:
    """Values from one update cycle."""

    readings: Mapping[str, RegisterReading]
    updated_at: datetime
    failed_blocks: tuple[str, ...] = ()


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
        return NibeSnapshot(
            readings=MappingProxyType(readings),
            updated_at=datetime.now().astimezone(),
            failed_blocks=tuple(failures),
        )

    async def async_write_hot_water_mode(self, value: int) -> None:
        """Write only the verified 0–2 values for holding register 56."""
        await self.async_write_control_register(56, value)

    async def async_write_control_register(self, address: int, value: int) -> None:
        """Write one explicitly enabled, range-limited holding register."""
        if not self.entry.options.get(CONF_ENABLE_VERIFIED_CONTROLS, False):
            raise HomeAssistantError("Verified NIBE controls are disabled in options")
        limits = CONTROL_WRITE_RANGES.get(address)
        if limits is None:
            raise HomeAssistantError(f"NIBE holding register {address} is not writable")
        minimum, maximum = limits
        if not minimum <= value <= maximum:
            raise HomeAssistantError(
                f"NIBE holding register {address} requires {minimum}–{maximum}"
            )

        LOGGER.info("Writing opt-in NIBE holding register %s value %s", address, value)
        try:
            await self.unit.write_register(address, value)
            readback = await self.unit.read_holding_registers(address, 1)
        except ModbusError as err:
            raise HomeAssistantError(
                f"NIBE holding register {address} write/readback failed"
            ) from err
        if len(readback) != 1 or readback[0] != value:
            raise HomeAssistantError(
                f"NIBE holding register {address} readback did not match"
            )
        await self.async_request_refresh()
