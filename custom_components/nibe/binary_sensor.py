"""NIBE operating states, ventilation faults and the filter reminder."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import FILTER_ALARM_CODE, DeviceKey
from .coordinator import NibeCoordinator
from .entity import NibeEntity, NibeLocalEntity
from .icons import alarm_icon
from .registers import REGISTERS_BY_KEY


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Keep operating states visible even with diagnostic sensors hidden."""
    coordinator: NibeCoordinator = entry.runtime_data.coordinator
    async_add_entities([
        NibeCompressorStatus(coordinator),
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
        NibeErsFault(coordinator),
    ])


class NibeCompressorStatus(NibeEntity, BinarySensorEntity):
    """Keep the original I141 Hz scaling and resolve ambiguous codes with I1803."""

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, REGISTERS_BY_KEY["max_compressor_frequency_heating"])

    @property
    def _status(self) -> tuple[bool | None, int | None]:
        reading = self.reading
        # decode_words already applied the original u16 / 100 conversion.
        if reading and not reading.error:
            if reading.value in (0, 1):
                return reading.value == 1, 141
            if reading.raw_value == 1:
                return True, 141
        data = self.coordinator.data
        actual = data.readings.get("compressor_frequency") if data else None
        if actual and not actual.error and actual.value is not None and actual.value >= 0:
            return actual.value > 0, 1803
        return None, None

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and self._status[0] is not None

    @property
    def is_on(self) -> bool | None:
        return self._status[0]

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        state, source = self._status
        return {
            **super().extra_state_attributes,
            "status_register": source,
            "status_code": int(state) if state is not None else None,
            "status_text": ("An" if state else "Aus") if state is not None else None,
        }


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
        if key == "additional_heat_steps":
            self._attr_translation_key = "additional_heat_active"

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Retain binary on/off for automations and expose the operator's wording."""
        attrs = super().extra_state_attributes
        if self.spec.key == "additional_heat_steps":
            state = self.is_on
            attrs["status_text"] = ("ja" if state else "nein") if state is not None else None
        return attrs

    @property
    def is_on(self) -> bool | None:
        """Only explicit active codes imply an active state."""
        reading = self.reading
        if reading is None or reading.error or reading.value is None:
            return None
        if reading.value == 0:
            return False
        return True if reading.value in self._active_codes else None


# VVM S320 with ERS 1 (AZ30). See registeruebersicht.md for sources and limits.
ERS_FAULTS = {
    113: "BT20 Abluftfühler",
    114: "BT21 Fortluftfühler",
    115: "BT22 Zuluftfühler",
    130: "BT23 Außenluftfühler",
    270: "Kommunikation mit ERS 1 gestört",
    388: "ERS 1 durch Niveauschalter blockiert",
}


class NibeErsFault(NibeLocalEntity, BinarySensorEntity):
    """Report only documented ERS 1 faults visible in the shared alarm slots."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, DeviceKey.ERS, "ers_fault", "Störung Wohnraumlüftung")

    @property
    def icon(self) -> str:
        return alarm_icon(self.is_on)

    @property
    def available(self) -> bool:
        return super().available and bool(self.coordinator.alarm_codes)

    @property
    def is_on(self) -> bool | None:
        codes = self.coordinator.alarm_codes
        if any(code in ERS_FAULTS for code in codes.values()):
            return True
        return False if len(codes) == 2 else None

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        codes = self.coordinator.alarm_codes
        active = sorted(ERS_FAULTS.keys() & codes.values())
        return {
            "alarm_registers": codes,
            "ers_fault_codes": active,
            "ers_fault_messages": [ERS_FAULTS[code] for code in active],
            "verification_status": "documented",
        }


class NibeFilterAlarm(NibeLocalEntity, BinarySensorEntity):
    """Look for a filter reminder in the two controller alarm slots."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator: NibeCoordinator) -> None:
        super().__init__(coordinator, DeviceKey.ERS, "filter_alarm", "Alarm Filterwechsel")

    @property
    def icon(self) -> str:
        return alarm_icon(self.is_on if self.available else None)

    @property
    def available(self) -> bool:
        """Never report a clear filter when no alarm register could be read."""
        return super().available and bool(self.coordinator.alarm_codes)

    @property
    def is_on(self) -> bool | None:
        """Other alarm numbers and the reminder interval do not trigger this."""
        codes = self.coordinator.alarm_codes
        if FILTER_ALARM_CODE in codes.values():
            return True
        return False if len(codes) == 2 else None

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Expose the numeric status and the evidence for field validation."""
        active = self.is_on if self.available else None
        return {
            "Wartung": active,
            "status_code": int(active) if active is not None else None,
            "status_text": ("Filterwechsel" if active else "Aus") if active is not None else None,
            "alarm_registers": self.coordinator.alarm_codes if self.available else {},
            "filter_alarm_code": FILTER_ALARM_CODE,
            "verification_status": "confirmed",
            "verification_note": "Filter reminder on the installed ERS. The controller alarm slots are shared.",
        }
