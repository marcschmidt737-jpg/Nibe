![NIBE](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/custom_components/nibe/brand/logo.png)

# NIBE for Home Assistant · v0.7.0

> **Early development. Installation is currently discouraged.** ERS10-400 controls are enabled on installation and upgrade. VVM S320 controls remain optional. Check the readings on your controller before relying on them.

This custom integration connects Home Assistant to a NIBE controller over local Modbus TCP. One connection supplies three device pages. The project targets **Home Assistant Core 2026.12.4** and uses Home Assistant's shared Modbus integration.

| Equipment | What you can see |
| --- | --- |
| NIBE VVM S320 | Supply and hot water temperatures, BF1 water flow, GP1 pump speed, degree minutes, auxiliary heating, diverter valve and indoor unit submeter |
| NIBE F2050, tested with the F2050-6 | Compressor operation, average runtime per start for today and overall, refrigerant readings, defrost, current and long-term COP, hourly and cumulative energy |
| NIBE ERS10-400 | Air temperatures, read-only bypass temperature, fan output, ventilation mode, estimated heat recovery and a filter reminder candidate |

## Install or update

1. Enable Modbus TCP on the controller. Record its host, TCP port (usually 502) and unit ID (usually 1).
2. In the Home Assistant Marketplace or HACS, add [this repository](https://github.com/marcschmidt737-jpg/Nibe) as a custom **Integration** repository and download NIBE. For manual installation, copy the complete `custom_components/nibe` folder into your Home Assistant configuration directory under `custom_components/nibe`.
3. Restart Home Assistant. For a new installation, open **Settings → Devices & services → Add integration → NIBE** and enter the connection details.
4. After updating, keep the existing configuration entry. Check the version and VVM write permission. Review automations that used the old controls. Existing custom names and entity IDs can still refer to the original device.

Setup reads input register 1. Normal polling runs every 30 seconds. A failed block leaves the other blocks available. The default 32-bit word order is **little** (low word first). Confirm this against the controller before changing it. The diagnostic option controls additional raw sensors. Register attributes include the address, original words, scaling and verification notes.

## Device controls

**VVM S320** starts read-only for a new entry. Use its device switch or **NIBE → Configure → Settings** to allow writes. The existing permission survives an upgrade.

**ERS10-400** always exposes its controls. An earlier read-only selection no longer applies. Each fan target and the filter interval has a single input showing its current value. The bypass temperature remains a regular read-only sensor.

| Device | Available controls | Allowed values |
| --- | --- | --- |
| VVM S320 | Hot water comfort, extra hot water duration and boost button | Small, medium or large. Duration 30–120 minutes. One press sends 1 once. The controller handles expiry. |
| VVM S320 | PV influence on heating and domestic hot water | Two independent on/off switches |
| ERS10-400 | Ventilation stage | Normal or stage 1–4. The controller can return to normal on its own timer. |
| ERS10-400 | Supply and extract fan targets, filter reminder interval | Normal 1–100%, stages 1–4 0–100%, interval 1–24 months |

The integration validates each address and value before writing, then reads it back. Check the physical effect separately. Installation, polling and permission changes do not write to the equipment. The F2050-6 has no Modbus write controls. Thermostat control is deferred until the temperature source and heating output are confirmed.

## Correct compressor hours

1. Open **Settings → Devices & services → NIBE → Configure → Compressor runtime correction**. The previously saved correction appears above an empty field.
2. Enter the **total missing hours** as a whole number and select **OK**. Review the value in the confirmation dialog.
3. Choose **Yes** to replace the correction, or **Cancel** to discard it. The field is blank on the next entry either way. Enter and confirm zero to clear the saved correction.

The correction is stored locally in Home Assistant. The controller counter and its history stay unchanged. Upgrading retains the old correction. The previous direct number control is removed so every change goes through confirmation.

- **Corrected runtime** adds the saved correction to the original hours.
- **Ø Compressor runtime** divides corrected hours by the total start count. Both averages show hours and minutes (`h:mm`), rounded to the nearest minute. The `average_minutes` attribute provides a numeric value for automations.
- **Ø Compressor runtime today** divides the increase in measured hours by the increase in starts since the first valid reading of the local day. It covers heating and hot water together. It ignores manual corrections and survives restarts. A counter rollback or word order change starts a fresh interval. The `tracking_since` attribute shows its start.
- Averages are unavailable without a valid start count or with zero starts. The source counts whole hours. Early in the day the displayed average can remain `0:00` until the next hour increment.

For example, 1,000 recorded hours plus a 200-hour correction and 2,400 starts give `0:30` per start. Only correct persistent counter drops.

## Interpret the readings

- **Energy totals** on the F2050-6 show existing kWh readings from inputs 3821 (production) and 3823 (consumption). Separate thermal meters 1577 and 1575 cover heating and hot water. [NIBE S-series version history](https://www.nibe.eu/webdav/files/myuplink_changelog/nibe-n.pdf#page=12)
- **Current COP** divides thermal power (1806) by electrical input power (2305). The operator verified this calculation. Hourly output (2283 and 2285) and consumption (2291 and 2293) can stay unchanged between energy log updates.
- **Long-term COP** now divides total production (3821) by total consumption (3823). The ratio uses the controller's full counter history and requires a common measurement period. Both COP sensors require valid readings and a positive denominator. The old since-setup meters and unavailable input 2166 are retired.
- **EME20 energy** (2180) appears under VVM diagnostics. NIBE associates it with the PV interface. Its value alone cannot identify PV electricity consumed by the heat pump. Compare changes with the inverter's production meter over the same period. [NIBE Modbus reference, page 15](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=15)
- **Compressor status** retains the original input 141 conversion (raw ÷ 100). A result of 0 means off and 1 means on. Raw 1 remains supported. For other values or a failed read, the sensor uses actual compressor frequency (1803), with 0 Hz off and positive frequency on. The `status_register` attribute identifies the source. NIBE describes 141 as a heating frequency limit. Verify operation on the controller. [NIBE register list](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=3)
- **Filter reminder** checks alarm numbers 1975 and 1976 for code 222. This general NIBE filter alarm needs confirmation on ERS 1. Other alarms can mask it. The reminder interval at holding register 119 is independent. No alarm reset is sent. [NIBE alarm codes](https://www.nibe.eu/sv-se/support/larmkoder?sv.12.11473d79186620520971f59.route=%2Fall%2Fnoah&sv.target=12.11473d79186620520971f59)
- **Heat recovery** estimates 100 × (supply air − outdoor air) ÷ (extract air − outdoor air) when the denominator is positive. Bypass and post-heating can affect this value.

## Project references

The detailed project notes are in German. See the [change log](CHANGELOG.md), [field checks and known issues](KNOWN_ISSUES.md), [register inventory](registermatrix.csv), [register guide and sources](registeruebersicht.md) and [implementation notes](architektur.md).
