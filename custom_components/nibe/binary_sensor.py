"""NIBE binary sensors."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_SHOW_DIAGNOSTICS
from .coordinator import NibeCoordinator
from .entity import NibeEntity
from .registers import REGISTERS_BY_KEY


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create binary sensors backed by verified register codings."""
    if not entry.options.get(CONF_SHOW_DIAGNOSTICS, True):
        return
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities([NibeDefrostBinarySensor(coordinator)])


class NibeDefrostBinarySensor(NibeEntity, BinarySensorEntity):
    """On when defrost register 1805 is active or passive."""

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, REGISTERS_BY_KEY["defrost_raw"])
        self._attr_name = "Abtauung"
        self._attr_unique_id = f"{coordinator.entry.entry_id}_f2050_defrost_binary"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool:
        """Treat both active and passive defrost as on."""
        reading = self.reading
        return reading is not None and reading.value in (1, 2)
