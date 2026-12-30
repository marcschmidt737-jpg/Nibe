# NIBE Custom Integration

Phase 4 read-only implementation for the NIBE VVM S320, F2050-6 and ERS10-400 setup. Target Home Assistant Core: **2026.12.4**. The integration uses Home Assistant's native `modbus` integration and its shared Modbus unit API; it does not open a separate Modbus connection.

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
- **32-bit word order:** `big` by default; confirm against the controller before interpreting 32-bit values.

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
