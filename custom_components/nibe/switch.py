"""Opt-in NIBE holding-register switches."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_ENABLE_VERIFIED_CONTROLS
from .coordinator import NibeCoordinator
from .entity import NibeEntity
from .registers import REGISTERS_BY_KEY

SWITCH_KEYS = (
    "pv_heating_influence",
    "pv_dhw_influence",
    "extra_dhw_switch",
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up requested switches only when opt-in writes are enabled."""
    if not entry.options.get(CONF_ENABLE_VERIFIED_CONTROLS, False):
        return
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities(
        [NibeRegisterSwitch(coordinator, REGISTERS_BY_KEY[key]) for key in SWITCH_KEYS]
    )


class NibeRegisterSwitch(NibeEntity, SwitchEntity):
    """Switch backed by an explicitly enabled NIBE holding register."""

    _attr_device_class = SwitchDeviceClass.SWITCH
    _attr_entity_category = EntityCategory.CONFIG

    @property
    def is_on(self) -> bool:
        """Treat a non-zero controller value as active."""
        reading = self.reading
        return reading is not None and reading.value is not None and reading.value != 0

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Write the user-requested active value and verify it by readback."""
        await self.coordinator.async_write_control_register(self.spec.address, 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Write the inactive value and verify it by readback."""
        await self.coordinator.async_write_control_register(self.spec.address, 0)
