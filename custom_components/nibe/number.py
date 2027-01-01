"""Range-limited NIBE register settings."""

from __future__ import annotations

from datetime import UTC, datetime

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import CONTROL_WRITE_RANGES, DHW_ADDRESSES, NibeCoordinator, dhw_bounds, setting_raw_value
from .entity import NibeEntity
from .registers import DHW_TEMPERATURES, NUMBER_KEYS, REGISTERS_BY_KEY, RegisterSpec


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Expose the permitted controller settings."""
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities([
        NibeRegisterNumber(coordinator, REGISTERS_BY_KEY[key]) for key in NUMBER_KEYS
    ])


class NibeRegisterNumber(NibeEntity, NumberEntity):
    """Number entity with strict write bounds and Modbus readback."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX
    _attr_icon = None
    _last_submission: str | None = None

    def __init__(self, coordinator: NibeCoordinator, spec: RegisterSpec) -> None:
        super().__init__(coordinator, spec)
        low, high = CONTROL_WRITE_RANGES[spec.address]
        self._attr_native_min_value = low / spec.divisor
        self._attr_native_max_value = high / spec.divisor
        self._attr_native_step = 1 if spec.address in DHW_ADDRESSES else 1 / spec.divisor
        self._attr_suggested_display_precision = 1 if spec.divisor == 10 else 0
        self._attr_native_unit_of_measurement = spec.unit
        if spec.key == "heating_curve":
            self._attr_icon = "mdi:chart-line"
        elif spec.key == "heating_curve_offset":
            self._attr_icon = "mdi:plus-minus"
        elif spec.key == "room_factor":
            self._attr_icon = "mdi:tune"
        elif spec.key == "room_target":
            self._attr_icon = "mdi:home-thermometer-outline"
        elif spec.unit == "°C":
            self._attr_icon = "mdi:thermometer"

    @property
    def _bounds(self) -> tuple[float, float] | None:
        if self.spec.address not in DHW_ADDRESSES:
            return self._attr_native_min_value, self._attr_native_max_value
        values = {}
        for spec in DHW_TEMPERATURES:
            value = self.value_for(spec.key)
            if value is None or not 5 <= value <= 70:
                return None
            values[spec.address] = round(value * spec.divisor)
        low, high = dhw_bounds(self.spec.address, values)
        return (low / 10, high / 10) if low <= high else None

    @property
    def native_min_value(self) -> float:
        bounds = self._bounds
        return bounds[0] if bounds else self._attr_native_min_value

    @property
    def native_max_value(self) -> float:
        bounds = self._bounds
        return bounds[1] if bounds else self._attr_native_max_value

    @property
    def available(self) -> bool:
        """H206 is a command field without a polled reading."""
        if self.spec.key == "room_target":
            return self.value_for("room_influence") == 1 and self.value_for("room_sensor_1_1") is not None
        return super().available

    @property
    def editable(self) -> bool:
        if self.spec.key == "room_target":
            return self.available
        return self.available and self.native_value is not None and self._bounds is not None

    @property
    def icon(self) -> str | None:
        return self._attr_icon

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        if self.spec.key == "room_target":
            return {
                "register_address": self.spec.address,
                "editable": self.editable,
                "last_submission": self._last_submission,
            }
        return {**super().extra_state_attributes, "editable": self.editable}

    @property
    def native_value(self) -> float | None:
        """Return the setting only when it fits the control's valid range."""
        if self.spec.key == "room_target":
            return None
        reading = self.reading
        if reading is None or reading.error or reading.value is None:
            return None
        value = float(reading.value)
        if not self._attr_native_min_value <= value <= self._attr_native_max_value:
            return None
        return value

    async def async_set_native_value(self, value: float) -> None:
        """Scale only after checking the exposed limits and step."""
        if self.spec.key == "room_target" and not self.editable:
            raise HomeAssistantError("Zuerst Heizen mit gültigem Raumfühler und Raumeinfluss wählen.")
        try:
            await self.coordinator.async_write_control_register(
                self.spec.address, setting_raw_value(self.spec, value)
            )
        finally:
            if self.spec.key == "room_target":
                # Trigger a new UI state even though the number always stays empty.
                self._last_submission = datetime.now(UTC).isoformat()
                if getattr(self, "hass", None) is not None:
                    self.async_write_ha_state()
