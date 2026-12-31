![NIBE](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/custom_components/nibe/brand/logo.png)

# NIBE for Home Assistant · v0.8.0

> **Early development. Installation is currently discouraged.** VVM S320 and ERS10-400 controls are enabled on installation and upgrade. Review existing automations before restarting. Check the readings on your controller before relying on them.

This custom integration connects Home Assistant to a NIBE controller over local Modbus TCP. One connection supplies three device pages. The project targets **Home Assistant Core 2026.12.4** and uses Home Assistant's shared Modbus integration.

| Equipment | What you can see |
| --- | --- |
| NIBE VVM S320 | Heating curve with outdoor temperature and supply target, frost protection, water temperatures including BT5, BF1 water flow, GP1 pump speed, degree minutes, auxiliary heating, diverter valve and indoor unit submeter |
| NIBE F2050, tested with the F2050-6 | Compressor operation, average runtime per start for today and overall, refrigerant readings, defrost, current and long-term COP, hourly and cumulative energy |
| NIBE ERS10-400 | Air temperatures, read-only bypass temperature, fan output, ventilation mode, estimated heat recovery and a filter reminder with a guarded reset button |

## Install or update

1. Enable Modbus TCP on the controller. Record its host, TCP port (usually 502) and unit ID (usually 1).
2. In the Home Assistant Marketplace or HACS, add [this repository](https://github.com/marcschmidt737-jpg/Nibe) as a custom **Integration** repository and download NIBE. For manual installation, copy the complete `custom_components/nibe` folder into your Home Assistant configuration directory under `custom_components/nibe`.
3. Restart Home Assistant. For a new installation, open **Settings → Devices & services → Add integration → NIBE** and enter the connection details.
4. After updating, keep the existing configuration entry. Verify the version on the NIBE page. The old VVM permission switch, the writable boost duration and four raw diagnostic sensors are removed. The heating curve and offset now use number entities. Review references to the old entities. Existing entity IDs and user-defined names can retain earlier wording. The PV meter moves to the F2050-6 with its original unique ID.

Setup reads input register 1. Normal polling runs every 30 seconds. A failed block leaves the other blocks available. The default 32-bit word order is **little** (low word first). Confirm this against the controller before changing it. The diagnostic option controls additional raw sensors. Register attributes include the address, original words, scaling and verification notes.

## Device controls

The supported controls are available even if an older installation had writes disabled. The diagnostics setting only affects additional read-only sensors. Setup, polling, changing options and restarting do not send commands to the equipment. The F2050-6 remains read-only. Thermostat control is deferred.

| Device | Control | Allowed values |
| --- | --- | --- |
| VVM S320 | Heating curve and offset | 0–15 and −10 to +10, in whole steps |
| VVM S320 | Hot water comfort | Low (0), medium (1), high (2), Smart Control (4) |
| VVM S320 | Extra hot water | One press sends 1 once. The controller handles expiry. Remaining minutes are read-only under diagnostics. Zero or an empty timer displays as inactive. |
| VVM S320 | PV influence on heating and domestic hot water | Two independent on/off switches |
| ERS10-400 | Ventilation stage | Normal or stage 1–4. The controller can return to normal on its own timer. |
| ERS10-400 | Supply and extract fan targets, filter reminder interval | Normal 1–100%, stages 1–4 0–100%, interval 1–24 months |
| ERS10-400 | Reset filter reminder | Manual action only while alarm 222 is the sole reported code in the two shared alarm registers |

Each setting is validated before writing and read back afterwards. If a command fails, check the controller before trying again.

**Filter reset requires special care.** The matrix provides only the general alarm reset H22. After servicing the filter, check the controller for other alarms before pressing the button. The integration checks I1975 and I1976 again before each part of the 0 → 1 pulse. Missing readings, an absent filter reminder or a competing code block the action. The slots can mask other alarms. Verify the result on the controller. This new button still needs a field test. It leaves the interval H119 unchanged. [NIBE register reference, p. 11](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=11) and [Home Assistant reset sequence](https://raw.githubusercontent.com/home-assistant/core/dev/homeassistant/components/nibe_heatpump/button.py)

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

**Reading the chart.** Factory curves 1–15 use a labelled linear approximation based on the manual's example for curve 9. The full factory tables are unavailable. Curve 0 interpolates the seven custom points from H39–45. Both views use the available supply limits H34 and H38. Room feedback, point adjustments and controller logic may change the live target. The preview has no control function and requires no third-party dashboard card.

## Correct compressor hours

1. Open **Settings → Devices & services → NIBE → Configure → Compressor runtime correction**. The previously saved correction appears above an empty field.
2. Enter the **total missing hours** as a whole number and select **OK**. Review the value in the confirmation dialog.
3. Choose **Yes** to replace the correction, or **Cancel** to discard it. The field is blank on the next entry either way. Enter and confirm zero to clear the saved correction.

The correction is stored locally in Home Assistant. The controller counter and its history stay unchanged. Upgrading retains the old correction. The previous direct number control is removed so every change goes through confirmation.

- **Corrected runtime** adds the saved correction to the original hours.
- **Ø Compressor runtime** divides corrected hours by the total start count. Both averages show hours and minutes (`1h 15min`), rounded to the nearest minute. The `average_minutes` attribute provides a numeric value for automations.
- **Ø Compressor runtime today** divides the increase in measured hours by the increase in starts since the first valid reading of the local day. It covers heating and hot water together. It ignores manual corrections and survives restarts. A counter rollback or word order change starts a fresh interval. The `tracking_since` attribute shows its start.
- Averages are unavailable without a valid start count or with zero starts. The source counts whole hours. Early in the day the displayed average can remain `0h 00min` until the next hour increment.

For example, 1,000 recorded hours plus a 200-hour correction and 2,400 starts give `0h 30min` per start. Only correct persistent counter drops.

## Interpret the readings

- **Energy totals** on the F2050-6 show existing kWh readings from inputs 3821 (production) and 3823 (consumption). Separate thermal meters 1577 and 1575 cover heating and hot water. [NIBE S-series version history](https://www.nibe.eu/webdav/files/myuplink_changelog/nibe-n.pdf#page=12)
- **Current COP** divides thermal power (1806) by electrical input power (2305). The operator verified this calculation. Hourly output (2283 and 2285) and consumption (2291 and 2293) can stay unchanged between energy log updates.
- **Long-term COP** now divides total production (3821) by total consumption (3823). The ratio uses the controller's full counter history and requires a common measurement period. Both COP sensors require valid readings and a positive denominator. The old since-setup meters and unavailable input 2166 are retired.
- **PV energy** (I2180) appears in the F2050-6 energy log. Based on historical data, the operator identifies this as a PV-related heat meter in kWh on this installation. It is excluded from both COP calculations. [NIBE Modbus reference, page 15](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=15)
- **Fan level** converts I1968 steps 0–10 to 0–100% using the operator's requested scale. The displayed percentage is an estimate. **Compressor details** under diagnostics show standby (20), defrost (40) or heating (60). Unrecognized codes remain unknown.
- **Compressor status** retains the original input 141 conversion (raw ÷ 100). A result of 0 means off and 1 means on. Raw 1 remains supported. For other values or a failed read, the sensor uses actual compressor frequency (1803), with 0 Hz off and positive frequency on. The `status_register` attribute identifies the source. NIBE describes 141 as a heating frequency limit. Verify operation on the controller. [NIBE register list](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=3)
- **Filter reminder** checks alarm numbers 1975 and 1976 for code 222. The operator has verified the existing ERS functions, including stage selection. Other alarms can mask the reminder. [NIBE alarm codes](https://www.nibe.eu/sv-se/support/larmkoder?sv.12.11473d79186620520971f59.route=%2Fall%2Fnoah&sv.target=12.11473d79186620520971f59)
- **Heat recovery** estimates 100 × (supply air − outdoor air) ÷ (extract air − outdoor air) when the denominator is positive. Bypass and post-heating can affect this value.

## Offline checks

In a Home Assistant development environment with the Modbus dependency installed, run `python -m unittest discover -s tests`. The tests use a simulated Modbus unit and require no connection to a heat pump.

## Project references

The detailed project notes are in German. See the [change log](CHANGELOG.md), [field checks and known issues](KNOWN_ISSUES.md), [register inventory](registermatrix.csv), [register guide and sources](registeruebersicht.md) and [implementation notes](architektur.md).
