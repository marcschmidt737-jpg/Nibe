"""Read-only NIBE register sensors."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_SHOW_DIAGNOSTICS
from .coordinator import NibeCoordinator
from .entity import NibeEntity
from .registers import REGISTERS, RegisterSpec

DEVICE_CLASSES = {
    "temperature": SensorDeviceClass.TEMPERATURE,
    "pressure": SensorDeviceClass.PRESSURE,
    "frequency": SensorDeviceClass.FREQUENCY,
    "power": SensorDeviceClass.POWER,
}
STATE_CLASSES = {
    "measurement": SensorStateClass.MEASUREMENT,
    "total_increasing": SensorStateClass.TOTAL_INCREASING,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create the selected read-only sensors."""
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    show_diagnostics = entry.options.get(CONF_SHOW_DIAGNOSTICS, True)
    async_add_entities(
        NibeRegisterSensor(coordinator, spec)
        for spec in REGISTERS
        if (show_diagnostics or not spec.diagnostic)
    )


class NibeRegisterSensor(NibeEntity, SensorEntity):
    """Expose one raw or scaled NIBE register as a sensor."""

    def __init__(self, coordinator: NibeCoordinator, spec: RegisterSpec) -> None:
        super().__init__(coordinator, spec)
        if spec.device_class:
            self._attr_device_class = DEVICE_CLASSES.get(spec.device_class)
        self._attr_native_unit_of_measurement = spec.unit
        if spec.state_class:
            self._attr_state_class = STATE_CLASSES.get(spec.state_class)
        self._attr_entity_registry_visible_default = True
        self._attr_entity_category = (
            EntityCategory.DIAGNOSTIC if spec.diagnostic else None
        )

    @property
    def native_value(self) -> int | float | None:
        """Return the decoded value; unknown enums remain numeric."""
        reading = self.reading
        return reading.value if reading else None
