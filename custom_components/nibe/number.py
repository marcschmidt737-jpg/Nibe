"""Local compressor adjustment and opt-in NIBE register settings."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_RUNTIME_OFFSET, MAX_RUNTIME_OFFSET, DeviceKey
from .coordinator import CONTROL_WRITE_RANGES, NibeCoordinator
from .entity import NibeEntity, NibeLocalEntity
from .registers import NUMBER_KEYS, REGISTERS_BY_KEY, RegisterSpec


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Expose the local offset and only the permitted controller settings."""
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    entities: list[NumberEntity] = [NibeRuntimeOffset(coordinator)]
    for key in NUMBER_KEYS:
        spec = REGISTERS_BY_KEY[key]
        if coordinator.writes_enabled(spec.device):
            entities.append(NibeRegisterNumber(coordinator, spec))
    async_add_entities(entities)


class NibeRuntimeOffset(NibeLocalEntity, NumberEntity):
    """Persist an absolute hour offset without writing a device register."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX
    _attr_native_min_value = 0
    _attr_native_max_value = MAX_RUNTIME_OFFSET
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "h"
    _attr_icon = "mdi:timer-plus-outline"

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(
            coordinator, DeviceKey.F2050, "runtime_offset", "Korrektur Verdichterbetriebszeit"
        )

    @property
    def available(self) -> bool:
        """Local configuration does not depend on Modbus connectivity."""
        return True

    @property
    def native_value(self) -> int:
        """Show the current correction, including after reload."""
        return self.coordinator.runtime_offset

    async def async_set_native_value(self, value: float) -> None:
        """Replace the offset so replaying the same input is idempotent."""
        if not 0 <= value <= MAX_RUNTIME_OFFSET or value != int(value):
            raise HomeAssistantError("Enter a non-negative whole number of hours")
        entry = self.coordinator.entry
        self.hass.config_entries.async_update_entry(
            entry, options={**entry.options, CONF_RUNTIME_OFFSET: int(value)}
        )
        self.async_write_ha_state()


class NibeRegisterNumber(NibeEntity, NumberEntity):
    """Number entity with strict write bounds and Modbus readback."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX
    _attr_native_step = 1.0
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator: NibeCoordinator, spec: RegisterSpec) -> None:
        super().__init__(coordinator, spec)
        self._attr_native_min_value, self._attr_native_max_value = CONTROL_WRITE_RANGES[spec.address]
        self._attr_native_unit_of_measurement = spec.unit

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
