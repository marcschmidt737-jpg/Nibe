# Compatibility · 1.0.0-rc.4

This public release candidate is unstable. Field reports cover one installation with a VVM S320 controller, an F2050-6 outdoor unit and an ERS10-400 ventilation unit. See the [test log](KNOWN_ISSUES.md) for individual checks.

| Component | Evidence | Scope and limitations |
| --- | --- | --- |
| NIBE VVM S320 | Field tested | Modbus TCP, heating circuit 1, BT50 room feedback, hot water and PV settings. Thermostat modes are Auto and Heat. Off stays disabled. |
| NIBE F2050-6 | Field tested | EB101 / EP14, type 21, size 6. Includes compressor counters, defrost, energy and long-term COP. The new hot water correction still needs a field test. |
| NIBE F2050-10 | Simulated model detection only | Size code 10 is recognized. Device operation has not been tested. |
| NIBE ERS10-400 | Field tested | ERS 1 / AZ30, five ventilation profiles, BT22 supply air, bypass and filter controls. No dedicated electrical power reading. |
| Home Assistant Core 2026.12.4 | Reference environment | Requires the native Modbus integration and network access to the controller. |
| Home Assistant Core 2026.9.0 | Declared minimum | Earlier versions are unsupported. The minimum version has not been tested separately. |

Use [Marketplace or a custom repository link](README.md#install-or-update) on Home Assistant 2026.11 or later. See the same guide for manual installation. A public Marketplace installation of this candidate still needs verification.

## Before testing another system

Check your controller's register list, accessory identifiers, word order and firmware. Write controls are active on installation. Verify readings locally before changing settings. Other variants, firmware combinations and standalone accessory setups are unverified.

When [reporting compatibility](https://github.com/marcschmidt737-jpg/Nibe/issues), include model, firmware, Home Assistant version, integration version and the feature tested. Omit serial numbers, addresses, credentials and personal history exports.
