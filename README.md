# NIBE for Home Assistant · v0.6.0

> **Early development. Installation is currently discouraged.** Some register mappings and control actions still need testing on the target firmware. New installations start in read-only mode.

This custom integration connects Home Assistant to a NIBE controller over local Modbus TCP. One connection supplies three device pages. The project targets **Home Assistant Core 2026.12.4** and uses Home Assistant's shared Modbus integration.

| Equipment | What you can see |
| --- | --- |
| NIBE VVM S320 | Heating and hot water temperatures, target supply temperature, BF1 water flow, GP1 pump speed, degree minutes, auxiliary heating and energy tracking |
| NIBE F2050, tested with the F2050-6 | Compressor operation, runtime and starts, refrigerant readings, defrost, current COP and existing energy totals |
| NIBE ERS10-400 | Air temperatures, fan output, ventilation mode, estimated heat recovery and a candidate filter reminder |

## Install or update

1. Enable Modbus TCP on the controller. Record its host, TCP port (usually 502) and unit ID (usually 1).
2. In HACS, add [this repository](https://github.com/marcschmidt737-jpg/Nibe) as a custom **Integration** repository and download NIBE. For a manual installation, copy the entire `custom_components/nibe` directory into your Home Assistant configuration directory under `custom_components/nibe`.
3. Restart Home Assistant. For a new installation, open **Settings → Devices & services → Add integration → NIBE** and enter the connection details.
4. After an update, keep the existing configuration entry. Check the version and the two write permissions before using controls. Home Assistant can retain old entity IDs and custom names.

Setup reads input register 1. Normal polling runs every 30 seconds. A failed block leaves the other blocks available. The default 32-bit word order is **little** (low word first). Confirm this against the controller before changing it. The diagnostic option controls additional raw sensors. Register attributes include the address space, address, original words, divisor and verification notes.

## Control access for each device

The VVM S320 and ERS10-400 each have a **Read and write** switch in their configuration section. The integration options show the same settings as two checkboxes. Switching either one updates the local configuration and reloads the entry. Polling, setup and permission changes send no commands to the equipment.

- **Off** keeps the device read-only. You can still view measurements and enable diagnostic sensors.
- **On** enables the controls listed below for that device. The integration checks the device permission and the allowed value immediately before writing, then reads the register back.
- On upgrade from v0.5.0, both devices inherit the previous global write setting until you configure them individually. If you had enabled writes, review both switches.

| Device | Available controls | Allowed values |
| --- | --- | --- |
| VVM S320 | Hot water comfort, extra hot water duration and boost button | Small, medium or large. Duration 30–120 minutes. One press sends 1 once. The controller handles expiry. |
| VVM S320 | PV influence on heating and domestic hot water | Two independent on/off switches |
| ERS10-400 | Ventilation stage | Normal or stage 1–4. The controller can return to normal on its own timer. |
| ERS10-400 | Supply and extract fan targets, minimum exhaust temperature, filter reminder interval | Normal 1–100%, stages 1–4 0–100%, temperature 0–10 °C, interval 1–24 months |

A successful readback confirms that the controller returned the requested code. Check the physical effect separately. The bypass temperature remains read-only. Thermostat control is deferred until the temperature source and heating output are confirmed.

## Correct compressor hours

On the F2050-6 page, enter the **total missing hours** in the runtime correction box. Home Assistant stores one nonnegative whole-hour offset per configuration entry. The default is zero. Saving the same value again has no additional effect. Set it to zero to undo the correction. The original controller reading and historical records stay unchanged.

- **Corrected runtime** equals the device hours plus the saved correction.
- **Average runtime per start** equals corrected hours × 60 ÷ starts, in minutes. This sensor is unavailable when starts are zero or an input is missing.

For example, 1,000 recorded hours plus a 200-hour correction and 2,400 starts give 30 minutes per start. Check whether a counter drop persisted before including it. A short-lived drop that recovered would inflate the result.

## Interpret the readings

- **Energy totals** show the existing controller values from inputs 3821 (production) and 3823 (consumption) in kWh from the first valid reading. They are grouped under the F2050-6. Check which components the controller includes. The EME20 counter at 2180 belongs to the PV group. [NIBE S-series version history](https://www.nibe.eu/webdav/files/myuplink_changelog/nibe-n.pdf#page=12)
- **Current COP** uses thermal power (1806) divided by positive electrical power (2305). The operator verified this calculation. Hourly energy values at 2283 and 2285 may stay unchanged between energy log updates.
- **Long-term COP since setup** uses the increase in heat counters 1575 and 1577 divided by integrated electrical power from 2166. The tracker persists across restarts. It skips samples with missing data, decreasing heat counters or gaps over 120 seconds. It starts at the first valid sample and remains separate from the controller totals.
- **Compressor status** accepts raw 0 as off and raw 100 or 1 as on. Other codes are unknown. NIBE documents input 141 as a heating frequency limit. Compare the status with actual frequency (1803) before relying on it. Input 1968 stays a unitless fan diagnostic. [NIBE register list](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf)
- **Filter reminder** checks alarm numbers 1975 and 1976 for code 222. This general NIBE filter alarm needs confirmation on ERS 1. Other alarms can mask it. The reminder interval at holding register 119 is independent. No alarm reset is sent. [NIBE alarm codes](https://www.nibe.eu/sv-se/support/larmkoder?sv.12.11473d79186620520971f59.route=%2Fall%2Fnoah&sv.target=12.11473d79186620520971f59)
- **Heat recovery** estimates 100 × (supply air − outdoor air) ÷ (extract air − outdoor air) when the denominator is positive. Bypass and post-heating can affect this value.

## Project references

The detailed project notes are in German. See the [change log](CHANGELOG.md), [field checks and known issues](KNOWN_ISSUES.md), [register inventory](registermatrix.csv), [register guide and sources](registeruebersicht.md) and [implementation notes](architektur.md).
