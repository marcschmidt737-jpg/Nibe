"""Device-specific NIBE selection controls with readback."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import VENTILATION_MODES
from .coordinator import NibeCoordinator
from .entity import NibeEntity
from .registers import REGISTERS_BY_KEY, RegisterSpec

SELECT_MODES = {
    "hot_water_mode": ("Warmwasserkomfort", ("Klein", "Mittel", "Groß")),
    "ventilation_mode": ("Ventilationsstufe", VENTILATION_MODES),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Expose each selector only with its own device permission."""
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    entities = []
    for key, (name, modes) in SELECT_MODES.items():
        spec = REGISTERS_BY_KEY[key]
        if coordinator.writes_enabled(spec.device):
            entities.append(NibeModeSelect(coordinator, spec, name, modes))
    async_add_entities(entities)


class NibeModeSelect(NibeEntity, SelectEntity):
    """Select a documented mode with a zero-based code and readback."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: NibeCoordinator, spec: RegisterSpec, name: str, modes: tuple[str, ...]
    ) -> None:
        super().__init__(coordinator, spec)
        self._attr_name = name
        self._attr_options = list(modes)
        if spec.key == "hot_water_mode":
            self._attr_unique_id = f"{coordinator.entry.entry_id}_vvm_s320_hot_water_mode"

    @property
    def current_option(self) -> str | None:
        """Do not label unknown controller codes as a known selection."""
        reading = self.reading
        code = reading.raw_value if reading else None
        if code is None or not 0 <= code < len(self._attr_options):
            return None
        return self._attr_options[code]

    async def async_select_option(self, option: str) -> None:
        """Write one known code and verify the Modbus readback."""
        if option not in self._attr_options:
            raise HomeAssistantError(f"Unknown NIBE mode {option}")
        await self.coordinator.async_write_control_register(
            self.spec.address, self._attr_options.index(option)
        )
