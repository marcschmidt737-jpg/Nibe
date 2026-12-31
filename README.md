# NIBE Custom Integration

> **Frühe Entwicklungsphase:** Diese Integration ist experimentell. Installation und Verwendung werden derzeit nicht empfohlen. Registerbedeutungen, Skalierungen und Schreibfunktionen sind noch nicht vollständig am konkreten Anlagen- und Firmwarestand geprüft.

NIBE integration for Home Assistant Core **2026.12.4**, read-only by default.

## Kompatibilität

- NIBE F2050 (live geprüft: F2050-6)
- NIBE VVM S320
- NIBE ERS10-400

The integration uses Home Assistant's native `modbus` integration and its shared Modbus unit API; it does not open a separate Modbus connection.

## Install for the practical check

1. Copy `custom_components/nibe` into the Home Assistant configuration directory under `custom_components/nibe`.
2. Restart Home Assistant Core 2026.12.4.
3. Add **NIBE** from **Settings → Devices & services → Add integration**.
4. Enter the Modbus TCP host, port (normally 502), and unit ID for Modbus 40.

The setup check reads input register 1 only. After setup, the coordinator reads the selected register blocks every 30 seconds. A failed block makes its sensors unavailable while successful blocks continue updating.

## Read-only data and optional controls

Relevant selected register sources, including open verification items, are published as sensors. Each sensor includes the register type and address, CSV title, source datatype, divisor, raw words, decoded raw value, verification status, and review note as attributes. Unknown enum values remain numbers. Requested holding-register controls are available only behind the opt-in option; the provisional COP is a derived sensor.

Register reads stay active by default. An opt-in option enables write controls for holding registers 56, 119, 225, 697, 1069 and 1070. Writes are range-limited and immediately read back. Register 56 accepts only documented values 0–2; register 225 is limited to the requested 30–120 minutes; register 119 to the CSV range 1–24; and 697/1069/1070 to the requested 0/1 values. The register-697 on/off interpretation and the register-225 minute scale still need a live comparison. Keep write controls disabled until you intend to use them.

## Options

- **Show diagnostic register sensors:** enabled by default.
- **Enable opt-in NIBE controls:** disabled by default; enables the selected holding-register controls described above.
- **32-bit word order:** `little` by default. The live test confirmed this with compressor starts (1489 = 3880) and degree minutes (-105.2 GM).

## Live-test values and energy sensors

The live test confirmed a 16-bit word order of `little` for the two-word values 1489 and 11. In the previous build, register 1481 returned raw `-32760` (`0x8008`) and register 1802 returned raw `-32768`; their resulting values were physically invalid. Both entities have since been removed from the active integration. No undocumented bit mask or replacement temperature/pressure is guessed.

Register 2305 is surfaced as **Elektrische Leistung aktuell** in kW. Register 1806 is labelled **Thermische Leistung aktuell** in kW, but its power boundary is not confirmed. **COP aktuell (vorläufig)** divides register 1806 by register 2305; its result must not be used for control or performance claims until both source values are verified.

Energy-log sensors 2283 and 2285, plus their sum, are labelled **letzte Stunde**. They are hour counters/log values and may keep the same state between NIBE log updates. The coordinator polls every 30 seconds; each entity now exposes `last_successful_coordinator_update` and `failed_register_blocks` so an unchanged value can be distinguished from a stale Modbus read.

Current compressor frequency is register 1803; requested compressor frequency is register 1854. Registers 301 and 302 (matrix rows 72/73) were removed from the selected entities. Register 364 is documented as S135 incoming air BT77, separate from evaporator BT16 at 1622; it is assigned to the VVM/S135 context and may be unavailable when S135 is not installed. BP9 dew point 551, suction gas 1481, low-pressure 1802 and raw low-pressure sensor 1902 were removed after the reported duplicate or unavailable values.

The F2050 fan sensor at register 557 remains available. Raw candidates 556, 1968 and 1974 were added for comparison because the displayed 557 value remained 0 rpm; the alternative CSV entries do not have a confirmed unit or scaling.

VVM S320 pump-mode registers 783 and 799 are exposed as read-only raw sensors. Register 783 is documented as auto/manual for SMO S40, not confirmed for VVM S320; register 799 has no verified enum. A Generic Thermostat entity is deferred because it needs a known temperature source and a confirmed, switchable heating output.

For ventilation filter service, register 119 is exposed as the configurable reminder interval (CSV range 1–24, default 3). The VVM S320 manual describes a filter-cleaning reminder in menu 1.2.6. A separate Modbus code for a filter-change alarm was not found in the checked matrix or manual.

The reported `2842.0 kWh` cannot be compared directly with register 2305's current-power value in kW. Keep the 2842.0 kWh value attached to its exact controller screen/register source before changing 2305's unit or scale.

## Practical verification checklist

Record the NIBE model and firmware version and compare the entities with the controller display or another trusted source:

- Confirm temperatures and scaling for BT1, BT2, BT3, BT6 and BT7.
- Compare F2050 temperatures, frequency and defrost raw value (1805); confirm codes 0/1/2 against actual defrost states.
- Compare the raw QN10 value (2196) with heating and domestic-hot-water operation; do not treat it as the complete system mode.
- Compare current frequency 1803 and requested frequency 1854 with the F2050 display.
- Compare fan register 557 with raw candidates 556, 1968 and 1974 during compressor operation.
- Compare the filter interval 119 with VVM menu 1.2.6 and confirm the unit/reminder timing.
- Compare ERS temperatures and fan readings with the ERS10-400 display.
- Capture raw words and check word order and scaling for 1489, 1491, 2305 and 2408.
- Register 1802 is removed from active entities; the CSV BP8 versus NIBE BP2 naming conflict remains only as a historical matrix note.
- Record raw values for 104, 694 and 1484 without assigning meanings to undocumented codes.
- Record 1129 as a raw domestic-hot-water mode value without assigning an enum.
- Confirm the source values for 1806 and 2305 before using the provisional COP.

Do not treat a matching value alone as proof of the register meaning. Record the observed display/source, timestamp, raw words, decoded value and firmware version in the project notes. No Modbus write is needed for this verification.

## Project files

- [`registermatrix.csv`](registermatrix.csv): complete reviewed CSV matrix and status.
- [`registeruebersicht.md`](registeruebersicht.md): source review, register findings and open verification items.
- [`architektur.md`](architektur.md): implementation architecture and phase status.
- [`CHANGELOG.md`](CHANGELOG.md): human-readable version history, starting at the documented alpha project baseline `v0.0.1a`.
- [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md): prioritized practical checks and known limitations with a fill-in template for measurements.
