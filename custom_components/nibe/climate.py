"""Room influence on the VVM and ventilation profiles on the ERS."""

from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import VENTILATION_MODES, DeviceKey
from .coordinator import CONTROL_WRITE_RANGES, NibeCoordinator, setting_raw_value
from .entity import NibeLocalEntity, NibeModeEntity
from .registers import REGISTERS_BY_KEY

ROOM_TARGET = REGISTERS_BY_KEY["room_target"]
ROOM_INFLUENCE = REGISTERS_BY_KEY["room_influence"]
ROOM_MIN_RAW, ROOM_MAX_RAW = CONTROL_WRITE_RANGES[ROOM_TARGET.address]


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Keep heating and ventilation on their respective physical devices."""
    coordinator = entry.runtime_data.coordinator
    async_add_entities([NibeRoomThermostat(coordinator), NibeVentilation(coordinator)])


class NibeRoomThermostat(NibeLocalEntity, ClimateEntity):
    """Use the VVM controller's own room feedback for climate system 1."""

    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.AUTO, HVACMode.HEAT]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.TURN_ON
    )
    _attr_min_temp = ROOM_MIN_RAW / ROOM_TARGET.divisor
    _attr_max_temp = ROOM_MAX_RAW / ROOM_TARGET.divisor
    _attr_target_temperature_step = 1 / ROOM_TARGET.divisor

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, DeviceKey.VVM, "room_thermostat", "Raumthermostat")
        self._command_lock = asyncio.Lock()

    @property
    def hvac_mode(self) -> HVACMode | None:
        """H202 describes room influence, independently of the plant mode."""
        influence = self.value_for(ROOM_INFLUENCE.key)
        if influence == 0:
            return HVACMode.AUTO
        if influence == 1:
            return HVACMode.HEAT
        return None

    @property
    def available(self) -> bool:
        return super().available and self.hvac_mode is not None

    @property
    def native_current_temperature(self) -> float | None:
        return self.value_for("room_sensor_1_1")

    @property
    def _room_target(self) -> float | None:
        value = self.value_for(ROOM_TARGET.key)
        if value is not None and self._attr_min_temp <= value <= self._attr_max_temp:
            return value
        return None

    @property
    def native_target_temperature(self) -> float | None:
        """The room setpoint does not control the weather-only curve."""
        return self._room_target if self.hvac_mode == HVACMode.HEAT else None

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Keep manual control candidates visible for comparison only."""
        return {
            "room_influence_h202": self.value_for(ROOM_INFLUENCE.key),
            "room_target_h206": self._room_target,
            "room_factor_h210": self.value_for("room_factor"),
            "manual_heating_allowed_h181": self.value_for("manual_heating_allowed"),
            "operating_mode_h237": self.value_for("operating_mode_external"),
            "operating_mode_h2743": self.value_for("operating_mode"),
        }

    def _check_room_control(self) -> None:
        if not self.available or self.native_current_temperature is None or self._room_target is None:
            raise HomeAssistantError(
                "Raumregelung benötigt gültige Werte für BT50, Raumeinfluss und Raumsollwert."
            )

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Never switch the whole VVM to manual or change heating permission."""
        if hvac_mode not in self._attr_hvac_modes:
            raise HomeAssistantError("Nur Auto und Heizen mit Raumeinfluss sind verfügbar.")
        async with self._command_lock:
            if hvac_mode == HVACMode.HEAT:
                self._check_room_control()
            if not self.available:
                raise HomeAssistantError("Raumeinfluss ist nicht verfügbar.")
            if self.hvac_mode != hvac_mode:
                await self.coordinator.async_write_control_register(
                    ROOM_INFLUENCE.address, int(hvac_mode == HVACMode.HEAT)
                )

    async def async_turn_on(self) -> None:
        await self.async_set_hvac_mode(HVACMode.HEAT)

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """A combined heat command verifies the new target before enabling it."""
        async with self._command_lock:
            self._check_room_control()
            if kwargs.get(ATTR_HVAC_MODE, self.hvac_mode) != HVACMode.HEAT:
                raise HomeAssistantError("Zum Ändern der Raumtemperatur zuerst Heizen wählen.")
            raw = setting_raw_value(ROOM_TARGET, kwargs.get(ATTR_TEMPERATURE))
            enable = self.hvac_mode == HVACMode.AUTO
            await self.coordinator.async_write_control_register(ROOM_TARGET.address, raw)
            if enable:
                self._check_room_control()
                await self.coordinator.async_write_control_register(ROOM_INFLUENCE.address, 1)


class NibeVentilation(NibeModeEntity, ClimateEntity):
    """Represent the ERS as a ventilation-only system with paired fan profiles."""

    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.FAN_ONLY]
    _attr_hvac_mode = HVACMode.FAN_ONLY
    _attr_supported_features = ClimateEntityFeature.FAN_MODE
    _attr_fan_modes = list(VENTILATION_MODES.values())

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(
            coordinator, REGISTERS_BY_KEY["ventilation_mode"], "Lüftungsanlage",
            VENTILATION_MODES,
        )

    @property
    def native_current_temperature(self) -> float | None:
        """Extract air at BT20 is the available indoor air measurement."""
        return self.value_for("ers_exhaust_air")

    @property
    def fan_mode(self) -> str | None:
        return self.mode_label

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        await self.async_write_mode(fan_mode)

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """FAN_ONLY is the only supported function. H104=0 means normal."""
        if hvac_mode != HVACMode.FAN_ONLY:
            raise HomeAssistantError("Die ERS unterstützt ausschließlich Lüftungsbetrieb.")
