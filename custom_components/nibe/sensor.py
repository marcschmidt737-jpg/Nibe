"""Read-only NIBE register sensors."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_SHOW_DIAGNOSTICS,
    DEVICE_MODELS,
    DEVICE_NAMES,
    DOMAIN,
    DeviceKey,
)
from .coordinator import NibeCoordinator
from .entity import NibeEntity
from .modbus import RegisterReading
from .registers import REGISTERS, RegisterSpec

DEVICE_CLASSES = {
    "temperature": SensorDeviceClass.TEMPERATURE,
    "pressure": SensorDeviceClass.PRESSURE,
    "frequency": SensorDeviceClass.FREQUENCY,
    "power": SensorDeviceClass.POWER,
    "rotational_speed": SensorDeviceClass.ROTATIONAL_SPEED,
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
    entities: list[SensorEntity] = [
        NibeRegisterSensor(coordinator, spec)
        for spec in REGISTERS
        if (show_diagnostics or not spec.diagnostic)
    ]
    entities.append(NibeThermalEnergyLastHourSensor(coordinator))
    entities.append(NibeCurrentCopSensor(coordinator))
    async_add_entities(entities)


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


class NibeThermalEnergyLastHourSensor(CoordinatorEntity[NibeCoordinator], SensorEntity):
    """Add heating and domestic-hot-water energy from the NIBE energy log."""

    _attr_has_entity_name = True
    _attr_name = "Erzeugte thermische Energie letzte Stunde"
    _attr_native_unit_of_measurement = "kWh"
    _attr_entity_registry_visible_default = True

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_thermal_energy_last_hour_total"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.entry.entry_id}_{DeviceKey.F2050.value}")},
            manufacturer="NIBE",
            model=DEVICE_MODELS[DeviceKey.F2050],
            name=DEVICE_NAMES[DeviceKey.F2050],
        )

    @property
    def _source_readings(
        self,
    ) -> tuple[RegisterReading | None, RegisterReading | None] | None:
        """Return the two energy-log sources used by this sum."""
        if self.coordinator.data is None:
            return None
        readings = self.coordinator.data.readings
        return (
            readings.get("energy_heat_produced_last_hour"),
            readings.get("energy_dhw_produced_last_hour"),
        )

    @property
    def available(self) -> bool:
        """Require both source registers for a complete sum."""
        sources = self._source_readings
        return super().available and sources is not None and all(
            reading is not None and reading.error is None and reading.value is not None
            for reading in sources
        )

    @property
    def native_value(self) -> float | None:
        """Sum the NIBE heating and hot-water energy values in kWh."""
        sources = self._source_readings
        if sources is None or any(
            reading is None or reading.error is not None or reading.value is None
            for reading in sources
        ):
            return None
        return round(
            sum(float(reading.value) for reading in sources if reading is not None), 2
        )

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Show exact register sources and the addition used."""
        return {
            "source_registers": [2283, 2285],
            "calculation": "heating energy + domestic hot water energy",
            "display_period": "last hour",
            "source_period_note": "NIBE documents source registers 2283 and 2285 as last/current-hour energy. The values can remain unchanged until the next energy-log update.",
            "last_successful_coordinator_update": (
                self.coordinator.data.updated_at.isoformat()
                if self.coordinator.data is not None
                else None
            ),
            "failed_register_blocks": (
                list(self.coordinator.data.failed_blocks)
                if self.coordinator.data is not None
                else []
            ),
        }


class NibeCurrentCopSensor(CoordinatorEntity[NibeCoordinator], SensorEntity):
    """Calculate an indicative COP from current thermal and electrical power."""

    _attr_has_entity_name = True
    _attr_name = "COP aktuell (vorläufig)"
    _attr_native_unit_of_measurement = None
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_registry_visible_default = True

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_current_cop"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.entry.entry_id}_{DeviceKey.F2050.value}")},
            manufacturer="NIBE",
            model=DEVICE_MODELS[DeviceKey.F2050],
            name=DEVICE_NAMES[DeviceKey.F2050],
        )

    @property
    def _power_readings(
        self,
    ) -> tuple[RegisterReading | None, RegisterReading | None] | None:
        """Return thermal and electrical power readings in kW."""
        if self.coordinator.data is None:
            return None
        readings = self.coordinator.data.readings
        return (
            readings.get("compressor_power_eb101"),
            readings.get("energy_power_total_now"),
        )

    @property
    def available(self) -> bool:
        """Require both source registers and a positive electrical input."""
        readings = self._power_readings
        if readings is None or any(
            reading is None or reading.error is not None or reading.value is None
            for reading in readings
        ):
            return False
        electrical = readings[1]
        return super().available and electrical is not None and float(electrical.value) > 0

    @property
    def native_value(self) -> float | None:
        """Calculate thermal output divided by electrical input."""
        readings = self._power_readings
        if readings is None or any(
            reading is None or reading.error is not None or reading.value is None
            for reading in readings
        ):
            return None
        thermal, electrical = readings
        if thermal is None or electrical is None or float(electrical.value) <= 0:
            return None
        return round(float(thermal.value) / float(electrical.value), 2)

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Expose the calculation and its unresolved source boundaries."""
        return {
            "calculation": "Thermische Leistung aktuell / Elektrische Leistung aktuell",
            "source_registers": {"thermal_power": 1806, "electrical_power": 2305},
            "status": "provisional; source semantics and live scales are not yet verified",
            "last_successful_coordinator_update": (
                self.coordinator.data.updated_at.isoformat()
                if self.coordinator.data is not None
                else None
            ),
            "failed_register_blocks": (
                list(self.coordinator.data.failed_blocks)
                if self.coordinator.data is not None
                else []
            ),
        }
