# NIBE Custom Integration

Read-only NIBE integration for Home Assistant Core **2026.12.4**.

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

## Read-only and open data

Relevant selected register sources, including open verification items, are published as sensors. Each sensor includes the register type and address, CSV title, source datatype, divisor, raw words, decoded raw value, verification status, and review note as attributes. Unknown enum values remain numbers. Open sources do not become controls or derived COP/mode entities.

Register 56 is the only optional write path. Its select entity is disabled by default and, if enabled in the NIBE options, accepts only the documented values 0–2. The integration writes the selected value and verifies it with an immediate readback. CSV values 3 and 4 are never offered.

## Options

- **Show diagnostic register sensors:** enabled by default.
- **Enable verified control entities:** disabled by default.
- **32-bit word order:** `little` by default. The live test confirmed this with compressor starts (1489 = 3880) and degree minutes (-105.2 GM).

## Live-test values and energy sensors

The live test confirmed a 16-bit word order of `little` for the two-word values 1489 and 11. NIBE documents suction-gas register 1481 as signed 16-bit with divisor 10. The live result `-3276.0 °C` corresponds to raw `-32760` (`0x8008`). No NIBE bit mask for this temperature is documented, so this out-of-range value is reported unavailable instead of being changed to a guessed temperature. Register 1802's `-3276.8 bar` is raw `-32768`, which is treated as an invalid sensor value.

Register 2305 is surfaced as **Aktuelle elektrische Leistungsaufnahme** in kW. Thermal energy sensors 2283 and 2285, plus their summed sensor, are assigned to the F2050 device and labelled **heute** as requested. NIBE documentation describes 2283/2285 as last/current-hour energy, so the daily interval must be compared with the controller before treating these values as daily totals. Register 1806 is shown as **F2050 Leistung (Systemgrenze offen)** because its electrical versus thermal meaning is not verified. Requested compressor frequencies 301 and 302 are also assigned to the F2050 device; NIBE documents divisor 10 for 301, while 302 retains the CSV divisor until its mapping is verified.

The reported `2842.0 kWh` cannot be compared directly with register 2305's current-power value in kW. Keep the 2842.0 kWh value attached to its exact controller screen/register source before changing 2305's unit or scale.

## Practical verification checklist

Record the NIBE model and firmware version and compare the entities with the controller display or another trusted source:

- Confirm temperatures and scaling for BT1, BT2, BT3, BT6 and BT7.
- Compare F2050 temperatures, frequency and defrost raw value (1805); confirm codes 0/1/2 against actual defrost states.
- Compare the raw QN10 value (2196) with heating and domestic-hot-water operation; do not treat it as the complete system mode.
- Compare requested compressor frequencies (141, 301, 302 and 1854) with the active device and its displayed values.
- Compare ERS temperatures and fan readings with the ERS10-400 display.
- Capture raw words and check word order and scaling for 1489, 1491, 2305 and 2408.
- Keep 1802's CSV BP8 versus published BP2 naming conflict open until the physical source is identified.
- Record raw values for 104, 694 and 1484 without assigning meanings to undocumented codes.
- Record 1129 as a raw domestic-hot-water mode value without assigning an enum.
- Confirm the source and time-window behavior of energy-log registers before deriving COP.

Do not treat a matching value alone as proof of the register meaning. Record the observed display/source, timestamp, raw words, decoded value and firmware version in the project notes. No Modbus write is needed for this verification.

## Project files

- [`registermatrix.csv`](registermatrix.csv): complete reviewed CSV matrix and status.
- [`registeruebersicht.md`](registeruebersicht.md): source review, register findings and open verification items.
- [`architektur.md`](architektur.md): implementation architecture and phase status.
- [`CHANGELOG.md`](CHANGELOG.md): human-readable version history, starting at the documented alpha project baseline `v0.0.1a`.
- [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md): prioritized practical checks and known limitations with a fill-in template for measurements.

