"""Device-specific NIBE selection controls with readback."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import HOT_WATER_MODES, VENTILATION_MODES
from .coordinator import NibeCoordinator
from .entity import NibeEntity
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


class NibeModeSelect(NibeEntity, SelectEntity):
    """Select a documented mode with an explicit register code and readback."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: NibeCoordinator, spec: RegisterSpec, name: str, modes: dict[int, str]
    ) -> None:
        super().__init__(coordinator, spec)
        self._attr_name = name
        self._modes = modes
        self._codes = {name: code for code, name in modes.items()}
        self._attr_options = list(modes.values())
        if spec.key == "hot_water_mode":
            self._attr_unique_id = f"{coordinator.entry.entry_id}_vvm_s320_hot_water_mode"

    @property
    def current_option(self) -> str | None:
        """Do not label unknown controller codes as a known selection."""
        reading = self.reading
        if reading is None or reading.error or reading.raw_value is None:
            return None
        return self._modes.get(reading.raw_value)

    async def async_select_option(self, option: str) -> None:
        """Write one known code and verify the Modbus readback."""
        if option not in self._codes:
            raise HomeAssistantError(f"Unknown NIBE mode {option}")
        await self.coordinator.async_write_control_register(
            self.spec.address, self._codes[option]
        )
