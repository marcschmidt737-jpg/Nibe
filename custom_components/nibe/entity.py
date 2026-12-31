"""Shared entity helpers for NIBE devices."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DEVICE_MODELS, DEVICE_NAMES, DOMAIN, DeviceKey
from .coordinator import NibeCoordinator
from .modbus import RegisterReading
from .registers import RegisterSpec


class NibeLocalEntity(CoordinatorEntity[NibeCoordinator]):
    """Local or derived entity on one controller device."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: NibeCoordinator, device: DeviceKey, key: str, name: str
    ) -> None:
        super().__init__(coordinator)
        self.device = device
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{device.value}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.entry.entry_id}_{device.value}")},
            manufacturer="NIBE",
            model=DEVICE_MODELS[device],
            name=DEVICE_NAMES[device],
        )


class NibeEntity(CoordinatorEntity[NibeCoordinator]):
    """A register-backed NIBE entity."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: NibeCoordinator, spec: RegisterSpec) -> None:
        super().__init__(coordinator)
        self.spec = spec
        self._attr_name = spec.entity_name
        self._attr_unique_id = (
            f"{coordinator.entry.entry_id}_{spec.register_type.value}_"
            f"{spec.address}_{spec.key}"
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.entry.entry_id}_{spec.device.value}")},
            manufacturer="NIBE",
            model=DEVICE_MODELS[spec.device],
            name=DEVICE_NAMES[spec.device],
        )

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
