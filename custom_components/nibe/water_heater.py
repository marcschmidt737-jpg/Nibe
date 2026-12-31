"""Expose the VVM tank using the installed controller's comfort modes."""

from __future__ import annotations

from homeassistant.components.water_heater import WaterHeaterEntity, WaterHeaterEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import HOT_WATER_MODES
from .coordinator import NibeCoordinator
from .entity import NibeModeEntity
from .registers import REGISTERS_BY_KEY


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Attach the boiler to the existing VVM device."""
    async_add_entities([NibeWaterHeater(entry.runtime_data.coordinator)])


class NibeWaterHeater(NibeModeEntity, WaterHeaterEntity):
    """Report BT7 and change only H56, shared with the comfort selector."""

    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_supported_features = WaterHeaterEntityFeature.OPERATION_MODE
    _attr_operation_list = list(HOT_WATER_MODES.values())

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(
            coordinator, REGISTERS_BY_KEY["hot_water_mode"], "Brauchwasserspeicher",
            HOT_WATER_MODES,
        )

    @property
    def native_current_temperature(self) -> float | None:
        return self.value_for("bt7_hot_water_top")

    @property
    def current_operation(self) -> str | None:
        return self.mode_label

    async def async_set_operation_mode(self, operation_mode: str) -> None:
        await self.async_write_mode(operation_mode)
