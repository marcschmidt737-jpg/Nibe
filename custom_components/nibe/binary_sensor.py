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
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    entities: list[BinarySensorEntity] = [
        NibeCompressorBinarySensor(coordinator),
        NibeAdditionalHeatBinarySensor(coordinator),
    ]
    if entry.options.get(CONF_SHOW_DIAGNOSTICS, True):
        entities.append(NibeDefrostBinarySensor(coordinator))
    async_add_entities(entities)


class NibeCompressorBinarySensor(NibeEntity, BinarySensorEntity):
    """Expose the user's live-confirmed 0/1 compressor status."""

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, REGISTERS_BY_KEY["max_compressor_frequency_heating"])

    @property
    def available(self) -> bool:
        """Only accept the two values confirmed by the user."""
        reading = self.reading
        return super().available and reading is not None and reading.value in (0, 1)

    @property
    def is_on(self) -> bool:
        """Map 1 to on and 0 to off."""
        reading = self.reading
        return reading is not None and reading.value == 1


class NibeAdditionalHeatBinarySensor(NibeEntity, BinarySensorEntity):
    """Indicate whether any internal additional heat step is active."""

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, REGISTERS_BY_KEY["additional_heat_steps"])
        self._attr_name = "Zusatzheizung aktiv"
        self._attr_unique_id = f"{coordinator.entry.entry_id}_additional_heat_active"

    @property
    def is_on(self) -> bool:
        """Treat a positive number of additional heat steps as active."""
        reading = self.reading
        return reading is not None and reading.value is not None and reading.value > 0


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
