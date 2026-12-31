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
    ADDITIONAL_HEAT_STATES,
    VENTILATION_MODES,
    CONF_SHOW_DIAGNOSTICS,
    DEVICE_MODELS,
    DEVICE_NAMES,
    DOMAIN,
    DeviceKey,
)
from .coordinator import NibeCoordinator
from .entity import NibeEntity, NibeLocalEntity
from .modbus import RegisterReading
from .registers import NUMBER_KEYS, REGISTERS, RegisterSpec

DEVICE_CLASSES = {
    "temperature": SensorDeviceClass.TEMPERATURE,
    "volume_flow_rate": SensorDeviceClass.VOLUME_FLOW_RATE,
    "pressure": SensorDeviceClass.PRESSURE,
    "frequency": SensorDeviceClass.FREQUENCY,
    "power": SensorDeviceClass.POWER,
    "energy": SensorDeviceClass.ENERGY,
    "duration": SensorDeviceClass.DURATION,
    "enum": SensorDeviceClass.ENUM,
}
ENUM_STATES = {
    "ventilation_mode": VENTILATION_MODES,
    "additional_heat_steps": ADDITIONAL_HEAT_STATES,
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
        and spec.key not in {"max_compressor_frequency_heating", "extra_dhw_active"}
        and not (spec.key in NUMBER_KEYS and coordinator.writes_enabled(spec.device))
    ]
    entities.append(NibeThermalEnergyLastHourSensor(coordinator))
    entities.append(NibeCurrentCopSensor(coordinator))
    entities.append(NibeHeatRecoverySensor(coordinator))
    entities.append(NibeRuntimeSensor(coordinator, average=False))
    entities.append(NibeRuntimeSensor(coordinator, average=True))
    entities.append(NibeTrackedEnergySensor(coordinator, "thermal"))
    entities.append(NibeTrackedEnergySensor(coordinator, "electrical"))
    entities.append(NibeLongTermCopSensor(coordinator))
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
    def native_value(self) -> int | float | str | None:
        """Unknown enum values retain their raw code in attributes."""
        reading = self.reading
        if reading is None or reading.value is None:
            return None
        modes = ENUM_STATES.get(self.spec.key)
        if modes is not None:
            code = int(reading.value)
            return modes[code] if 0 <= code < len(modes) else None
        return reading.value

    @property
    def options(self) -> list[str] | None:
        """Share enum labels with the writable selector where applicable."""
        modes = ENUM_STATES.get(self.spec.key)
        return list(modes) if modes else None


class NibeRuntimeSensor(NibeLocalEntity, SensorEntity):
    """Provide corrected hours and mean minutes per compressor start."""

    _attr_device_class = SensorDeviceClass.DURATION

    def __init__(self, coordinator: NibeCoordinator, *, average: bool) -> None:
        super().__init__(
            coordinator,
            DeviceKey.F2050,
            "average_runtime" if average else "corrected_runtime",
            "Durchschnittliche Laufzeit pro Verdichterstart"
            if average else "Verdichterbetriebszeit korrigiert",
        )
        self._average = average
        self._attr_native_unit_of_measurement = "min" if average else "h"
        self._attr_suggested_display_precision = 2 if average else 0
        # A downward manual correction must not be interpreted as a meter reset.
        if average:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def available(self) -> bool:
        """The average additionally needs a valid and positive start counter."""
        return super().available and self.native_value is not None

    @property
    def native_value(self) -> int | float | None:
        """Use the original device counter and one absolute correction."""
        data = self.coordinator.data
        if data is None:
            return None
        runtime = data.readings.get("compressor_runtime")
        if runtime is None or runtime.error or runtime.value is None:
            return None
        hours = runtime.value + self.coordinator.runtime_offset
        if not self._average:
            return hours
        starts = data.readings.get("compressor_starts")
        if starts is None or starts.error or starts.value is None or starts.value <= 0:
            return None
        return round(hours * 60 / starts.value, 2)

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Keep the offset visible for troubleshooting."""
        return {
            "correction_hours": self.coordinator.runtime_offset,
            "source_registers": [1491, 1489] if self._average else [1491],
        }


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
    """Calculate the current COP from current thermal and electrical power."""

    _attr_has_entity_name = True
    _attr_name = "COP aktuell"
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
        """Expose the verified calculation and its inputs."""
        return {
            "calculation": "Thermische Leistung aktuell / Elektrische Leistung aktuell",
            "source_registers": {"thermal_power": 1806, "electrical_power": 2305},
            "verification_status": "confirmed",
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


class NibeHeatRecoverySensor(CoordinatorEntity[NibeCoordinator], SensorEntity):
    """Estimate ERS heat recovery from its three live temperature sensors."""

    _attr_has_entity_name = True
    _attr_name = "Wärmerückgewinnung (berechnet)"
    _attr_native_unit_of_measurement = "%"
    _attr_suggested_display_precision = 1
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_registry_visible_default = True

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_ers_heat_recovery_percent"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.entry.entry_id}_{DeviceKey.ERS.value}")},
            manufacturer="NIBE",
            model=DEVICE_MODELS[DeviceKey.ERS],
            name=DEVICE_NAMES[DeviceKey.ERS],
        )

    @property
    def _temperatures(self) -> tuple[float, float, float] | None:
        """Return supply, extract and outdoor temperatures in degrees C."""
        if self.coordinator.data is None:
            return None
        readings = self.coordinator.data.readings
        keys = ("ers_supply_air", "ers_exhaust_air", "ers_outdoor_air")
        values = [readings.get(key) for key in keys]
        if any(
            reading is None or reading.error is not None or reading.value is None
            for reading in values
        ):
            return None
        return tuple(float(reading.value) for reading in values if reading is not None)  # type: ignore[return-value]

    @property
    def available(self) -> bool:
        """Require all source temperatures and a positive temperature difference."""
        temperatures = self._temperatures
        return (
            super().available
            and temperatures is not None
            and temperatures[1] - temperatures[2] > 0
        )

    @property
    def native_value(self) -> float | None:
        """Calculate (supply - outdoor) / (extract - outdoor) as a percent."""
        temperatures = self._temperatures
        if temperatures is None:
            return None
        supply, extract, outdoor = temperatures
        denominator = extract - outdoor
        if denominator <= 0:
            return None
        return round(100 * (supply - outdoor) / denominator, 1)

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Document source registers and the limits of this live estimate."""
        return {
            "verification_status": "confirmed",
            "calculation": "100 * (Zuluft BT22 - Außenluft BT23) / (Abluft BT20 - Außenluft BT23)",
            "source_registers": {"supply_air": 42, "extract_air": 19, "outdoor_air": 107},
            "note": "Estimate from live temperatures. Post-heating, bypass operation and sensor placement can affect the result; values are not clamped to 0–100%.",
            "last_successful_coordinator_update": (
                self.coordinator.data.updated_at.isoformat()
                if self.coordinator.data is not None
                else None
            ),
        }


class NibeTrackedEnergySensor(CoordinatorEntity[NibeCoordinator], SensorEntity):
    """Show thermal or electrical energy accumulated since first sampling."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "kWh"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_entity_registry_visible_default = True

    def __init__(self, coordinator: NibeCoordinator, kind: str) -> None:
        super().__init__(coordinator)
        self._kind = kind
        if kind == "thermal":
            self._attr_name = "Thermische Energie seit Integration"
            self._attr_unique_id = f"{coordinator.entry.entry_id}_thermal_energy_since_setup"
        else:
            self._attr_name = "Elektrische Energie seit Integration"
            self._attr_unique_id = f"{coordinator.entry.entry_id}_electrical_energy_since_setup"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.entry.entry_id}_{DeviceKey.VVM.value}")},
            manufacturer="NIBE",
            model=DEVICE_MODELS[DeviceKey.VVM],
            name=DEVICE_NAMES[DeviceKey.VVM],
        )

    @property
    def available(self) -> bool:
        """Require at least one valid matched sample of the source registers."""
        return (
            super().available
            and self.coordinator.data is not None
            and self.coordinator.data.energy_tracking_ready
        )

    @property
    def native_value(self) -> float | None:
        """Return the persisted tracked energy total in kWh."""
        if self.coordinator.data is None:
            return None
        if self._kind == "thermal":
            return round(self.coordinator.data.thermal_energy_since_setup_kwh, 3)
        return round(self.coordinator.data.electrical_energy_since_setup_kwh, 3)

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Describe the tracked period and the source registers."""
        return {
            "tracking_started_at": (
                self.coordinator.data.energy_tracking_started_at
                if self.coordinator.data is not None
                else None
            ),
            "source_registers": [1575, 1577] if self._kind == "thermal" else [2166],
            "calculation": (
                "increase in cumulative thermal counters 1575 + 1577"
                if self._kind == "thermal"
                else "trapezoidal integration of electrical power register 2166"
            ),
            "note": "Only matched samples up to 120 seconds apart are accumulated; energy during longer gaps is excluded.",
        }


class NibeLongTermCopSensor(CoordinatorEntity[NibeCoordinator], SensorEntity):
    """Calculate COP over the persisted, matched sampling period."""

    _attr_has_entity_name = True
    _attr_name = "COP Langzeit (seit Integration)"
    _attr_native_unit_of_measurement = None
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2
    _attr_entity_registry_visible_default = True

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_long_term_cop_since_setup"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.entry.entry_id}_{DeviceKey.VVM.value}")},
            manufacturer="NIBE",
            model=DEVICE_MODELS[DeviceKey.VVM],
            name=DEVICE_NAMES[DeviceKey.VVM],
        )

    @property
    def available(self) -> bool:
        """Require measurable thermal and electrical energy since sampling began."""
        data = self.coordinator.data
        return (
            super().available
            and data is not None
            and data.energy_tracking_ready
            and data.thermal_energy_since_setup_kwh > 0
            and data.electrical_energy_since_setup_kwh > 0
        )

    @property
    def native_value(self) -> float | None:
        """Divide matched thermal energy by integrated electrical energy."""
        data = self.coordinator.data
        if (
            data is None
            or data.electrical_energy_since_setup_kwh <= 0
            or data.thermal_energy_since_setup_kwh <= 0
        ):
            return None
        return round(
            data.thermal_energy_since_setup_kwh
            / data.electrical_energy_since_setup_kwh,
            2,
        )

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Expose the matched sampling period and calculation sources."""
        data = self.coordinator.data
        return {
            "calculation": "thermal energy delta (1575 + 1577) / integrated electrical energy (2166)",
            "tracking_started_at": data.energy_tracking_started_at if data else None,
            "source_registers": {"thermal_total_dhw": 1575, "thermal_total_heating": 1577, "electrical_power": 2166},
            "electrical_integration": "trapezoidal; only samples no more than 120 seconds apart are included",
            "note": "The result starts with the first valid HA sample and excludes long sampling gaps. It is not a lifetime COP before tracking began.",
        }
