"""One-shot NIBE actions."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_ENABLE_VERIFIED_CONTROLS
from .coordinator import NibeCoordinator
from .entity import NibeEntity
from .registers import REGISTERS_BY_KEY


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the one-shot extra domestic-hot-water button when enabled."""
    if not entry.options.get(CONF_ENABLE_VERIFIED_CONTROLS, False):
        return
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities([NibeExtraDhwButton(coordinator)])


class NibeExtraDhwButton(NibeEntity, ButtonEntity):
    """Write 1 once; the NIBE controller owns its timed reset."""

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, REGISTERS_BY_KEY["extra_dhw_switch"])
        self._attr_name = "Mehr Brauchwasser drücken"
        self._attr_unique_id = f"{coordinator.entry.entry_id}_extra_dhw_one_shot"
        self._attr_entity_category = EntityCategory.CONFIG

    async def async_press(self) -> None:
        """Send exactly one activation write and do not send a reset write."""
        await self.coordinator.async_write_control_register(self.spec.address, 1)
