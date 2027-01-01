![NIBE](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/custom_components/nibe/brand/logo.png)

# NIBE for Home Assistant · v1.0.0-rc.5

> **Public release candidate · Unstable.** Testing is open to everyone under the [public evaluation license](LICENSE). Installation on systems that require stable operation is discouraged. VVM S320 and ERS10-400 controls are enabled on installation and upgrade. Review existing automations before restarting. Check the readings on your controller before relying on them.

Custom HA Integration for Nibe VVM S320, F2050, ERS10-400

[Compatibility list and test coverage](COMPATIBILITY.md) · [Open checks](KNOWN_ISSUES.md) · [Changelog](CHANGELOG.md)

This custom integration connects Home Assistant to a NIBE controller over local Modbus TCP. One connection supplies three device pages. The project targets **Home Assistant Core 2026.12.4** and uses Home Assistant's shared Modbus integration.

| Equipment | What you can see |
| --- | --- |
| NIBE VVM S320 | Room thermostat with BT50, hot water tank with BT7, heating curve, supply target, frost protection, water temperatures, BF1 flow, GP1 pump speed, degree minutes, auxiliary heating and indoor unit power |
| NIBE F2050, tested with the F2050-6 | Compressor operation, average runtime per start for today and overall, refrigerant readings, defrost, current and long-term COP, hourly and cumulative energy |
| NIBE ERS10-400 | Ventilation climate entity with five profiles, supply air temperature, adjustable bypass setting, fan output, estimated heat recovery and a guarded filter reset |

## Access and testing

Anyone may download and test the unmodified integration privately and noncommercially on systems under their control. No invitation is required. Review the [license](LICENSE) and [known issues](KNOWN_ISSUES.md) first. The owner maintains the repository. [Issue reports](https://github.com/marcschmidt737-jpg/Nibe/issues), feature requests and pull requests from forks are welcome. See the [contribution and version policy](CONTRIBUTING.md).

## Install or update

[![Open NIBE in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=marcschmidt737-jpg&repository=Nibe&category=integration)

### Marketplace · Home Assistant 2026.11 and later

1. Enable Modbus TCP on the controller. Record its host, TCP port (usually 502) and unit ID (usually 1).
2. Use the Marketplace button above or go to **Settings → Marketplace → Add from link**. Connect GitHub if prompted. Paste the custom repository URL `https://github.com/marcschmidt737-jpg/Nibe` under **GitHub link**. Select **Add**. If asked for the type, choose **Integration**.
3. Open NIBE and select **Install**. To select a published candidate such as `1.0.0-rc.5`, use the version picker. Enable **Include pre-releases** in the project menu for future RC updates. [Marketplace guide](https://www.home-assistant.io/integrations/marketplace/) · [Pre-release updates](https://contributors.home-assistant.io/marketplace/guides/releases/)
4. Restart Home Assistant. For a new installation, open **Settings → Devices & services → Add integration → NIBE** and enter the connection details.
5. When updating, keep the existing configuration entry. Check the version on the NIBE page. User-defined names and existing entity IDs may retain previous wording.

### Other installation options

- **Earlier Home Assistant versions with HACS installed.** Open HACS → ⋮ → **Custom repositories**, enter `https://github.com/marcschmidt737-jpg/Nibe`, choose **Integration** and select **Add**. Download NIBE and restart Home Assistant. [HACS custom repositories](https://www.hacs.xyz/docs/faq/custom_repositories/)
- **Manual installation.** Copy the full `custom_components/nibe` directory from the chosen release into `/config/custom_components/nibe`. Restart Home Assistant and add NIBE under Devices & services.

### Upgrade notes

- **1.0.0-rc.5.** The final planned candidate updates icons across all three devices. Existing IDs, measurements and controls are unchanged. See [icons and dashboard colors](#icons-and-dashboard-colors). If you already use the optional filter reset card, update its file too.
- **1.0.0-rc.4.** A second [runtime correction](#correct-compressor-hours) is available for hot water. It starts at zero. Existing total corrections and entity IDs are retained. No reconfiguration is required.
- **1.0.0-rc.3.** Switching to Heat from Auto now uses a fresh BT50 reading as the initial setpoint. Current COP supports long-term statistics. Automations checking the old idle text should now use the `status_text` attribute. The energy log groups production and consumption by name. Existing entity IDs are retained.
- **1.0.0-rc.2.** The room target number is an input-only field. Review automations that previously read its state. Switching the HA thermostat from Heat to Auto now resets the room target to **20 °C**. If you use the [optional dashboard card](docs/nibe-room-target.js), replace the file in `/config/www/` and reload the dashboard.
- **Upgrading from before 1.0.0-rc.1.** Replace any reference to the old H210 diagnostic sensor with the new room influence factor number under **Configuration**. The unavailable GP6 sensor has been removed. The device names and identifiers stay unchanged. All three devices list Nibe Energy Systems as their manufacturer. The ERS and VVM model descriptions now include the device type.
- **Upgrading from before 0.9.2.** The device name stays **NIBE F2050**. Setup now uses I1453 to show the model suffix for sizes 6 and 10. Type 21 in I1452 adds the air-to-water description. Remove references to the retired I1452 diagnostic sensor. Check automations for whole-degree hot water settings and the new yes/no states of H202.
- **Upgrading from before 0.9.1.** Replace references to the ERS bypass sensor with the new number entity H1044. Check templates that expect numeric states for alarms, defrost details or current COP. The raw alarm and defrost codes remain available as `raw_value`.
- Update dashboard and automation references to the two design temperature sensors. Their values now appear as editable number entities. The PV switches and the extra hot water button replace their three duplicate diagnostic readings. The separate boost status and countdown remain available as sensors.

Setup reads input register 1. Normal polling runs every 30 seconds. A failed block leaves the other blocks available. The default 32-bit word order is **little** (low word first). Confirm this against the controller before changing it. The diagnostic option controls additional raw sensors. Register attributes include the address, original words, scaling and verification notes.

## Icons and dashboard colors

RC5 sets the default [Home Assistant entity icons](https://contributors.home-assistant.io/core/entities/entity-class/) for all three devices. An icon you previously assigned in Home Assistant can override the default. Clear that override to see the new symbol. Native pages use Home Assistant's theme and state colors.

For the colors below, add the optional [NIBE dashboard card](docs/nibe-icons.js). It reads existing states locally. Selecting a row opens Home Assistant's entity details. The card sends no commands.

| Reading | Symbol and color on the optional card |
| --- | --- |
| ERS temperatures | Red high thermometer for BT20 and BT22. Blue low thermometer for BT21 and BT23. |
| F2050 temperatures | Red for BT12, violet for BT14, blue for BT15 and light blue for BP8 and BT16. Colors identify the probe, independent of the reading. |
| VVM heating circuit | Red for BT2 supply, blue for BT3 return. A check mark identifies the target. |
| Thermal output, production and heat recovery | Orange heat waves. |
| Electrical power and consumption | Amber outlined lightning bolt. |
| Ventilation | Teal fan. Both measured fan outputs use a downward chevron. Automatic profile selection uses a fan marked A. |
| Controller alarms and filter reminder | Green outlined beacon when clear, red solid beacon when active. Unknown or unavailable readings are grey. Only code 222 triggers the filter reminder. |
| Defrost and defrost detail | Blue melting snowflake when idle, red during active or passive defrost. The detail sensor identifies the type. |

### Add the color card

1. Save [nibe-icons.js](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/docs/nibe-icons.js) as `/config/www/nibe-icons.js`. The integration installer does not copy files from `docs`.
2. Register `/local/nibe-icons.js` as a JavaScript module in [dashboard resources](https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/). Reload the dashboard.
3. Add a manual card. Replace the example ID with any existing entity on the desired device. Repeat for the other devices. The card uses the device registry, so a custom device name is fine.

```yaml
type: custom:nibe-icons
device_entity: sensor.nibe_ers10_400_bt22_zulufttemperatur
```

For a shorter list or a mix of devices, use `entities` instead. Copy the actual IDs from your installation. Existing IDs can differ after an upgrade.

```yaml
type: custom:nibe-icons
title: NIBE
entities:
  - sensor.nibe_vvm_s320_alarm
  - binary_sensor.nibe_ers10_400_alarm_filterwechsel
  - binary_sensor.nibe_f2050_abtauung
```

## Device controls

The supported controls are available even if an older installation had writes disabled. The diagnostics setting only affects additional read-only sensors. Setup, polling, changing options and restarting do not send commands to the equipment. The F2050 remains read-only.

| Device | Control | Allowed values |
| --- | --- | --- |
| VVM S320 | Heating curve and offset | 0–15 and −10 to +10, in whole steps |
| VVM S320 | Design outdoor temperature (H140) and temperature difference at design conditions (H141) | −40.0 to +20.0 °C and 1.0 to 25.0 °C, both in 0.1 °C steps |
| VVM S320 | Room influence factor (H210) | 0.0–6.0 in 0.1 steps. Changes are read back from the controller. |
| VVM S320 | Room thermostat | Auto or Heat. Enter 16.0–25.0 °C in 0.1 °C steps in Heat mode. Heat → Auto resets the target to 20 °C. |
| VVM S320 | Hot water start and stop temperatures | Six configuration boxes, 5–70 °C in 1 °C steps, subject to the other thresholds |
| VVM S320 | Hot water comfort | Low (0), medium (1), high (2), Smart Control (4) |
| VVM S320 | Extra hot water | One press sends 1 once. The controller handles expiry. Remaining minutes are a read-only sensor. Zero or an empty timer displays as inactive. |
| VVM S320 | PV influence on heating and domestic hot water | Two independent on/off switches |
| ERS10-400 | Bypass temperature (H1044) | 2–10 °C in whole degrees, current setting shown under Configuration |
| ERS10-400 | Ventilation stage | Normal or stage 1–4. The controller can return to normal on its own timer. |
| ERS10-400 | Supply and extract fan targets, filter reminder interval | Normal 1–100%, stages 1–4 0–100%, interval 1–24 months |
| ERS10-400 | Reset filter reminder | Manual action only while alarm 222 is the sole reported code in the two shared alarm registers |

Each setting is validated before writing and read back afterwards. If a command fails, check the controller before trying again.

**Filter reset requires special care.** The matrix provides only the general alarm reset H22. After servicing the filter, check the controller for other alarms before pressing the button. The integration checks I1975 and I1976 again before each part of the 0 → 1 pulse. Missing readings, an absent filter reminder or a competing code block the action. The slots can mask other alarms. Verify the result on the controller. It leaves the interval H119 unchanged. [NIBE register reference, p. 11](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=11) and [Home Assistant reset sequence](https://raw.githubusercontent.com/home-assistant/core/dev/homeassistant/components/nibe_heatpump/button.py)

**Optional disabled reset button.** When both alarm slots report zero, the integration keeps the button available with the outlined alarm-off icon. Pressing it does nothing. Missing alarm data still makes it unavailable. The [standard Home Assistant button row](https://github.com/home-assistant/frontend/blob/dev/src/panels/lovelace/entity-rows/hui-button-entity-row.ts) uses the unavailable state to disable the button. For a greyed-out dashboard button without an error indicator, copy [nibe-filter-reset.js](docs/nibe-filter-reset.js) to `/config/www/`, add `/local/nibe-filter-reset.js` as a JavaScript module under dashboard resources and add a manual card with your actual reset entity ID.

```yaml
type: custom:nibe-filter-reset
entity: button.nibe_ers10_400_alarm_filterwechsel_zurucksetzen
```

## Thermostat, water heater and ventilation

**Room thermostat.** Auto uses the weather curve without room influence (H202 = 0). Heat enables BT50 feedback (H202 = 1). Select Heat before adjusting the room target (H206). The thermostat shows the measured temperature from I26. The regular read-only H202 sensor shows `nein` (0) or `ja` (1). The room influence factor H210 is a configuration field. It shows the controller value and can be set independently of the mode. Editing it leaves H202 and the room target unchanged. The H206 number accepts new input only. It never displays a stored setpoint. Home Assistant can label it unknown while ready for input and unavailable when disabled. Enter a target in Heat mode with a valid BT50 reading. H202 is checked again immediately before writing. The integration reads H206 only to confirm a command. The thermostat can display the last target confirmed during this session. Changes made directly at the controller are not tracked. Check the effect at the controller on first use, especially if the factor is zero. [NIBE room sensor registers](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=42) and [Home Assistant climate modes](https://contributors.home-assistant.io/core/entities/climate/)

**Auto → Heat.** The thermostat reads BT50 again before enabling room influence. A valid temperature from 16 to 25 °C becomes the initial target in 0.1 °C steps. A missing or out-of-range reading stops the switch. If room influence is confirmed but the target write fails, check both settings at the controller. Selecting Heat again leaves the setpoint alone.

**Heat → Auto.** When switching through the HA thermostat, NIBE first sets the room target to 20 °C and confirms it, then disables room influence. An unconfirmed reset stops the switch. If the second step fails, the target may already be 20 °C. Check both settings on the controller. Starting Home Assistant or selecting Auto again does not trigger a reset.

**Optional blank dashboard field.** This card clears the box after submission and disables it in Auto. Copy [nibe-room-target.js](docs/nibe-room-target.js) to `/config/www/`, [register the JavaScript module](https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/) as `/local/nibe-room-target.js` and add a manual card. Substitute your actual H206 entity ID.

```yaml
type: custom:nibe-room-target
entity: number.nibe_vvm_s320_raumtemperatur_soll
```

**Off is deferred.** The integration leaves the plant operating mode, manual heating permission, cooling and auxiliary heat settings untouched. H181, H237 and H2743 are read-only thermostat attributes for observing the manual operating mode. [NIBE operating modes](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=12)

**Hot water tank.** A native [water heater entity](https://contributors.home-assistant.io/core/entities/water-heater/) displays the temperature at the top of the tank (BT7). Its four comfort profiles share H56 with the existing selector. The controller manages the actual water temperature. The tank has no separate power or setpoint command.

**Hot water thresholds.** Configuration reads the high, normal and low starts from H58–60 and stops from H62–64. Each start must be below its stop. Both sets increase from low to normal to high. Based on the reported limits, a low stop of 42.0 °C requires a normal stop of at least 44 °C with whole-degree input. With a high stop of 48 °C, the low stop is at most 47 °C and the normal setting can reduce that limit further. The operator verified all six controls. Existing fractional readings are preserved. New values must be whole degrees. The integration rereads both groups, changes just the selected setting and checks its readback. H61 is excluded.

**Ventilation.** The ERS10-400 module has reached release candidate status. The operator verified its readings, controls and configuration fields. It is now in regular use. The ERS appears as a climate entity in fan-only mode. Choose Normal or stage 1–4 using its fan mode control. These are supply and extract profiles sharing H104 with the existing selector. Normal is code 0 and keeps ventilation running. The displayed temperature is supply air after the heat exchanger (BT22). BT20 remains the extract air measurement for heat recovery. The export has fan percentages but no identified ERS electrical power register. The separate Zigbee meter measured about 37 W.

The design temperatures are installer settings for the heating distribution system. Compare them against menu 7.1.6.2 before making any change. [VVM S320 installer manual, p. 55](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=55)

## Heating curve on the dashboard

On the VVM device, set the curve and offset in the two number fields under **Configuration**. The image entity displays the outside temperature from BT1 and the live supply target from I1017. The yellow marker is the controller's actual target. The turquoise line includes the offset. When the offset is nonzero, the dashed line shows the reference without it. A +2 offset raises the reference by 5 °C before supply limits apply. [VVM S320 installer manual, pp. 32–33](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=32)

![Heating curve preview with simulated outdoor temperature, controller target and offset +2](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/docs/heating-curve.png)

*Example with simulated data. The live image is generated locally by the integration.*

Use a [Picture entity card](https://www.home-assistant.io/dashboards/picture-entity/) and choose the heating curve image from the VVM device. This example uses the default entity ID. Replace it with the ID shown in your installation if necessary.

```yaml
type: picture-entity
entity: image.nibe_vvm_s320_heizkurve_grafik
show_entity_picture: true
show_name: false
show_state: false
```

**Reading the chart.** The operator has checked the chart against the installation and found the values plausible. Factory curves 1–15 use a labelled linear approximation based on the manual's example for curve 9. The full factory tables are unavailable. Curve 0 interpolates the seven custom points from H39–45. Both views use the available supply limits H34 and H38. Room feedback, point adjustments and controller logic may change the live target. The preview has no control function and requires no third-party dashboard card.

## Correct compressor hours

1. Open **Settings → Devices & services → NIBE → Configure**. Choose **Compressor runtime correction** for total hours or **Compressor runtime correction for hot water** directly below it for hot water only. The previously saved correction appears above an empty field.
2. Enter the **total missing hours** as a whole number and select **OK**. Review the value in the confirmation dialog.
3. Choose **Yes** to replace the correction, or **Cancel** to discard it. The field is blank on the next entry either way. Enter and confirm zero to clear only the selected correction.

Home Assistant saves the two corrections independently. Neither changes the controller or past readings. Saving the same amount twice has the same effect as saving it once. Hot water hours are already part of total hours. Never add the two counters together.

| Corrected sensor | Calculation |
| --- | --- |
| Verdichter Laufzeit gesamt korrigiert | I1491 + total correction |
| Verdichter Laufzeit gesamt Brauchwasser korrigiert | I1493 + hot water correction |

If a counter is unavailable, its corrected sensor is unavailable too. The hot water correction has no effect on either average.

- **Ø Compressor runtime** divides corrected total hours by the total start count. Both averages show hours and minutes (`1h 15min`), rounded to the nearest minute. The `average_minutes` attribute provides a numeric value for automations.
- **Ø Compressor runtime today** divides the increase in measured hours by the increase in starts since the first valid reading of the local day. It covers heating and hot water together. It ignores manual corrections and survives restarts. A counter rollback or word order change starts a fresh interval. The `tracking_since` attribute shows its start.
- Averages are unavailable without a valid start count or with zero starts. The source counts whole hours. Early in the day the displayed average can remain `0h 00min` until the next hour increment.

For example, 1,000 recorded hours plus a 200-hour correction and 2,400 starts give `0h 30min` per start. Only correct persistent counter drops.

## Interpret the readings

- **Heating circuit** shows signed flow minus return temperature (BT2 − BT3) in °C. I1975 shows no alarm at 0, low pressure at 221 and the number for other codes. The [GP6 status input I2128](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=34) was unavailable on the tested unit and is no longer queried.
- **Outdoor unit** uses [EB101 type and compressor size I1452/I1453](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=24) for model information. The verified regular sensor for rated thermal capacity shows 6 kW or 10 kW according to the variant. Unknown codes leave the capacity unknown. Use I1806 for current thermal output. Size code 6 is confirmed. Code 10 is supported pending a field check.
- **Defrost** shows inactive (0), active (1) or passive (2) as a regular sensor. The operator verified all three states. Both active and passive defrost turn the binary sensor on. [NIBE register reference, p. 10](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=10)
- **Compressor runtime** uses I1491 for total hours and I1493 for the hot water subset. Each has a separate [local correction](#correct-compressor-hours).
- **VVM readings** round degree minutes to whole numbers, with exact halves rounded away from zero. The unrounded value is in `scaled_value`. The general alarm I1976 shows `nein` for zero and the code for other alarms.
- **Energy totals** on the F2050 show existing kWh readings from inputs 3821 (production) and 3823 (consumption). Separate thermal meters 1577 and 1575 cover heating and hot water. [NIBE S-series version history](https://www.nibe.eu/webdav/files/myuplink_changelog/nibe-n.pdf#page=12)
- **Current COP** divides thermal power (1806) by electrical input power (2305). The operator verified this calculation. The state class is `measurement`. A zero result or zero electrical input leaves the value unknown with `status_text` set to `inaktiv`. This excludes idle periods from the average. Missing readings remain unavailable. For automations, `cop_numeric` is null when idle. Hourly output (2283 and 2285) and consumption (2291 and 2293) can stay unchanged between energy log updates.
- **Long-term COP** now divides total production (3821) by total consumption (3823). The ratio uses the controller's full counter history and requires a common measurement period. Long-term COP requires valid counters and a positive denominator. The old since-setup meters and unavailable input 2166 are retired.
- **PV energy** (I2180) appears in the F2050 energy log. Based on historical data, the operator identifies this as a PV-related heat meter in kWh on this installation. It is excluded from both COP calculations. [NIBE Modbus reference, page 15](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=15)
- **Fan level** converts I1968 steps 0–10 to 0–100% on the tested unit. The displayed percentage represents a stage setting. **Compressor details** are a verified regular sensor showing standby (20), defrost (40) or heating (60). Unrecognized codes remain unknown.
- **Compressor status** retains the original input 141 conversion (raw ÷ 100). A result of 0 means off and 1 means on. Raw 1 remains supported. For other values or a failed read, the sensor uses actual compressor frequency (1803), with 0 Hz off and positive frequency on. The `status_register` attribute identifies the source. NIBE describes 141 as a heating frequency limit. The operator confirmed the status on the F2050-6. [NIBE register list](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=3)
- **Filter reminder** checks alarm numbers 1975 and 1976 for code 222. The custom `Wartung` attribute mirrors the filter alarm and is null for an indeterminate state. The operator has verified the existing ERS functions, including stage selection. Other alarms can mask the reminder. [NIBE alarm codes](https://www.nibe.eu/sv-se/support/larmkoder?sv.12.11473d79186620520971f59.route=%2Fall%2Fnoah&sv.target=12.11473d79186620520971f59)
- **Heat recovery** estimates 100 × (supply air − outdoor air) ÷ (extract air − outdoor air) when the denominator is positive. Bypass and post-heating can affect this value.

## Offline checks

In a Home Assistant development environment with the Modbus dependency installed, run `python -m unittest discover -s tests`. The tests use a simulated Modbus unit and require no connection to a heat pump. Run `node --test tests/nibe-icons.test.cjs` to check the dashboard color rules.

## Project references

The detailed project notes are in German. See the [change log](CHANGELOG.md), [field checks and known issues](KNOWN_ISSUES.md), [register inventory](registermatrix.csv), [register guide and sources](registeruebersicht.md) [implementation notes](architektur.md) and the [release checklist](docs/RELEASE.md).
