"""Selected NIBE register definitions.

The full inventory and review evidence are kept in the repository-level
registermatrix.csv. Keys always include both register space and address.
"""

from __future__ import annotations

from dataclasses import dataclass

from .const import DeviceKey, RegisterType


@dataclass(frozen=True, slots=True)
class RegisterSpec:
    """One selected register from the reviewed CSV."""

    key: str
    address: int
    register_type: RegisterType
    title: str
    entity_name: str
    device: DeviceKey
    data_type: str
    divisor: int = 1
    unit: str | None = None
    device_class: str | None = None
    state_class: str | None = None
    diagnostic: bool = False
    verification: str = "unknown"
    verification_note: str = ""
    invalid_raw_values: tuple[int, ...] = ()

    @property
    def width(self) -> int:
        """Return the number of 16-bit Modbus words occupied by this value."""
        return 2 if self.data_type in {"u32", "s32"} else 1


def _input(
    key: str,
    address: int,
    title: str,
    entity_name: str,
    device: DeviceKey,
    data_type: str,
    divisor: int = 1,
    unit: str | None = None,
    device_class: str | None = None,
    state_class: str | None = "measurement",
    *,
    diagnostic: bool = False,
    verification: str = "unknown",
    note: str = "",
    invalid_raw_values: tuple[int, ...] = (),
) -> RegisterSpec:
    return RegisterSpec(
        key, address, RegisterType.INPUT, title, entity_name, device,
        data_type, divisor, unit, device_class, state_class,
        diagnostic, verification, note, invalid_raw_values,
    )


def _holding(
    key: str,
    address: int,
    title: str,
    entity_name: str,
    device: DeviceKey,
    data_type: str,
    divisor: int = 1,
    unit: str | None = None,
    device_class: str | None = None,
    state_class: str | None = "measurement",
    *,
    diagnostic: bool = False,
    verification: str = "unknown",
    note: str = "",
    invalid_raw_values: tuple[int, ...] = (),
) -> RegisterSpec:
    return RegisterSpec(
        key, address, RegisterType.HOLDING, title, entity_name, device,
        data_type, divisor, unit, device_class, state_class,
        diagnostic, verification, note, invalid_raw_values,
    )


# H61 belongs to a different function. Keep it outside both triples.
DHW_TEMPERATURES = tuple(
    _holding(
        f"dhw_{phase}_{level}", base + offset, f"{label} BW {title} Temperatur",
        f"BW {name} {label}", DeviceKey.VVM, "s16", 10, "°C", "temperature",
        verification="confirmed", invalid_raw_values=(-32768, 32767),
    )
    for phase, base, label in (("start", 58, "Starttemperatur"), ("stop", 62, "Stopptemperatur"))
    for offset, (level, name, title) in enumerate((
        ("high", "Hoch", "hohe"), ("normal", "Normal", "normale"), ("low", "Niedrig", "niedrige")
    ))
)

REGISTERS: tuple[RegisterSpec, ...] = (
    *DHW_TEMPERATURES,
    _input("eb101_type", 1452, "Wärmepumpentyp (EB101)", "Wärmepumpentyp (EB101) Rohwert",
           DeviceKey.F2050, "u8", state_class=None, verification="confirmed",
           note="Code 21 observed on the installed air-to-water unit. Device information only.",
           invalid_raw_values=(255,)),
    _input("eb101_size", 1453, "Verdichtergröße (EB101)", "Verdichterleistung Werksangabe",
           DeviceKey.F2050, "u8", unit="kW", device_class="power", state_class=None,
           verification="confirmed",
           note="Rated thermal capacity by variant. Code 6 confirmed, 10 awaiting field check.",
           invalid_raw_values=(255,)),
    # VVM S320 and shared controller values.
    _input("bt1_outdoor", 1, "Aktuelle Außenlufttemperatur (BT1)", "BT1 Außentemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature", invalid_raw_values=(-32768, 32767)),
    _input("bt2_supply", 5, "Vorlauf (BT2)", "BT2 Vorlauftemperatur Heizkreis", DeviceKey.VVM, "s16", 10, "°C", "temperature", invalid_raw_values=(-32768, 32767), verification="confirmed"),
    _input("bt3_return", 7, "Rücklauf (BT3)", "BT3 Rücklauftemperatur Heizkreis", DeviceKey.VVM, "s16", 10, "°C", "temperature", invalid_raw_values=(-32768, 32767), verification="confirmed"),
    _input("bt7_hot_water_top", 8, "Brauchwasser, oben (BT7)", "BT7 Brauchwasser Oben", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="confirmed", invalid_raw_values=(-32768, 32767)),
    _input("bt6_hot_water_charge", 9, "Brauchwasserbereitung (BT6)", "BT6 Brauchwasser Ladung", DeviceKey.VVM, "s16", 10, "°C", "temperature"),
    _input("bt5_hot_water_start", 2014, "Brauchwasser Start (BT5)", "BT5 Brauchwasser Start", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="confirmed", invalid_raw_values=(-32768, 32767)),
    _input("room_sensor_1_1", 26, "Roomsensor 1-1", "BT50 Raumtemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="confirmed", note="BT50 for climate system 1 verified on site.", invalid_raw_values=(-32768, 32767)),
    _input("damped_outdoor_temperature", 37, "Mittlere Temperatur (BT1)", "BT1 Außentemperatur gedämpft", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable", note="Matrix title is mean BT1 temperature; displayed as the damped outdoor temperature. Confirm against VVM S320 operating information."),
    _input("flow_bf1", 40, "Volumenstrommesser (BF1)", "BF1 Volumenstromsensor", DeviceKey.VVM, "s16", 10, "L/min", "volume_flow_rate", verification="confirmed", invalid_raw_values=(-32768,)),
    _input("supply_target", 1017, "Berechneter Vorlauf Klimatisierungssystem 1", "BT2 Vorlauftemperatur Heizkreis Soll", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="confirmed", invalid_raw_values=(-32768,)),
    _input("frost_protection", 1018, "Frostschutz Status", "Frostschutz Status", DeviceKey.VVM, "u16", device_class="enum", state_class=None, verification="confirmed", invalid_raw_values=(65535,)),
    _input("extra_dhw_active", 1078, "Mehr Brauchwasser Status", "Mehr Brauchwasser Status", DeviceKey.VVM, "u8", state_class=None, verification="confirmed", note="0=Aus, 1=Ein. Separate from the one-shot command on holding 697.", invalid_raw_values=(255,)),
    _input("pump_speed_gp1", 1102, "Drehzahl Heizungsumwälzpumpe (GP1)", "GP1 Umwälzpumpe Drehzahl", DeviceKey.VVM, "u8", 1, "%", verification="confirmed", note="Heating medium pump GP1 on the main controller.", invalid_raw_values=tuple(range(101, 256))),
    _input("max_compressor_frequency_heating", 141, "Max. Verdichterfrequenz, Erwärmung", "Verdichter Status", DeviceKey.F2050, "u16", 100, state_class=None, verification="confirmed", note="Heating frequency limit divided by 100. For ambiguous values use actual compressor frequency I1803.", invalid_raw_values=(65535,)),
    _holding("degree_minutes", 11, "Gradminuten", "Gradminuten", DeviceKey.VVM, "s32", 10, "GM", verification="confirmed", note="Live test with little word order: -105.2 GM."),
    _holding("heating_curve", 26, "Heizkurve Klimatisierungssystem 1", "Heizkurve", DeviceKey.VVM, "s8", verification="probable"),
    _holding("heating_curve_offset", 30, "Verschieb. Heizkurve Klimatisierungssystem 1", "Heizkurve Offset", DeviceKey.VVM, "s8", verification="probable"),
    _holding("hot_water_mode", 56, "Brauchwasserstellung", "Warmwasserkomfort", DeviceKey.VVM, "s8", device_class="enum", state_class=None, verification="confirmed", note="Codes observed on the VVM S320. 0=Niedrig, 1=Mittel, 2=Hoch, 4=Smart Control."),
    _holding("filter_change_interval", 119, "Zeit zwischen Filterwechsel", "Filterwechsel-Erinnerungsintervall (Monate)", DeviceKey.ERS, "u8", unit=None, state_class=None, verification="confirmed", note="ERS S10 manual confirms the setting is months between filter alarms, range 1–24, default 3. Writes are range-limited."),
    _holding("extra_dhw_minutes", 225, "Mehr Brauchwasser (Anzahl Minuten)", "Mehr Brauchwasser Restdauer", DeviceKey.VVM, "u16", state_class=None, verification="confirmed", note="Remaining minutes of the active boost. Read only."),
    _holding("extra_dhw_switch", 697, "Mehr Brauchwasser", "Mehr Brauchwasser", DeviceKey.VVM, "s8", state_class=None, verification="probable", note="Exposed as a one-shot button that writes 1 exactly once. No reset write is sent; the controller is expected to clear it when the timer expires."),
    _holding("pv_heating_influence", 1069, "PV-Modul beeinflusst Erwärmung (EME)", "PV für Heizung aktiv", DeviceKey.VVM, "u8", state_class=None, verification="confirmed", note="Field-tested 0=off / 1=on. Only values 0 and 1 are writable."),
    _holding("pv_dhw_influence", 1070, "PV-Modul beeinflusst Brauchwasser (EME)", "PV für Brauchwasser aktiv", DeviceKey.VVM, "u8", state_class=None, verification="confirmed", note="Field-tested 0=off / 1=on. Only values 0 and 1 are writable."),
    _holding("ventilation_mode", 104, "Ventilationsmodus", "Ventilationsmodus", DeviceKey.ERS, "u8", 1, None, "enum", None, verification="confirmed", note="Live-tested by the user: 0=Normal, 1=Stufe 1, 2=Stufe 2, 3=Stufe 3, 4=Stufe 4."),
    _holding("design_outdoor_temperature", 140, "Dimensionierte Außenlufttemperatur", "NAT / Norm Außentemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="confirmed", invalid_raw_values=(-32768, 32767)),
    _holding("delta_t_nat", 141, "Delta-T für NAT", "NAT / Delta T", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="confirmed", invalid_raw_values=(-32768, 32767)),
    # Room influence for climate system 1. Manual heating is observation only.
    _holding("room_influence", 202, "Raumfühler Klimatisierungssystem 1 verwenden", "Raumeinfluss aktiv", DeviceKey.VVM, "u8", device_class="enum", state_class=None, verification="confirmed", invalid_raw_values=(255,)),
    _holding("room_target", 206, "Raumfühler Sollwert Klimatisierungssystem 1", "Raumtemperatur Soll", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="confirmed", invalid_raw_values=(-32768, 32767)),
    _holding("room_factor", 210, "Raumfühler Faktor Klimatisierungssystem 1", "Raumeinfluss Faktor",
             DeviceKey.VVM, "u8", 10, state_class=None, verification="confirmed",
             note="Climate system 1, factor 0.0–6.0 in steps of 0.1.",
             invalid_raw_values=tuple(range(61, 256))),
    _holding("manual_heating_allowed", 181, "Heizung zulassen", "Heizfreigabe manuell", DeviceKey.VVM, "u8", state_class=None, invalid_raw_values=(255,), verification="confirmed"),
    _holding("operating_mode_external", 237, "Betriebsmodus", "Betriebsmodus extern", DeviceKey.VVM, "u8", state_class=None, invalid_raw_values=(255,), verification="confirmed"),
    _holding("operating_mode", 2743, "Betriebsmodus", "Betriebsmodus", DeviceKey.VVM, "u8", state_class=None, invalid_raw_values=(255,), verification="confirmed"),

    # System alarm numbers are shared. Code 222 indicates the filter reminder on this installation.
    _input("alarm_number", 1975, "Alarmnummer", "Alarm", DeviceKey.VVM, "s16", state_class=None, verification="confirmed", invalid_raw_values=(-32768, -1)),
    _input("alarm_number_general", 1976, "Nicht modulspezifische Alarmnummern", "Alarm ohne Modulbezug", DeviceKey.VVM, "s16", state_class=None, verification="confirmed", invalid_raw_values=(-32768, -1)),

    # ERS1/AZ30, confirmed by the operator to be the ERS10-400.
    _input("ers_exhaust_air", 19, "Abluft (AZ30-BT20)", "BT20 Ablufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="confirmed", invalid_raw_values=(-32768, 32767)),
    _input("ers_exhaust_air_out", 20, "Fortluft (AZ30-BT21)", "BT21 Fortlufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="confirmed"),
    _input("ers_supply_air", 42, "Zuluft (AZ30-BT22)", "BT22 Zulufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="confirmed", invalid_raw_values=(-32768, 32767)),
    _input("ers_outdoor_air", 107, "Außenlufttemperatur (AZ30-BT23)", "BT23 Außenlufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="confirmed"),
    _input("ers_exhaust_fan_speed", 2251, "ERS 1, Abluftventilatordrehzahl (GQ2)", "Leistung Abluftventilator", DeviceKey.ERS, "u8", 1, "%", "speed", verification="confirmed"),
    _input("ers_supply_fan_speed", 2252, "Fan speed ERS1 (GQ3)", "Leistung Zuluftventilator", DeviceKey.ERS, "u8", 1, "%", "speed", verification="confirmed"),
    _input("additional_heat_runtime", 1025, "Gesamtbetriebszeit Zusatzheizung", "Zusatzheizung Gesamtbetriebszeit", DeviceKey.VVM, "s32", 10, "h", "duration", "total_increasing", verification="confirmed", note="Official NIBE Modbus S-Series table: total run time additional heat, factor 10 hours. Read-only."),
    _input("additional_heat_steps", 1029, "Betriebsmodus interne Zusatzheizung", "Zusatzheizung aktiv", DeviceKey.VVM, "u8", state_class=None, verification="confirmed", note="0=nein, 1 or 2=ja. The second stage is also active.", invalid_raw_values=(255,)),
    _input("total_thermal_dhw", 1575, "Brauchwasser, einschl. interner ZH", "Energy log - Produktion Brauchwasser gesamt", DeviceKey.F2050, "u32", 10, "kWh", "energy", "total_increasing", verification="confirmed", note="NIBE Modbus S-Series identifies cumulative flow measurement for hot water including additional heat. Verify the counter against the VVM display.", invalid_raw_values=(0xFFFFFFFF,)),
    _input("total_thermal_heating", 1577, "Heizung, einschl. interner ZH", "Energy log - Produktion Heizung gesamt", DeviceKey.F2050, "u32", 10, "kWh", "energy", "total_increasing", verification="confirmed", note="NIBE Modbus S-Series identifies cumulative flow measurement including additional heat. Verify the exact heating scope against the VVM display.", invalid_raw_values=(0xFFFFFFFF,)),
    _input("total_energy_eme20", 2180, "Gesamtenergie", "Energy log - Produktion durch PV erzeugt", DeviceKey.F2050, "s32", 10, "kWh", "energy", "total_increasing", verification="confirmed", note="PV-related heat meter according to operator history on this installation. Excluded from COP calculations.", invalid_raw_values=(-2147483648,)),
    # ERS settings have a single editable entity each.
    *tuple(
        _holding(f"ers_exhaust_stage_{stage}", address, f"Abluftventilator Drehzahl {stage} (ERS 1)", f"Abluft Stufe {stage} Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", verification="confirmed", note="Read and write tested on the installed ERS.")
        for stage, address in ((4, 1021), (3, 1022), (2, 1023), (1, 1024))
    ),
    _holding("ers_exhaust_stage_normal", 1025, "Abluftventilator Drehzahl normal (ERS 1)", "Abluft Normal Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", verification="confirmed", note="Read and write tested on the installed ERS."),
    *tuple(
        _holding(f"ers_supply_stage_{stage}", address, f"Zuluftventilator Drehzahl {stage} (ERS 1)", f"Zuluft Stufe {stage} Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", verification="confirmed", note="Read and write tested on the installed ERS.")
        for stage, address in ((4, 1038), (3, 1039), (2, 1040), (1, 1041))
    ),
    _holding("ers_supply_stage_normal", 1042, "Zuluftventilator Drehzahl normal (ERS 1)", "Zuluft Normal Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", verification="confirmed", note="Read and write tested on the installed ERS."),
    _holding("ers_bypass_temperature", 1044, "Bypasstemp. (ERS 1)", "Bypasstemperatur", DeviceKey.ERS, "u8", 1, "°C", "temperature", verification="confirmed", note="ERS S10 manual documents this as a bypass-at-excess-temperature setting (2–10 °C, default 4). Setting confirmed on site."),

    # NIBE controller totals displayed on the F2050 card.
    _input("total_production", 3821, "Gesamtproduktion", "Energy log - Gesamtproduktion",
           DeviceKey.F2050, "u32", 10,
           unit="kWh", device_class="energy", state_class="total_increasing",
           verification="confirmed", note="Existing controller counter. Verified against the NIBE energy log on the tested unit.",
           invalid_raw_values=(0xFFFFFFFF,)),
    _input("total_consumption", 3823, "Gesamtverbrauch", "Energy log - Gesamtverbrauch",
           DeviceKey.F2050, "u32", 10,
           unit="kWh", device_class="energy", state_class="total_increasing",
           verification="confirmed", note="Existing controller counter. Verified against the NIBE energy log on the tested unit.",
           invalid_raw_values=(0xFFFFFFFF,)),

    # F2050 compressor and refrigerant circuit (EB101/EP14).
    _input("bp8_dew_temperature", 550, "Niederdruck (EB101 BP8 dew)", "BP8 Taupunkttemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="confirmed"),
    _input("f2050_fan_speed_candidate_1968", 1968, "Ventilatordrehzahl (EB101-EP14)", "Ventilatorstufe", DeviceKey.F2050, "u8", unit="%", verification="confirmed", note="Field-verified scaling: 10 percent per step. Only steps 0 through 10 are displayed.", invalid_raw_values=tuple(range(11, 256))),
    _input("compressor_status_raw", 1484, "Verdichterstatus (EB101)", "Verdichter Status Detail", DeviceKey.F2050, "u8", device_class="enum", state_class=None, verification="confirmed", note="Codes observed on the installed F2050.", invalid_raw_values=(255,)),
    _input("compressor_starts", 1489, "Verdichter, Anzahl Starts (EB101-EP14)", "Verdichter Starts", DeviceKey.F2050, "u32", state_class="total_increasing", verification="confirmed", invalid_raw_values=(0xFFFFFFFF,)),
    _input("compressor_runtime", 1491, "Verdichter, Gesamtbetriebszeit (EB101-EP14)", "Verdichter Laufzeit gesamt", DeviceKey.F2050, "u32", 1, "h", "duration", state_class="total_increasing", verification="confirmed", note="Hours confirmed on this system. Firmware changes may reset this device counter.", invalid_raw_values=(0xFFFFFFFF,)),
    _input("compressor_runtime_dhw", 1493, "Verdichter, Betriebszeit Brauchwasser (EB101-EP14)",
           "Verdichter Laufzeit gesamt Brauchwasser", DeviceKey.F2050, "u32", 1, "h",
           "duration", state_class="total_increasing", verification="confirmed",
           note="DHW subset of I1491. Independent local adjustment on the corrected sensor only.",
           invalid_raw_values=(0xFFFFFFFF,)),
    _input("condenser_supply_temperature", 1478, "Kondensatorfühler, Vorlauf (EB101-BT12)", "BT12 Kondensator Vorlauf", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("discharge_temperature", 1479, "Heißgas (EB101-BT14)", "BT14 Heißgastemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("liquid_line_temperature", 1480, "Flüssigkeitsleitung (EB101-BT15)", "BT15 Flüssigkeitsleitung", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="unknown"),
    _input("evaporator_temperature", 1622, "Verdampfer (EB101-BT16)", "BT16 Verdampfertemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("condenser_pressure", 1801, "Druckgeber, Kondensator (EB101-BP4)", "BP4 Kondensatordruck", DeviceKey.F2050, "s16", 10, "bar", "pressure", verification="confirmed"),
    _input("compressor_frequency", 1803, "Aktuelle Verdichterfrequenz (EB101)", "Verdichter Frequenz aktuell", DeviceKey.F2050, "s16", 10, "Hz", "frequency", verification="probable", invalid_raw_values=(-32768, 32767)),
    _input("compressor_frequency_requested", 1854, "Angeforderte Verdichterfrequenz (EB101)", "Verdichter Frequenz angefordert", DeviceKey.F2050, "u8", 1, "Hz", "frequency", verification="confirmed"),
    _input("defrost_raw", 1805, "Enteisung (EB101)", "Abtauung Detail", DeviceKey.F2050, "u8", device_class="enum", state_class=None, verification="confirmed", note="0=off, 1=active, 2=passive per NIBE. Detailed modes verified on site."),
    _input("compressor_power_eb101", 1806, "Leistung (EB101-EP14)", "Aktuelle thermische Leistung",
           DeviceKey.F2050, "u8", 1,
           unit="kW", device_class="power", state_class="measurement",
           verification="confirmed", note="Current COP verified on this installation.",
           invalid_raw_values=(255,)),
    _input("dhw_diverter_qn10", 2196, "Umschaltventil Brauchwasser (QN10)", "Umschaltventil", DeviceKey.VVM, "u8", device_class="enum", state_class=None, verification="confirmed", note="QN10 verified on site. 0=heating, 1=domestic hot water.", invalid_raw_values=(255,)),

    # Energy-log values remain separate from the current-power COP.
    _input("energy_heat_produced_last_hour", 2283, "Energieprotokoll – Erzeugte Energie für Heizung in der letzten Stunde", "Energy log - Produktion Heizung letzte Stunde", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="probable", note="NIBE describes this as last/current-hour energy; the register can legitimately remain unchanged between log updates."),
    _input("energy_dhw_produced_last_hour", 2285, "Energieprotokoll – Erzeugte Energie für Brauchwasser in der letzten Stunde", "Energy log - Produktion Brauchwasser letzte Stunde", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="probable", note="NIBE describes this as last/current-hour energy; the register can legitimately remain unchanged between log updates."),
    _input("energy_heat_consumed_last_hour", 2291, "Energieprotokoll – Energieverbrauch für Heizung in der letzten Stunde", "Energy log - Verbrauch Heizung letzte Stunde", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="probable", invalid_raw_values=(0xFFFFFFFF,)),
    _input("energy_dhw_consumed_last_hour", 2293, "Energieprotokoll – Energieverbrauch für Brauchwasser in der letzten Stunde", "Energy log - Verbrauch Warmwasser letzte Stunde", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="probable", invalid_raw_values=(0xFFFFFFFF,)),
    _input("energy_power_total_now", 2305, "Energieprotokoll – Tatsächlicher Energieverbrauch", "Aktuelle elektrische Leistung",
           DeviceKey.F2050, "u32", 100,
           unit="kW", device_class="power", state_class="measurement",
           verification="confirmed", note="Current COP verified on this installation.",
           invalid_raw_values=(0xFFFFFFFF,)),
    _input("energy_power_components_now", 2408, "Energieprotokoll – Tatsächlicher Energieverbrauch, Komponenten", "Aktuelle elektrische Leistung Inneneinheit",
           DeviceKey.VVM, "u32", 100,
           unit="kW", device_class="power", state_class="measurement",
           verification="confirmed", note="Live test confirmed this as the components sub-counter. It is not added to register 2305."),
)

# Read-only chart inputs. Keep the optional custom points in a separate
# block so a missing point cannot hide the controller's supply limits.
CURVE_LIMITS = (
    _holding("curve_min", 34, "Niedrigster Vorlauf Klimatisierungssystem 1", "Vorlauf Minimum", DeviceKey.VVM, "s16", 10, "°C"),
    _holding("curve_max", 38, "Höchster Vorlauf Klimatisierungssystem 1", "Vorlauf Maximum", DeviceKey.VVM, "s16", 10, "°C"),
)
CURVE_POINTS = tuple(
    _holding(f"curve_p{point}", 46 - point, f"Eigene Kurve, Heizung P{point}", f"P{point}", DeviceKey.VVM, "s8", 1, "°C")
    for point in range(7, 0, -1)
)
REGISTERS_BY_KEY = {spec.key: spec for spec in REGISTERS}

NUMBER_KEYS = (
    *(spec.key for spec in DHW_TEMPERATURES),
    "room_target",
    "room_factor",
    "ers_bypass_temperature",
    "filter_change_interval",
    "heating_curve",
    "heating_curve_offset",
    "design_outdoor_temperature",
    "delta_t_nat",
    *(f"ers_{side}_stage_{stage}" for side in ("exhaust", "supply")
      for stage in (4, 3, 2, 1, "normal")),
)

# Keep these readings in the coordinator for their own controls, without
# creating parallel sensor entities for the same values.
DEVICE_INFO_ONLY_KEYS = frozenset({"eb101_type"})
CONTROL_ONLY_KEYS = frozenset({
    "extra_dhw_switch", "pv_heating_influence", "pv_dhw_influence",
    "manual_heating_allowed", "operating_mode_external", "operating_mode",
})
