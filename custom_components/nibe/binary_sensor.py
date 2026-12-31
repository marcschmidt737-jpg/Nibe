"""NIBE operating states and a candidate filter reminder."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DeviceKey
from .coordinator import NibeCoordinator
from .entity import NibeEntity, NibeLocalEntity
from .registers import REGISTERS_BY_KEY

FILTER_ALARM_CODE = 222


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Keep operating states visible even with diagnostic sensors hidden."""
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities([
        NibeStateSensor(coordinator, "max_compressor_frequency_heating", (1,)),
        NibeStateSensor(coordinator, "extra_dhw_active", (1,)),
        NibeStateSensor(
            coordinator, "additional_heat_steps", (1, 2),
            "Zusatzheizung aktiv", "additional_heat_active",
        ),
        NibeStateSensor(
            coordinator, "defrost_raw", (1, 2),
            "Abtauung", "f2050_defrost_binary",
        ),
        NibeFilterAlarm(coordinator),
    ])


class NibeStateSensor(NibeEntity, BinarySensorEntity):
    """Interpret explicit scaled codes only. Unknown codes remain unknown."""

    def __init__(
        self,
        coordinator: NibeCoordinator,
        key: str,
        active_codes: tuple[int, ...],
        name: str | None = None,
        unique_suffix: str | None = None,
    ) -> None:
        super().__init__(coordinator, REGISTERS_BY_KEY[key])
        self._active_codes = active_codes
        if name:
            self._attr_name = name
        if unique_suffix:
            self._attr_unique_id = f"{coordinator.entry.entry_id}_{unique_suffix}"

    @property
    def is_on(self) -> bool | None:
        """I141 used to display raw 100 as 1 Hz. Also retain raw 1 support."""
        reading = self.reading
        if reading is None or reading.error or reading.value is None:
            return None
        if reading.value == 0:
            return False
        if self.spec.key == "max_compressor_frequency_heating" and reading.raw_value == 1:
            return True
        return True if reading.value in self._active_codes else None


class NibeFilterAlarm(NibeLocalEntity, BinarySensorEntity):
    """Look for a filter reminder in the two controller alarm slots."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, DeviceKey.ERS, "filter_alarm", "Alarm Filterwechsel")

    @property
    def _codes(self) -> dict[str, int]:
        data = self.coordinator.data
        codes: dict[str, int] = {}
        if data is not None:
            for key in ("alarm_number", "alarm_number_general"):
                reading = data.readings.get(key)
                if (
                    reading is not None
                    and not reading.error
                    and reading.raw_value is not None
                    and reading.raw_value >= 0
                ):
                    codes[str(reading.spec.address)] = reading.raw_value
        return codes

    @property
    def available(self) -> bool:
        """Never report a clear filter when no alarm register could be read."""
        return super().available and bool(self._codes)

    @property
    def is_on(self) -> bool | None:
        """Other alarm numbers and the reminder interval do not trigger this."""
        codes = self._codes
        if FILTER_ALARM_CODE in codes.values():
            return True
        return False if len(codes) == 2 else None

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Expose the numeric status and the evidence for field validation."""
        active = self.is_on if self.available else None
        return {
            "status_code": int(active) if active is not None else None,
            "status_text": ("Filterwechsel" if active else "Aus") if active is not None else None,
            "alarm_registers": self._codes if self.available else {},
            "filter_alarm_code": FILTER_ALARM_CODE,
            "verification_status": "probable",
            "verification_note": "Generic NIBE filter alarm. Confirm ERS 1 attribution on site.",
        }
