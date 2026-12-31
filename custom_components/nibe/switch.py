"""Local device permissions and opt-in NIBE holding-register switches."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import WRITE_OPTIONS, DeviceKey
from .coordinator import NibeCoordinator
from .entity import NibeEntity, NibeLocalEntity
from .registers import REGISTERS_BY_KEY

SWITCH_KEYS = (
    "pv_heating_influence",
    "pv_dhw_influence",
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Always show local access switches, even in read-only mode."""
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    entities: list[SwitchEntity] = [
        NibeWritePermission(coordinator, device) for device in WRITE_OPTIONS
    ]
    if coordinator.writes_enabled(DeviceKey.VVM):
        entities.extend(
            NibeRegisterSwitch(coordinator, REGISTERS_BY_KEY[key]) for key in SWITCH_KEYS
        )
    async_add_entities(entities)


class NibeWritePermission(NibeLocalEntity, SwitchEntity):
    """Change one local permission without sending a command to NIBE."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:checkbox-marked-outline"

    def __init__(self, coordinator: NibeCoordinator, device: DeviceKey) -> None:
        super().__init__(coordinator, device, "write_enabled", "Schreiben und Lesen")

    @property
    def available(self) -> bool:
        """Allow access to be revoked while the controller is offline."""
        return True

    @property
    def is_on(self) -> bool:
        """Use the same setting as the options form and the write guard."""
        return self.coordinator.writes_enabled(self.device)

    def _set_access(self, enabled: bool) -> None:
        entry = self.coordinator.entry
        self.hass.config_entries.async_update_entry(
            entry, options={**entry.options, WRITE_OPTIONS[self.device]: enabled}
        )
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable the controls for this device."""
        self._set_access(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Return to read-only access for this device."""
        self._set_access(False)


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
