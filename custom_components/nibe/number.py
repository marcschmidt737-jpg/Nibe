"""Range-limited NIBE register settings."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import CONTROL_WRITE_RANGES, NibeCoordinator, setting_raw_value
from .entity import NibeEntity
from .registers import NUMBER_KEYS, REGISTERS_BY_KEY, RegisterSpec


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

    def __init__(self, coordinator: NibeCoordinator, spec: RegisterSpec) -> None:
        super().__init__(coordinator, spec)
        low, high = CONTROL_WRITE_RANGES[spec.address]
        self._attr_native_min_value = low / spec.divisor
        self._attr_native_max_value = high / spec.divisor
        self._attr_native_step = 1 / spec.divisor
        self._attr_suggested_display_precision = 1 if spec.divisor == 10 else 0
        self._attr_native_unit_of_measurement = spec.unit
        if spec.key == "heating_curve":
            self._attr_icon = "mdi:chart-line"
        elif spec.key == "heating_curve_offset":
            self._attr_icon = "mdi:plus-minus"
        elif spec.key in {"design_outdoor_temperature", "delta_t_nat"}:
            self._attr_icon = "mdi:thermometer"

    @property
    def native_value(self) -> float | None:
        """Return the setting only when it fits the control's valid range."""
        reading = self.reading
        if reading is None or reading.error or reading.value is None:
            return None
        value = float(reading.value)
        if not self._attr_native_min_value <= value <= self._attr_native_max_value:
            return None
        return value

    async def async_set_native_value(self, value: float) -> None:
        """Scale only after checking the exposed limits and step."""
        await self.coordinator.async_write_control_register(
            self.spec.address, setting_raw_value(self.spec, value)
        )
