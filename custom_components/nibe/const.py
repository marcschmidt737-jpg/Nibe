"""Constants for the NIBE integration."""

from __future__ import annotations

from enum import StrEnum

from homeassistant.const import Platform

DOMAIN = "nibe"
CONF_UNIT_ID = "unit_id"
CONF_WORD_ORDER = "word_order"
CONF_SHOW_DIAGNOSTICS = "show_diagnostics"
CONF_ENABLE_VERIFIED_CONTROLS = "enable_verified_controls"
CONF_VVM_WRITES = "vvm_write_enabled"
CONF_ERS_WRITES = "ers_write_enabled"
CONF_DHW_RUNTIME_OFFSET = "compressor_dhw_runtime_offset_hours"
CONF_RUNTIME_OFFSET = "compressor_runtime_offset_hours"
MAX_RUNTIME_OFFSET = 1_000_000
VENTILATION_MODES = {0: "Normal", 1: "Stufe 1", 2: "Stufe 2", 3: "Stufe 3", 4: "Stufe 4"}
HOT_WATER_MODES = {0: "Niedrig", 1: "Mittel", 2: "Hoch", 4: "Smart Control"}
FILTER_ALARM_CODE = 222

DEFAULT_PORT = 502
DEFAULT_UNIT_ID = 1
DEFAULT_UPDATE_SECONDS = 30
DEFAULT_OPTIONS = {
    CONF_WORD_ORDER: "little",
    CONF_SHOW_DIAGNOSTICS: True,
}

PLATFORMS = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SELECT,
    Platform.SWITCH,
    Platform.NUMBER,
    Platform.BUTTON,
    Platform.IMAGE,
    Platform.WATER_HEATER,
    Platform.CLIMATE,
]


class RegisterType(StrEnum):
    """Modbus register address spaces."""

    INPUT = "input"
    HOLDING = "holding"


class DeviceKey(StrEnum):
    """Logical NIBE devices shown in Home Assistant."""

    VVM = "vvm_s320"
    F2050 = "f2050_6"  # Stable device and entity IDs across the F2050 rename.
    ERS = "ers10_400"


DEVICE_NAMES = {
    DeviceKey.VVM: "NIBE VVM S320",
    DeviceKey.F2050: "NIBE F2050",
    DeviceKey.ERS: "NIBE ERS10-400",
}

F2050_CAPACITY_KW = {6: 6, 10: 10}

DEVICE_MODELS = {
    DeviceKey.VVM: "VVM S320, Inneneinheit Hydraulikmodul",
    DeviceKey.F2050: "F2050",
    DeviceKey.ERS: "ERS10-400, Kontrollierte Wohnraumlüftung",
}
