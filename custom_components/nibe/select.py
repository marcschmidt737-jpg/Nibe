"""Verified NIBE selection controls."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_ENABLE_VERIFIED_CONTROLS
from .coordinator import NibeCoordinator
from .entity import NibeEntity
from .registers import REGISTERS_BY_KEY

MODE_TO_VALUE = {"Klein": 0, "Mittel": 1, "Groß": 2}
VALUE_TO_MODE = {value: mode for mode, value in MODE_TO_VALUE.items()}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Expose only the confirmed 0–2 hot-water selector, when enabled."""
    if not entry.options.get(CONF_ENABLE_VERIFIED_CONTROLS, False):
        return
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities([NibeHotWaterModeSelect(coordinator)])


class NibeHotWaterModeSelect(NibeEntity, SelectEntity):
    """Select for the NIBE hot-water mode, codes 0–2 only."""

    _attr_options = list(MODE_TO_VALUE)

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, REGISTERS_BY_KEY["hot_water_mode"])
        self._attr_name = "Warmwasserkomfort"
        self._attr_unique_id = f"{coordinator.entry.entry_id}_vvm_s320_hot_water_mode"
        self._attr_entity_category = EntityCategory.CONFIG

    @property
    def current_option(self) -> str | None:
        """Map only documented values; do not invent meanings for 3 or 4."""
        reading = self.reading
        if reading is None or reading.value is None:
            return None
        return VALUE_TO_MODE.get(int(reading.value))

    async def async_select_option(self, option: str) -> None:
        """Write one documented value and verify the Modbus readback."""
        try:
            value = MODE_TO_VALUE[option]
        except KeyError as err:
            raise HomeAssistantError(f"Unsupported NIBE hot-water option: {option}") from err
        await self.coordinator.async_write_hot_water_mode(value)
