"""Device-specific NIBE selection controls with readback."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import HOT_WATER_MODES, VENTILATION_MODES
from .coordinator import NibeCoordinator
from .entity import NibeModeEntity
from .registers import REGISTERS_BY_KEY, RegisterSpec

SELECT_MODES = {
    "hot_water_mode": ("Warmwasserkomfort", HOT_WATER_MODES),
    "ventilation_mode": ("Ventilationsstufe", VENTILATION_MODES),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Expose only the two supported selectors."""
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities([
        NibeModeSelect(coordinator, REGISTERS_BY_KEY[key], name, modes)
        for key, (name, modes) in SELECT_MODES.items()
    ])


class NibeModeSelect(NibeModeEntity, SelectEntity):
    """Select a documented mode with an explicit register code and readback."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: NibeCoordinator, spec: RegisterSpec, name: str, modes: dict[int, str]
    ) -> None:
        super().__init__(coordinator, spec, name, modes)
        self._attr_options = list(modes.values())
        if spec.key == "hot_water_mode":
            self._attr_unique_id = f"{coordinator.entry.entry_id}_vvm_s320_hot_water_mode"

    @property
    def current_option(self) -> str | None:
        """Do not label unknown controller codes as a known selection."""
        return self.mode_label

    async def async_select_option(self, option: str) -> None:
        """Write one known code and verify the Modbus readback."""
        await self.async_write_mode(option)
