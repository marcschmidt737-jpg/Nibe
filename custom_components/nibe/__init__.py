"""NIBE integration entry setup."""

from __future__ import annotations

import asyncio
import importlib
from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.update_coordinator import UpdateFailed
from modbus_connection import ModbusTcpParams
from homeassistant.components.modbus import async_get_unit

from .const import CONF_UNIT_ID, DOMAIN, PLATFORMS
from .coordinator import NibeCoordinator


@dataclass(slots=True)
class NibeRuntimeData:
    """Objects owned by one NIBE config entry."""

    coordinator: NibeCoordinator


type NibeConfigEntry = ConfigEntry[NibeRuntimeData]


async def async_setup_entry(hass: HomeAssistant, entry: NibeConfigEntry) -> bool:
    """Set up NIBE through Home Assistant's shared Modbus integration."""
    unit = async_get_unit(
        hass,
        entry,
        ModbusTcpParams(
            host=entry.data[CONF_HOST],
            port=entry.data[CONF_PORT],
        ),
        entry.data[CONF_UNIT_ID],
    )
    coordinator = NibeCoordinator(hass, entry, unit)
    entry.runtime_data = NibeRuntimeData(coordinator)
    try:
        await coordinator.async_config_entry_first_refresh()
    except UpdateFailed as err:
        raise ConfigEntryNotReady("NIBE Modbus read failed during setup") from err
    await asyncio.gather(
        *(
            hass.async_add_executor_job(
                importlib.import_module,
                f"custom_components.{DOMAIN}.{platform.value}",
            )
            for platform in PLATFORMS
        )
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: NibeConfigEntry) -> bool:
    """Unload all platforms for a NIBE entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_update_listener(
    hass: HomeAssistant, entry: NibeConfigEntry
) -> None:
    """Reload when options change."""
    await hass.config_entries.async_reload(entry.entry_id)
