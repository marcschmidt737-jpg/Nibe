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


REGISTERS: tuple[RegisterSpec, ...] = (
    # VVM S320 and shared controller values.
    _input("bt1_outdoor", 1, "Aktuelle Außenlufttemperatur (BT1)", "Außenlufttemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature"),
    _input("bt2_supply", 5, "Vorlauf (BT2)", "Vorlauftemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature"),
    _input("bt3_return", 7, "Rücklauf (BT3)", "Rücklauftemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature"),
    _input("bt7_hot_water_top", 8, "Brauchwasser, oben (BT7)", "Warmwasser oben", DeviceKey.VVM, "s16", 10, "°C", "temperature"),
    _input("bt6_hot_water_charge", 9, "Brauchwasserbereitung (BT6)", "Warmwasser Ladung", DeviceKey.VVM, "s16", 10, "°C", "temperature"),
    _input("room_sensor_1_1", 26, "Roomsensor 1-1", "Raumtemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable", note="CSV identifies room sensor 1-1; confirm that a room sensor is configured and connected."),
    _input("damped_outdoor_temperature", 37, "Mittlere Temperatur (BT1)", "Gedämpfte Außentemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable", note="Matrix title is mean BT1 temperature; displayed as the damped outdoor temperature. Confirm against VVM S320 operating information."),
    _input("flow_bf1", 40, "Volumenstrommesser (BF1)", "Volumenstrom BF1", DeviceKey.VVM, "s16", 10, "L/min", "volume_flow_rate", verification="probable", invalid_raw_values=(-32768,)),
    _input("supply_target", 1017, "Berechneter Vorlauf Klimatisierungssystem 1", "Vorlauftemperatur Soll", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable", invalid_raw_values=(-32768,)),
    _input("extra_dhw_active", 1078, "Mehr Brauchwasser Status", "Mehr Brauchwasser Status", DeviceKey.VVM, "u8", state_class=None, verification="confirmed", note="0=Aus, 1=Ein. Separate from the one-shot command on holding 697.", invalid_raw_values=(255,)),
    _input("pump_speed_gp1", 1102, "Drehzahl Heizungsumwälzpumpe (GP1)", "Drehzahl GP1", DeviceKey.VVM, "u8", 1, "%", verification="probable", note="Heating medium pump GP1 on the main controller.", invalid_raw_values=tuple(range(101, 256))),
    _input("additional_heat_temperature_bt63", 72, "Zusatzheizung (BT63)", "Zusatzheizung Temperatur (BT63)", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="confirmed", note="The matrix row is a temperature sensor (BT63), not a 0/1 on/off status."),
    _input("max_compressor_frequency_heating", 141, "Max. Verdichterfrequenz, Erwärmung", "Verdichterstatus", DeviceKey.F2050, "u16", 100, state_class=None, verification="probable", note="Restored divisor 100. Observed display codes 0/1 correspond to raw 0/100. Also accept raw 1. NIBE specifies a frequency limit, so compare with actual compressor operation.", invalid_raw_values=(65535,)),
    _holding("degree_minutes", 11, "Gradminuten", "Gradminuten", DeviceKey.VVM, "s32", 10, "GM", verification="confirmed", note="Live test with little word order: -105.2 GM."),
    _holding("heating_curve", 26, "Heizkurve Klimatisierungssystem 1", "Heizkurve", DeviceKey.VVM, "s8", verification="probable"),
    _holding("heating_curve_offset", 30, "Verschieb. Heizkurve Klimatisierungssystem 1", "Parallelverschiebung", DeviceKey.VVM, "s8", verification="probable"),
    _holding("hot_water_mode", 56, "Brauchwasserstellung", "Warmwasserkomfort Rohwert", DeviceKey.VVM, "s8", verification="confirmed", note="NIBE documents R/W codes 0=small, 1=medium, 2=large. Other CSV values are not exposed for writing."),
    _holding("filter_change_interval", 119, "Zeit zwischen Filterwechsel", "Filterwechsel-Erinnerungsintervall (Monate)", DeviceKey.ERS, "u8", unit=None, state_class=None, diagnostic=True, verification="confirmed", note="ERS S10 manual confirms the setting is months between filter alarms, range 1–24, default 3. Write is opt-in and range-limited."),
    _holding("extra_dhw_minutes", 225, "Mehr Brauchwasser (Anzahl Minuten)", "Mehr Brauchwasser Dauer", DeviceKey.VVM, "u16", 1, "min", state_class=None, diagnostic=True, verification="unknown", note="User requested writable minutes 30–120; CSV contains no limits or official scale confirmation. Writes are opt-in and constrained to the requested range."),
    _holding("extra_dhw_switch", 697, "Mehr Brauchwasser", "Mehr Brauchwasser", DeviceKey.VVM, "s8", state_class=None, diagnostic=True, verification="probable", note="Exposed as a one-shot button that writes 1 exactly once. No reset write is sent; the controller is expected to clear it after its configured duration. Verify live."),
    _holding("heating_pump_mode", 783, "Betriebsmodus Umwälzpumpe Heizung Wärmepumpe 1", "Betriebsmodus UWP Heizung (Rohwert)", DeviceKey.VVM, "u8", state_class=None, diagnostic=True, verification="probable", note="Holding-register setting exposed read-only as a raw sensor. NIBE documents ID 783 as 0=auto / 1=manual for SMO S40; VVM S320 mapping remains unconfirmed."),
    _holding("dhw_pump_mode", 799, "Betriebsmodus Umwälzpumpe Brauchwasser Wärmepumpe 1", "Betriebsmodus UWP Brauchwasser (Rohwert)", DeviceKey.VVM, "u8", state_class=None, diagnostic=True, verification="unknown", note="Holding-register setting exposed read-only as a raw sensor; enum and VVM S320 meaning are not documented in the checked NIBE source."),
    _holding("pv_heating_influence", 1069, "PV-Modul beeinflusst Erwärmung (EME)", "PV für Heizung aktiv", DeviceKey.VVM, "u8", state_class=None, diagnostic=True, verification="probable", note="CSV range 0–1 and user requested 0=off / 1=on. Holding-register writes are opt-in."),
    _holding("pv_dhw_influence", 1070, "PV-Modul beeinflusst Brauchwasser (EME)", "PV für Brauchwasser aktiv", DeviceKey.VVM, "u8", state_class=None, diagnostic=True, verification="probable", note="CSV range 0–1 and user requested 0=off / 1=on. Holding-register writes are opt-in."),
    _holding("ventilation_mode", 104, "Ventilationsmodus", "Ventilationsmodus", DeviceKey.ERS, "u8", 1, None, "enum", None, verification="confirmed", note="Live-tested by the user: 0=Normal, 1=Stufe 1, 2=Stufe 2, 3=Stufe 3, 4=Stufe 4."),
    _holding("design_outdoor_temperature", 140, "Dimensionierte Außenlufttemperatur", "NAT / dimensionierte Außenlufttemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable"),
    _holding("delta_t_nat", 141, "Delta-T für NAT", "Delta T NAT", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable"),
    _holding("hot_water_comfort_raw", 694, "Brauchwasserkomfort", "Brauchwasserkomfort Rohwert", DeviceKey.VVM, "u8", diagnostic=True, verification="unknown", note="CSV gives 0/1; meaning not verified."),

    # System alarm numbers are shared. Code 222 is a candidate for ERS 1.
    _input("alarm_number", 1975, "Alarmnummer", "Alarmnummer", DeviceKey.VVM, "s16", state_class=None, diagnostic=True, verification="probable", invalid_raw_values=(-32768, -1)),
    _input("alarm_number_general", 1976, "Nicht modulspezifische Alarmnummern", "Alarmnummer ohne Modulbezug", DeviceKey.VVM, "s16", state_class=None, diagnostic=True, verification="probable", invalid_raw_values=(-32768, -1)),

    # ERS1/AZ30, confirmed by the operator to be the ERS10-400.
    _input("ers_exhaust_air", 19, "Abluft (AZ30-BT20)", "Ablufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="confirmed"),
    _input("ers_exhaust_air_out", 20, "Fortluft (AZ30-BT21)", "Fortlufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="confirmed"),
    _input("ers_supply_air", 42, "Zuluft (AZ30-BT22)", "Zulufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="confirmed"),
    _input("ers_outdoor_air", 107, "Außenlufttemperatur (AZ30-BT23)", "Außenlufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="confirmed"),
    _input("ers_exhaust_fan_speed", 2251, "ERS 1, Abluftventilatordrehzahl (GQ2)", "Leistung Abluftventilator", DeviceKey.ERS, "u8", 1, "%", "speed", verification="confirmed"),
    _input("ers_supply_fan_speed", 2252, "Fan speed ERS1 (GQ3)", "Leistung Zuluftventilator", DeviceKey.ERS, "u8", 1, "%", "speed", verification="confirmed"),
    _input("additional_heat_runtime", 1025, "Gesamtbetriebszeit Zusatzheizung", "Zusatzheizung Gesamtbetriebszeit", DeviceKey.VVM, "s32", 10, "h", "duration", "total_increasing", verification="confirmed", note="Official NIBE Modbus S-Series table: total run time additional heat, factor 10 hours. Read-only."),
    _input("additional_heat_steps", 1029, "Betriebsmodus interne Zusatzheizung", "Zusatzheizung Status", DeviceKey.VVM, "u8", device_class="enum", state_class=None, verification="probable", note="0=Aus, 1=Stufe 1, 2=Stufe 2. Compare with the VVM display.", invalid_raw_values=(255,)),
    _input("total_thermal_dhw", 1575, "Brauchwasser, einschl. interner ZH", "Erzeugte thermische Energie Warmwasser gesamt", DeviceKey.VVM, "u32", 10, "kWh", "energy", "total_increasing", verification="confirmed", note="NIBE Modbus S-Series identifies cumulative flow measurement for hot water including additional heat. Verify the counter against the VVM display."),
    _input("total_thermal_heating", 1577, "Heizung, einschl. interner ZH", "Erzeugte thermische Energie Heizung gesamt", DeviceKey.VVM, "u32", 10, "kWh", "energy", "total_increasing", verification="confirmed", note="NIBE Modbus S-Series identifies cumulative flow measurement including additional heat. Verify the exact heating scope against the VVM display."),
    _input("electrical_power_official", 2166, "Instantaneous used power (compressor and additional heat)", "Elektrische Leistungsaufnahme NIBE", DeviceKey.VVM, "u32", 10, "W", "power", verification="confirmed", note="Official NIBE S-Series Modbus register: instantaneous used power with compressor and additional heat. Used to integrate electrical energy since the first valid HA sample."),
    _input("total_energy_eme20", 2180, "Gesamtenergie", "Gesamtenergie EME20", DeviceKey.VVM, "s32", 10, "kWh", "energy", "total_increasing", verification="confirmed", note="NIBE Modbus S-Series places 2180 under EME20/Solar PV energy. This is not established as whole-system electrical consumption or produced thermal energy."),
    # ERS1/AZ30 setpoints: writable number entities are opt-in; sensors remain read-only by default.
    *tuple(
        _holding(f"ers_exhaust_stage_{stage}", address, f"Abluftventilator Drehzahl {stage} (ERS 1)", f"Abluft Stufe {stage} Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", diagnostic=True, verification="confirmed", note="Readings verified on the installed ERS. Check the effect of changes on the controller.")
        for stage, address in ((4, 1021), (3, 1022), (2, 1023), (1, 1024))
    ),
    _holding("ers_exhaust_stage_normal", 1025, "Abluftventilator Drehzahl normal (ERS 1)", "Abluft Normal Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", diagnostic=True, verification="confirmed", note="Readings verified on the installed ERS. Check the effect of changes on the controller."),
    *tuple(
        _holding(f"ers_supply_stage_{stage}", address, f"Zuluftventilator Drehzahl {stage} (ERS 1)", f"Zuluft Stufe {stage} Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", diagnostic=True, verification="confirmed", note="Readings verified on the installed ERS. Check the effect of changes on the controller.")
        for stage, address in ((4, 1038), (3, 1039), (2, 1040), (1, 1041))
    ),
    _holding("ers_supply_stage_normal", 1042, "Zuluftventilator Drehzahl normal (ERS 1)", "Zuluft Normal Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", diagnostic=True, verification="confirmed", note="Readings verified on the installed ERS. Check the effect of changes on the controller."),
    _holding("ers_min_exhaust_temperature", 1043, "Min. Fortlufttemp. (ERS 1)", "Minimale Fortlufttemperatur", DeviceKey.ERS, "u8", 1, "°C", "temperature", diagnostic=True, verification="confirmed", note="Readings verified on the installed ERS. Check the effect of changes on the controller."),
    _holding("ers_bypass_temperature", 1044, "Bypasstemp. (ERS 1)", "Bypasstemperatur", DeviceKey.ERS, "u8", 1, "°C", "temperature", diagnostic=True, verification="confirmed", note="ERS S10 manual documents this as a bypass-at-excess-temperature setting (2–10 °C, default 4). Kept read-only by request."),

    # NIBE controller totals displayed on the F2050-6 card.
    _input("total_production", 3821, "Gesamtproduktion", "Gesamtproduktion", DeviceKey.F2050, "u32", 10, "kWh", "energy", "total_increasing", verification="probable", note="Existing controller counter. Check the system boundary against the NIBE energy log.", invalid_raw_values=(0xFFFFFFFF,)),
    _input("total_consumption", 3823, "Gesamtverbrauch", "Gesamtverbrauch", DeviceKey.F2050, "u32", 10, "kWh", "energy", "total_increasing", verification="probable", note="Existing controller counter. Check the system boundary against the NIBE energy log.", invalid_raw_values=(0xFFFFFFFF,)),

    # F2050-6 compressor and refrigerant circuit (EB101/EP14).
    _input("bp8_dew_temperature", 550, "Niederdruck (EB101 BP8 dew)", "BP8 Taupunkttemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="confirmed"),
    _input("f2050_fan_speed_candidate_1968", 1968, "Ventilatordrehzahl (EB101-EP14)", "Ventilatorstufe (Rohwert)", DeviceKey.F2050, "u8", state_class=None, diagnostic=True, verification="probable", note="NIBE identifies a fan speed code. Observed values up to 7 suggest steps. The range and conversion to rpm or percent are unknown.", invalid_raw_values=(255,)),
    _input("dhw_comfort_mode_raw", 1129, "Betriebsmodus Brauchwasserkomfort", "Brauchwasserkomfort Betriebsmodus Rohwert", DeviceKey.VVM, "u8", diagnostic=True, verification="unknown", note="Enum encoding not verified; raw numeric value only."),
    _input("compressor_status_raw", 1484, "Verdichterstatus (EB101)", "Verdichterstatus Rohwert", DeviceKey.F2050, "u8", diagnostic=True, verification="unknown", note="Value encoding not verified."),
    _input("compressor_starts", 1489, "Verdichter, Anzahl Starts (EB101-EP14)", "Verdichterstarts", DeviceKey.F2050, "u32", state_class="total_increasing", verification="confirmed", invalid_raw_values=(0xFFFFFFFF,)),
    _input("compressor_runtime", 1491, "Verdichter, Gesamtbetriebszeit (EB101-EP14)", "Verdichterbetriebszeit", DeviceKey.F2050, "u32", 1, "h", "duration", state_class=None, verification="confirmed", note="Hours confirmed on this system. Firmware changes may reset this device counter.", invalid_raw_values=(0xFFFFFFFF,)),
    _input("condenser_supply_temperature", 1478, "Kondensatorfühler, Vorlauf (EB101-BT12)", "Kondensator Vorlauf", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("discharge_temperature", 1479, "Heißgas (EB101-BT14)", "Heißgastemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("liquid_line_temperature", 1480, "Flüssigkeitsleitung (EB101-BT15)", "Flüssigkeitsleitung", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="unknown"),
    _input("evaporator_temperature", 1622, "Verdampfer (EB101-BT16)", "Verdampfertemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("condenser_pressure", 1801, "Druckgeber, Kondensator (EB101-BP4)", "Kondensatordruck BP4", DeviceKey.F2050, "s16", 10, "bar", "pressure", verification="confirmed"),
    _input("compressor_frequency", 1803, "Aktuelle Verdichterfrequenz (EB101)", "Aktuelle Frequenz Verdichter", DeviceKey.F2050, "s16", 10, "Hz", "frequency", verification="probable"),
    _input("compressor_frequency_requested", 1854, "Angeforderte Verdichterfrequenz (EB101)", "Angeforderte Frequenz Verdichter", DeviceKey.F2050, "u8", 1, "Hz", "frequency", verification="confirmed"),
    _input("defrost_raw", 1805, "Enteisung (EB101)", "Abtauung Rohzustand", DeviceKey.F2050, "u8", diagnostic=True, verification="confirmed", note="0=off, 1=active, 2=passive."),
    _input("compressor_power_eb101", 1806, "Leistung (EB101-EP14)", "Thermische Leistung aktuell", DeviceKey.F2050, "u8", 1, "kW", "power", verification="confirmed", note="Current COP verified on this installation.", invalid_raw_values=(255,)),
    _input("dhw_diverter_qn10", 2196, "Umschaltventil Brauchwasser (QN10)", "Brauchwasserumschaltventil Rohwert", DeviceKey.VVM, "u8", diagnostic=True, verification="confirmed", note="NIBE documents 0=heating, 1=domestic hot water; this alone is not the complete system mode."),

    # Energy-log values remain separate from the current-power COP.
    _input("energy_heat_produced_last_hour", 2283, "Energieprotokoll – Erzeugte Energie für Heizung in der letzten Stunde", "Erzeugte Energie Heizung letzte Stunde", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="probable", note="NIBE describes this as last/current-hour energy; the register can legitimately remain unchanged between log updates."),
    _input("energy_dhw_produced_last_hour", 2285, "Energieprotokoll – Erzeugte Energie für Brauchwasser in der letzten Stunde", "Erzeugte Energie Warmwasser letzte Stunde", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="probable", note="NIBE describes this as last/current-hour energy; the register can legitimately remain unchanged between log updates."),
    _input("energy_heat_consumed_last_hour", 2291, "Energieprotokoll – Energieverbrauch für Heizung in der letzten Stunde", "Verbrauch Heizung letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_dhw_consumed_last_hour", 2293, "Energieprotokoll – Energieverbrauch für Brauchwasser in der letzten Stunde", "Verbrauch Warmwasser letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_heat_additional_last_hour", 2299, "Energieprotokoll – Energieverbrauch der Zusatzheizung für Heizung in der letzten Stunde", "Zusatzheizung Heizung letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_dhw_additional_last_hour", 2301, "Energieprotokoll – Energieverbrauch der Zusatzheizung für Brauchwasser in der letzten Stunde", "Zusatzheizung Warmwasser letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_power_total_now", 2305, "Energieprotokoll – Tatsächlicher Energieverbrauch", "Elektrische Leistung aktuell", DeviceKey.F2050, "u32", 100, "kW", "power", verification="confirmed", note="Current COP verified on this installation.", invalid_raw_values=(0xFFFFFFFF,)),
    _input("energy_power_components_now", 2408, "Energieprotokoll – Tatsächlicher Energieverbrauch, Komponenten", "Inneneinheit Unterzähler", DeviceKey.VVM, "u32", 100, "kW", "power", diagnostic=True, verification="confirmed", note="Live test confirmed this as the components sub-counter. It is not added to register 2305."),
)

REGISTERS_BY_KEY = {spec.key: spec for spec in REGISTERS}

NUMBER_KEYS = (
    "filter_change_interval",
    "extra_dhw_minutes",
    *(f"ers_{side}_stage_{stage}" for side in ("exhaust", "supply")
      for stage in (4, 3, 2, 1, "normal")),
    "ers_min_exhaust_temperature",
)
