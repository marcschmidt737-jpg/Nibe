"""Opt-in NIBE numeric holding-register controls."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_ENABLE_VERIFIED_CONTROLS
from .coordinator import NibeCoordinator
from .entity import NibeEntity
from .registers import REGISTERS_BY_KEY, RegisterSpec

NUMBER_SPECS = {
    "filter_change_interval": (1.0, 24.0, "months"),
    "extra_dhw_minutes": (30.0, 120.0, "min"),
    "ers_exhaust_stage_4": (0.0, 100.0, "%"),
    "ers_exhaust_stage_3": (0.0, 100.0, "%"),
    "ers_exhaust_stage_2": (0.0, 100.0, "%"),
    "ers_exhaust_stage_1": (0.0, 100.0, "%"),
    "ers_exhaust_stage_normal": (1.0, 100.0, "%"),
    "ers_supply_stage_4": (0.0, 100.0, "%"),
    "ers_supply_stage_3": (0.0, 100.0, "%"),
    "ers_supply_stage_2": (0.0, 100.0, "%"),
    "ers_supply_stage_1": (0.0, 100.0, "%"),
    "ers_supply_stage_normal": (1.0, 100.0, "%"),
    "ers_min_exhaust_temperature": (0.0, 10.0, "°C"),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up range-limited number controls only when writes are enabled."""
    if not entry.options.get(CONF_ENABLE_VERIFIED_CONTROLS, False):
        return
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities(
        NibeRegisterNumber(coordinator, REGISTERS_BY_KEY[key], *settings)
        for key, settings in NUMBER_SPECS.items()
    )


class NibeRegisterNumber(NibeEntity, NumberEntity):
    """Number entity with strict write bounds and Modbus readback."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX
    _attr_native_step = 1.0
    _attr_suggested_display_precision = 0

    def __init__(
        self,
        coordinator: NibeCoordinator,
        spec: RegisterSpec,
        minimum: float,
        maximum: float,
        unit: str,
    ) -> None:
        super().__init__(coordinator, spec)
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_unit_of_measurement = None if unit == "months" else unit
        if unit == "months":
            self._attr_name = "Filterwechsel-Erinnerungsintervall (Monate)"

    @property
    def native_value(self) -> float | None:
        """Return the setting only when it fits the control's valid range."""
        reading = self.reading
        if reading is None or reading.value is None:
            return None
        value = float(reading.value)
        if not self._attr_native_min_value <= value <= self._attr_native_max_value:
            return None
        return value

    async def async_set_native_value(self, value: float) -> None:
        """Write an integer setting within the declared range."""
        integer_value = int(value)
        if value != integer_value or not (
            self._attr_native_min_value <= integer_value <= self._attr_native_max_value
        ):
            raise HomeAssistantError("Value is outside the permitted NIBE setting range")
        await self.coordinator.async_write_control_register(
            self.spec.address, integer_value
        )
