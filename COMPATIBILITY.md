# Compatibility · 1.0.2

Version 1.0.2 retains the devices, register addresses and units of 1.0.0. The register mappings come from one installation with a VVM S320 controller, an F2050-6 outdoor unit and an ERS10-400 ventilation unit. See the [test log](KNOWN_ISSUES.md) for individual checks.

| Component | Evidence | Scope and limitations |
| --- | --- | --- |
| NIBE VVM S320 | Field tested | Modbus TCP, heating circuit 1, BT50 room feedback, hot water and PV settings. Auto follows the heating curve. Heat adds BT50 room feedback. Both PV switches require a PV source configured on the main controller. |
| NIBE F2050-6 | Field tested | EB101 / EP14, type 21, size 6. Includes compressor counters, defrost, energy and long-term COP. The separate hot water runtime correction passed field testing in RC4. |
| NIBE F2050-10 | Simulated model detection only | Size code 10 is recognized. Device operation has not been tested. |
| NIBE ERS10-400 | Field tested | ERS 1 / AZ30, five ventilation profiles, BT22 supply air, bypass and filter controls. No dedicated electrical power reading. The new ERS 1 alarm decoding is based on documentation and simulated readings. Field confirmation is pending. |
| Home Assistant Core 2026.12.4 | Reference environment | Requires the native Modbus integration and network access to the controller. |
| Home Assistant Core 2026.9.0 | Declared minimum | Earlier versions are unsupported. The minimum version has not been tested separately. |

Use [Marketplace or a custom repository link](README.md#install-or-update) on Home Assistant 2026.11 or later. See the same guide for manual installation. The [optional color card](README.md#icons-and-dashboard-colors) is separate from the integration. The operator confirmed the icons in RC5. The operator confirmed the Marketplace installation (KI-48) and COP statistics (KI-51). See the [Energy dashboard setup](README.md#energy-dashboard) for meter assignments.

## Scope of control

The VVM S320 provides a shared Modbus TCP connection for all three devices.
The VVM and ERS expose selected convenience settings. The NIBE controller
continues to regulate the system. The F2050 is read-only. See the thermostat
guide in [German](README.md#raumthermostat) or [English](README.md#room-thermostat).

## Before using another system

Check your controller's register list, accessory identifiers, word order and firmware. Write controls are active on installation. Verify readings locally before changing settings. Other variants, firmware combinations and standalone accessory setups are unverified.

When [reporting compatibility](https://github.com/marcschmidt737-jpg/Nibe/issues), include model, firmware, Home Assistant version, integration version and the feature tested. Omit serial numbers, addresses, credentials and personal history exports.
