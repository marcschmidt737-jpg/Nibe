"""Shared entity helpers for NIBE devices."""

from __future__ import annotations

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DEVICE_MODELS, DEVICE_NAMES, DOMAIN, F2050_CAPACITY_KW, DeviceKey
from .coordinator import NibeCoordinator
from .icons import register_icon
from .modbus import RegisterReading
from .registers import RegisterSpec


def nibe_device_info(coordinator: NibeCoordinator, device: DeviceKey) -> DeviceInfo:
    """Describe the installed variant from the first poll, keeping stable identifiers."""
    model = DEVICE_MODELS[device]
    if device == DeviceKey.F2050:
        if coordinator.last_update_success and coordinator.data is not None:
            readings = coordinator.data.readings
            size = readings.get("eb101_size")
            kind = readings.get("eb101_type")
            if size and not size.error and size.raw_value in F2050_CAPACITY_KW:
                model = f"{model}-{size.raw_value}"
            if kind and not kind.error and kind.raw_value == 21:
                model += ", Luft-Wasser-Wärmepumpe"
    return DeviceInfo(
        identifiers={(DOMAIN, f"{coordinator.entry.entry_id}_{device.value}")},
        manufacturer="Nibe Energy Systems",
        model=model,
        name=DEVICE_NAMES[device],
    )


class NibeBaseEntity(CoordinatorEntity[NibeCoordinator]):
    """Read values only from a successfully updated controller."""

    _attr_has_entity_name = True

    def value_for(self, key: str) -> int | float | None:
        """Return a live value only from a successfully read register."""
        data = self.coordinator.data
        if data is None or not self.coordinator.last_update_success:
            return None
        reading = data.readings.get(key)
        return reading.value if reading and not reading.error else None


class NibeLocalEntity(NibeBaseEntity):
    """Local or derived entity on one controller device."""

    def __init__(
        self, coordinator: NibeCoordinator, device: DeviceKey, key: str, name: str
    ) -> None:
        super().__init__(coordinator)
        self.device = device
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{device.value}_{key}"
        self._attr_device_info = nibe_device_info(coordinator, device)


class NibeEntity(NibeBaseEntity):
    """A register-backed NIBE entity."""

    def __init__(self, coordinator: NibeCoordinator, spec: RegisterSpec) -> None:
        super().__init__(coordinator)
        self.spec = spec
        self._attr_icon = register_icon(spec.key)
        self._attr_name = spec.entity_name
        self._attr_unique_id = (
            f"{coordinator.entry.entry_id}_{spec.register_type.value}_"
            f"{spec.address}_{spec.key}"
        )
        self._attr_device_info = nibe_device_info(coordinator, spec.device)

    @property
    def reading(self) -> RegisterReading | None:
        """Return the most recent decoded reading."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.readings.get(self.spec.key)

    @property
    def available(self) -> bool:
        """Only expose this entity as available when its own block succeeded."""
        reading = self.reading
        return super().available and reading is not None and reading.error is None

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Include raw words and review information to support field validation."""
        reading = self.reading
        return {
            "register_type": self.spec.register_type.value,
            "register_address": self.spec.address,
            "csv_title": self.spec.title,
            "csv_data_type": self.spec.data_type,
            "csv_divisor": self.spec.divisor,
            "raw_words": list(reading.raw_words) if reading else [],
            "raw_value": reading.raw_value if reading else None,
            "scaled_value": reading.value if reading else None,
            "verification_status": self.spec.verification,
            "verification_note": self.spec.verification_note or None,
            "read_error": reading.error if reading else "No coordinator data",
            "last_successful_coordinator_update": (
                self.coordinator.data.updated_at.isoformat()
                if self.coordinator.data is not None
                else None
            ),
            "failed_register_blocks": list(self.coordinator.data.failed_blocks)
            if self.coordinator.data is not None
            else [],
        }


class NibeModeEntity(NibeEntity):
    """Share one verified register mapping between a device and its selector."""

    def __init__(
        self, coordinator: NibeCoordinator, spec: RegisterSpec, name: str,
        modes: dict[int, str],
    ) -> None:
        super().__init__(coordinator, spec)
        self._attr_name = name
        self._modes = modes
        self._codes = {label: code for code, label in modes.items()}

    @property
    def mode_label(self) -> str | None:
        value = self.value_for(self.spec.key)
        return self._modes.get(int(value)) if value is not None else None

    async def async_write_mode(self, label: str) -> None:
        if label not in self._codes:
            raise HomeAssistantError(f"Unbekannter NIBE-Modus {label}")
        await self.coordinator.async_write_control_register(self.spec.address, self._codes[label])
