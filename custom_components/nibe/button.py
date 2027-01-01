"""One-shot NIBE actions."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DeviceKey
from .coordinator import NibeCoordinator
from .entity import NibeEntity, NibeLocalEntity
from .registers import REGISTERS_BY_KEY


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up manual actions on their respective devices."""
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities([NibeExtraDhwButton(coordinator), NibeFilterResetButton(coordinator)])


class NibeFilterResetButton(NibeLocalEntity, ButtonEntity):
    """Offer the native press action only for a filter reminder."""

    _attr_icon = "mdi:air-filter"

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(
            coordinator, DeviceKey.ERS, "filter_alarm_reset", "Alarm Filterwechsel zurücksetzen"
        )

    @property
    def available(self) -> bool:
        """Cleared alarms are a healthy read, not a communication failure."""
        return super().available and len(self.coordinator.alarm_codes) == 2

    @property
    def icon(self) -> str:
        return "mdi:air-filter" if self.coordinator.filter_reset_available else "mdi:lock-outline"

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Make the scope and current guard visible in Home Assistant."""
        return {
            "alarm_registers": self.coordinator.alarm_codes,
            "reset_allowed": self.coordinator.filter_reset_available,
            "reset_scope": "Allgemeiner Alarmreset H22, nur bei Filtermeldung 222",
            "verification_status": "confirmed",
        }

    async def async_press(self) -> None:
        """Request one guarded reset pulse without changing the filter interval."""
        if self.coordinator.alarm_codes == {"1975": 0, "1976": 0}:
            return
        await self.coordinator.async_reset_filter_alarm()


class NibeExtraDhwButton(NibeEntity, ButtonEntity):
    """Write 1 once; the NIBE controller owns its timed reset."""

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, REGISTERS_BY_KEY["extra_dhw_switch"])
        self._attr_unique_id = f"{coordinator.entry.entry_id}_extra_dhw_one_shot"

    async def async_press(self) -> None:
        """Send exactly one activation write and do not send a reset write."""
        await self.coordinator.async_write_control_register(self.spec.address, 1)
