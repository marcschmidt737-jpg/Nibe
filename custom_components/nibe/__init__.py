"""NIBE integration entry setup."""

from __future__ import annotations

import asyncio
import importlib
from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import UpdateFailed
from modbus_connection import ModbusTcpParams
from homeassistant.components.modbus import async_get_unit

from .const import CONF_DHW_RUNTIME_OFFSET, CONF_RUNTIME_OFFSET, CONF_UNIT_ID, DOMAIN, PLATFORMS
from .coordinator import NibeCoordinator
from .registers import CONTROL_ONLY_KEYS, DEVICE_INFO_ONLY_KEYS, NUMBER_KEYS, REGISTERS_BY_KEY


@dataclass(slots=True)
class NibeRuntimeData:
    """Objects owned by one NIBE config entry."""

    coordinator: NibeCoordinator
    setup_options: dict[str, object]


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
    entry.runtime_data = NibeRuntimeData(coordinator, _setup_options(entry))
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
    _remove_retired_entities(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


def _remove_retired_entities(hass: HomeAssistant, entry: NibeConfigEntry) -> None:
    """Remove only our obsolete IDs, preserving moved sensors and active numbers."""
    obsolete = {
        ("sensor", "electrical_energy_since_setup"),
        ("sensor", "thermal_energy_since_setup"),
        ("sensor", "input_2166_electrical_power_official"),
        ("sensor", "input_2128_gp6_status"),
        ("sensor", "input_72_additional_heat_temperature_bt63"),
        ("sensor", "input_1029_additional_heat_steps"),
        ("sensor", "input_2299_energy_heat_additional_last_hour"),
        ("sensor", "input_2301_energy_dhw_additional_last_hour"),
        ("sensor", "holding_1043_ers_min_exhaust_temperature"),
        ("number", "holding_1043_ers_min_exhaust_temperature"),
        ("number", "f2050_6_runtime_offset"),
        ("switch", "ers10_400_write_enabled"),
        ("switch", "vvm_s320_write_enabled"),
        ("number", "holding_225_extra_dhw_minutes"),
        ("sensor", "holding_783_heating_pump_mode"),
        ("sensor", "holding_799_dhw_pump_mode"),
        ("sensor", "holding_694_hot_water_comfort_raw"),
        ("sensor", "input_1129_dhw_comfort_mode_raw"),
    }
    for key in (*NUMBER_KEYS, *CONTROL_ONLY_KEYS, *DEVICE_INFO_ONLY_KEYS):
        spec = REGISTERS_BY_KEY[key]
        obsolete.add(("sensor", f"{spec.register_type.value}_{spec.address}_{key}"))

    retired = {(domain, f"{entry.entry_id}_{suffix}") for domain, suffix in obsolete}
    registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        domain = entity.entity_id.partition(".")[0]
        if entity.platform == DOMAIN and (domain, entity.unique_id) in retired:
            registry.async_remove(entity.entity_id)


async def async_unload_entry(hass: HomeAssistant, entry: NibeConfigEntry) -> bool:
    """Unload all platforms for a NIBE entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


def _setup_options(entry: NibeConfigEntry) -> dict[str, object]:
    """Only platform configuration changes require a reload."""
    return {key: val for key, val in entry.options.items() if key not in (CONF_RUNTIME_OFFSET, CONF_DHW_RUNTIME_OFFSET)}


async def _async_update_listener(
    hass: HomeAssistant, entry: NibeConfigEntry
) -> None:
    """Apply local hour corrections without reconnecting or reading Modbus."""
    if _setup_options(entry) != entry.runtime_data.setup_options:
        await hass.config_entries.async_reload(entry.entry_id)
    else:
        entry.runtime_data.coordinator.async_update_listeners()
