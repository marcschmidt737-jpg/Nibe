"""Read-only NIBE register sensors."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_SHOW_DIAGNOSTICS,
    F2050_CAPACITY_KW,
    HOT_WATER_MODES,
    VENTILATION_MODES,
    DeviceKey,
)
from .coordinator import NibeCoordinator
from .entity import NibeEntity, NibeLocalEntity, nibe_device_info
from .icons import ALARM_KEYS, HEAT, alarm_icon
from .modbus import RegisterReading
from .registers import CONTROL_ONLY_KEYS, DEVICE_INFO_ONLY_KEYS, NUMBER_KEYS, REGISTERS, RegisterSpec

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
    "room_influence": {0: "nein", 1: "ja"},
    "defrost_raw": {0: "Inaktiv", 1: "Aktive Abtauung", 2: "Passive Abtauung"},
    "ventilation_mode": VENTILATION_MODES,
    "hot_water_mode": HOT_WATER_MODES,
    "dhw_diverter_qn10": {0: "Heizung", 1: "Brauchwasser"},
    "compressor_status_raw": {20: "Standby", 40: "Abtauung", 60: "Heizbetrieb"},
    "frost_protection": {0: "Inaktiv", 1: "Aktiv"},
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
        and spec.key not in {"max_compressor_frequency_heating", "extra_dhw_active", "additional_heat_steps"}
        and spec.key not in NUMBER_KEYS
        and spec.key not in CONTROL_ONLY_KEYS
        and spec.key not in DEVICE_INFO_ONLY_KEYS
    ]
    entities.append(NibeSpreadSensor(coordinator))
    entities.append(NibeThermalEnergyLastHourSensor(coordinator))
    entities.append(NibeCurrentCopSensor(coordinator))
    entities.append(NibeHeatRecoverySensor(coordinator))
    entities.append(NibeCorrectedRuntimeSensor(coordinator))
    entities.append(NibeCorrectedRuntimeSensor(coordinator, dhw=True))
    entities.append(NibeAverageRuntimeSensor(coordinator, today=False))
    entities.append(NibeAverageRuntimeSensor(coordinator, today=True))
    entities.append(NibeLongTermCopSensor(coordinator))
    async_add_entities(entities)


class NibeRegisterSensor(NibeEntity, SensorEntity):
    """Expose one raw or scaled NIBE register as a sensor."""

    def __init__(self, coordinator: NibeCoordinator, spec: RegisterSpec) -> None:
        super().__init__(coordinator, spec)
        if spec.device_class:
            self._attr_device_class = DEVICE_CLASSES.get(spec.device_class)
        self._attr_native_unit_of_measurement = spec.unit
        if spec.key in {"eb101_size", "degree_minutes", "compressor_runtime", "compressor_runtime_dhw"}:
            self._attr_suggested_display_precision = 0
        elif spec.key == "flow_bf1":
            self._attr_suggested_display_precision = 1
        if spec.state_class:
            self._attr_state_class = STATE_CLASSES.get(spec.state_class)
        self._attr_entity_registry_visible_default = True
        self._attr_entity_category = (
            EntityCategory.DIAGNOSTIC if spec.diagnostic else None
        )

    @property
    def icon(self) -> str | None:
        if self.spec.key in ALARM_KEYS:
            code = self.value_for(self.spec.key)
            return alarm_icon(code > 0 if code is not None and code >= 0 else None)
        return self._attr_icon

    @property
    def available(self) -> bool:
        """A missing timer in a valid snapshot is idle. Read failures stay unavailable."""
        if self.spec.key == "extra_dhw_minutes" and self.reading is None:
            return self.coordinator.last_update_success and self.coordinator.data is not None
        return super().available

    @property
    def native_value(self) -> int | float | str | None:
        """Unknown enum values retain their raw code in attributes."""
        reading = self.reading
        if self.spec.key == "extra_dhw_minutes" and reading is None:
            return "Inaktiv"
        if reading is None or reading.error:
            return None
        if self.spec.key == "extra_dhw_minutes":
            if reading.value in (None, 0, 65535):
                return "Inaktiv"
            return f"{reading.value} min"
        if reading.value is None:
            return None
        if self.spec.key == "eb101_size":
            return F2050_CAPACITY_KW.get(reading.raw_value)
        if self.spec.key == "degree_minutes":
            # Decimal halves round away from zero, including negative GM.
            return int(Decimal(str(reading.value)).to_integral_value(rounding=ROUND_HALF_UP))
        if self.spec.key in ALARM_KEYS:
            code = int(reading.value)
            if code < 0:
                return None
            if self.spec.key == "alarm_number_general":
                return "nein" if code == 0 else str(code)
            return {0: "nein", 221: "Niederdruckalarm (221)"}.get(code, f"Alarm ({code})")
        if self.spec.key == "f2050_fan_speed_candidate_1968":
            return int(reading.value) * 10
        modes = ENUM_STATES.get(self.spec.key)
        if modes is not None:
            return modes.get(int(reading.value))
        return reading.value

    @property
    def options(self) -> list[str] | None:
        """Share enum labels with the writable selector where applicable."""
        modes = ENUM_STATES.get(self.spec.key)
        return list(modes.values()) if modes else None


class NibeSpreadSensor(NibeLocalEntity, SensorEntity):
    """Signed flow minus return temperature from the same poll."""

    _attr_native_unit_of_measurement = "°C"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 1
    _attr_icon = "mdi:thermometer-lines"

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, DeviceKey.VVM, "supply_return_spread", "BT2/BT3 Spreizung")

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def native_value(self) -> float | None:
        supply, returning = self.value_for("bt2_supply"), self.value_for("bt3_return")
        if supply is None or returning is None:
            return None
        return round(supply - returning, 1)


def _corrected_hours(coordinator: NibeCoordinator, *, dhw: bool = False) -> int | None:
    """Apply only the selected counter's local correction."""
    data = coordinator.data
    key = "compressor_runtime_dhw" if dhw else "compressor_runtime"
    runtime = data.readings.get(key) if data else None
    if runtime is None or runtime.error or runtime.raw_value is None:
        return None
    return runtime.raw_value + (coordinator.dhw_runtime_offset if dhw else coordinator.runtime_offset)


class NibeCorrectedRuntimeSensor(NibeLocalEntity, SensorEntity):
    """Show corrected hours without changing the device counter."""

    _attr_icon = "mdi:clock-check-outline"
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_state_class = SensorStateClass.TOTAL
    _attr_native_unit_of_measurement = "h"
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator: NibeCoordinator, *, dhw: bool = False) -> None:
        self._dhw = dhw
        super().__init__(
            coordinator, DeviceKey.F2050, "corrected_runtime_dhw" if dhw else "corrected_runtime",
            "Verdichter Laufzeit gesamt Brauchwasser korrigiert" if dhw
            else "Verdichter Laufzeit gesamt korrigiert",
        )

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def native_value(self) -> int | None:
        return _corrected_hours(self.coordinator, dhw=self._dhw)

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        return {
            "correction_hours": (
                self.coordinator.dhw_runtime_offset if self._dhw else self.coordinator.runtime_offset
            ),
            "source_registers": [1493 if self._dhw else 1491],
        }


class NibeAverageRuntimeSensor(NibeLocalEntity, SensorEntity):
    """Display mean compressor runtime per start as unbounded hours and minutes."""

    def __init__(self, coordinator: NibeCoordinator, *, today: bool) -> None:
        super().__init__(
            coordinator, DeviceKey.F2050,
            "average_runtime_today" if today else "average_runtime",
            "Verdichter Laufzeit heute Ø" if today else "Verdichter Laufzeit Ø",
        )
        self._attr_icon = "mdi:timer-refresh-outline" if today else "mdi:timer-outline"
        self._today = today

    @property
    def _values(self) -> tuple[int, int] | None:
        data = self.coordinator.data
        if data is None:
            return None
        if self._today:
            day = data.daily_runtime
            return (day.elapsed_hours, day.new_starts) if day else None
        hours = _corrected_hours(self.coordinator)
        starts = data.readings.get("compressor_starts")
        if hours is None or starts is None or starts.error or starts.raw_value is None:
            return None
        return hours, starts.raw_value

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def native_value(self) -> str | None:
        values = self._values
        if values is None or values[1] <= 0:
            return None
        # Round once to the nearest minute, with half minutes rounded up.
        hours, starts = values
        minutes = (hours * 120 + starts) // (2 * starts)
        whole_hours, remainder = divmod(minutes, 60)
        return f"{whole_hours}h {remainder:02d}min"

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        values = self._values
        hours, starts = values if values is not None else (None, None)
        attrs = {
            "source_registers": [1491, 1489],
            "runtime_hours": hours,
            "starts": starts,
            "average_minutes": round(hours * 60 / starts, 2)
            if hours is not None and starts else None,
        }
        if self._today:
            data = self.coordinator.data
            attrs["tracking_since"] = data.daily_runtime.since if data and data.daily_runtime else None
        else:
            attrs["correction_hours"] = self.coordinator.runtime_offset
        return attrs


class NibeThermalEnergyLastHourSensor(CoordinatorEntity[NibeCoordinator], SensorEntity):
    """Add heating and domestic-hot-water energy from the NIBE energy log."""

    _attr_has_entity_name = True
    _attr_name = "Energy log - Produktion gesamt letzte Stunde"
    _attr_icon = HEAT
    _attr_native_unit_of_measurement = "kWh"
    _attr_entity_registry_visible_default = True

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_thermal_energy_last_hour_total"
        self._attr_device_info = nibe_device_info(coordinator, DeviceKey.F2050)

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
    _attr_icon = "mdi:speedometer"
    _attr_name = "COP aktuell"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = None
    _attr_entity_registry_visible_default = True

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_current_cop"
        self._attr_device_info = nibe_device_info(coordinator, DeviceKey.F2050)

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
        """A valid zero is distinct from a missing power reading."""
        readings = self._power_readings
        if readings is None or any(
            reading is None or reading.error is not None or reading.value is None
            for reading in readings
        ):
            return False
        electrical = readings[1]
        return super().available and electrical is not None and float(electrical.value) >= 0

    @property
    def native_value(self) -> float | None:
        """Calculate thermal output divided by electrical input."""
        readings = self._power_readings
        if readings is None or not self.available:
            return None
        thermal, electrical = readings
        if thermal is None or electrical is None or thermal.value is None or electrical.value is None:
            return None
        if electrical.value == 0:
            return None
        return round(float(thermal.value) / float(electrical.value), 2) or None

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Expose the verified calculation and its inputs."""
        cop = self.native_value
        return {
            "cop_numeric": cop,
            "status_text": ("aktiv" if cop is not None else "inaktiv") if self.available else None,
            "calculation": "Aktuelle thermische Leistung / Aktuelle elektrische Leistung",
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
    _attr_icon = HEAT
    _attr_name = "Wärmerückgewinnung"
    _attr_native_unit_of_measurement = "%"
    _attr_suggested_display_precision = 1
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_registry_visible_default = True

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_ers_heat_recovery_percent"
        self._attr_device_info = nibe_device_info(coordinator, DeviceKey.ERS)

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


class NibeLongTermCopSensor(NibeLocalEntity, SensorEntity):
    """Use the two complete energy counters from the same NIBE snapshot."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, DeviceKey.F2050, "long_term_cop", "COP Langzeit")
        self._attr_icon = "mdi:chart-line"
        # Keep the existing entity ID and user customizations after the device move.
        self._attr_unique_id = f"{coordinator.entry.entry_id}_long_term_cop_since_setup"

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        if data is None:
            return None
        production = data.readings.get("total_production")
        consumption = data.readings.get("total_consumption")
        if (
            production is None or production.error or production.value is None
            or consumption is None or consumption.error or consumption.value is None
            or consumption.value <= 0
        ):
            return None
        return round(production.value / consumption.value, 2)

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        return {
            "source_registers": {"production": 3821, "consumption": 3823},
            "calculation": "Gesamtproduktion / Gesamtverbrauch",
        }
