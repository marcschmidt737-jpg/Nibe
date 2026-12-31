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
CONF_RUNTIME_OFFSET = "compressor_runtime_offset_hours"
MAX_RUNTIME_OFFSET = 1_000_000
VENTILATION_MODES = ("Normal", "Stufe 1", "Stufe 2", "Stufe 3", "Stufe 4")
ADDITIONAL_HEAT_STATES = ("Aus", "Stufe 1", "Stufe 2")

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
]


class RegisterType(StrEnum):
    """Modbus register address spaces."""

    INPUT = "input"
    HOLDING = "holding"


class DeviceKey(StrEnum):
    """Logical NIBE devices shown in Home Assistant."""

    VVM = "vvm_s320"
    F2050 = "f2050_6"
    ERS = "ers10_400"


WRITE_OPTIONS = {
    DeviceKey.VVM: CONF_VVM_WRITES,
    DeviceKey.ERS: CONF_ERS_WRITES,
}

DEVICE_NAMES = {
    DeviceKey.VVM: "NIBE VVM S320",
    DeviceKey.F2050: "NIBE F2050-6",
    DeviceKey.ERS: "NIBE ERS10-400",
}

DEVICE_MODELS = {
    DeviceKey.VVM: "VVM S320",
    DeviceKey.F2050: "F2050-6",
    DeviceKey.ERS: "ERS10-400",
}
