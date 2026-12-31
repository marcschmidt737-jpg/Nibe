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
    _input("max_compressor_frequency_heating", 141, "Max. Verdichterfrequenz, Erwärmung", "Maximale Verdichterfrequenz Heizen Rohwert", DeviceKey.VVM, "u16", 100, "Hz", "frequency", diagnostic=True, verification="probable"),
    _holding("degree_minutes", 11, "Gradminuten", "Gradminuten", DeviceKey.VVM, "s32", 10, "GM", diagnostic=True, verification="confirmed", note="Live test with little word order: -105.2 GM."),
    _holding("heating_curve", 26, "Heizkurve Klimatisierungssystem 1", "Heizkurve", DeviceKey.VVM, "s8", verification="probable"),
    _holding("heating_curve_offset", 30, "Verschieb. Heizkurve Klimatisierungssystem 1", "Parallelverschiebung", DeviceKey.VVM, "s8", verification="probable"),
    _holding("hot_water_mode", 56, "Brauchwasserstellung", "Warmwasserkomfort Rohwert", DeviceKey.VVM, "s8", verification="confirmed", note="NIBE documents R/W codes 0=small, 1=medium, 2=large. Other CSV values are not exposed for writing."),
    _holding("filter_change_interval", 119, "Zeit zwischen Filterwechsel", "Filterwechsel-Erinnerungsintervall", DeviceKey.ERS, "u8", unit=None, state_class=None, diagnostic=True, verification="probable", note="CSV range 1–24, default 3. VVM S320 manual confirms a configurable filter-cleaning reminder; months are the likely unit. Write is opt-in and range-limited."),
    _holding("extra_dhw_minutes", 225, "Mehr Brauchwasser (Anzahl Minuten)", "Mehr Brauchwasser Dauer", DeviceKey.VVM, "u16", 1, "min", state_class=None, diagnostic=True, verification="unknown", note="User requested writable minutes 30–120; CSV contains no limits or official scale confirmation. Writes are opt-in and constrained to the requested range."),
    _holding("extra_dhw_switch", 697, "Mehr Brauchwasser", "Mehr Brauchwasser", DeviceKey.VVM, "s8", state_class=None, diagnostic=True, verification="unknown", note="User requested 0=off / 1=on. NIBE UI also documents timed and one-time modes, so validate the 0/1 mapping against the controller. Writes are opt-in."),
    _holding("heating_pump_mode", 783, "Betriebsmodus Umwälzpumpe Heizung Wärmepumpe 1", "Betriebsmodus UWP Heizung (Rohwert)", DeviceKey.VVM, "u8", state_class=None, diagnostic=True, verification="probable", note="Holding-register setting exposed read-only as a raw sensor. NIBE documents ID 783 as 0=auto / 1=manual for SMO S40; VVM S320 mapping remains unconfirmed."),
    _holding("dhw_pump_mode", 799, "Betriebsmodus Umwälzpumpe Brauchwasser Wärmepumpe 1", "Betriebsmodus UWP Brauchwasser (Rohwert)", DeviceKey.VVM, "u8", state_class=None, diagnostic=True, verification="unknown", note="Holding-register setting exposed read-only as a raw sensor; enum and VVM S320 meaning are not documented in the checked NIBE source."),
    _holding("pv_heating_influence", 1069, "PV-Modul beeinflusst Erwärmung (EME)", "PV für Heizung aktiv", DeviceKey.VVM, "u8", state_class=None, diagnostic=True, verification="probable", note="CSV range 0–1 and user requested 0=off / 1=on. Holding-register writes are opt-in."),
    _holding("pv_dhw_influence", 1070, "PV-Modul beeinflusst Brauchwasser (EME)", "PV für Brauchwasser aktiv", DeviceKey.VVM, "u8", state_class=None, diagnostic=True, verification="probable", note="CSV range 0–1 and user requested 0=off / 1=on. Holding-register writes are opt-in."),
    _holding("ventilation_mode", 104, "Ventilationsmodus", "Ventilationsmodus Rohwert", DeviceKey.ERS, "u8", diagnostic=True, verification="unknown", note="CSV range 0–4; enum not verified."),
    _holding("design_outdoor_temperature", 140, "Dimensionierte Außenlufttemperatur", "NAT / dimensionierte Außenlufttemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable"),
    _holding("delta_t_nat", 141, "Delta-T für NAT", "Delta T NAT", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable"),
    _holding("hot_water_comfort_raw", 694, "Brauchwasserkomfort", "Brauchwasserkomfort Rohwert", DeviceKey.VVM, "u8", diagnostic=True, verification="unknown", note="CSV gives 0/1; meaning not verified."),

    # ERS1/AZ30, confirmed by the operator to be the ERS10-400.
    _input("ers_exhaust_air", 19, "Abluft (AZ30-BT20)", "Ablufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="probable"),
    _input("ers_exhaust_air_out", 20, "Fortluft (AZ30-BT21)", "Fortlufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="probable"),
    _input("ers_supply_air", 42, "Zuluft (AZ30-BT22)", "Zulufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="probable"),
    _input("ers_outdoor_air", 107, "Außenlufttemperatur (AZ30-BT23)", "Außenlufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="probable"),
    _input("s135_incoming_air", 364, "Eintrittsluft (S135-BT77)", "Eintrittsluft (S135-BT77)", DeviceKey.VVM, "s16", 10, "°C", "temperature", diagnostic=True, verification="probable", note="NIBE S135 manual identifies BT77 as incoming-air temperature; it is separate from evaporator BT16 (1622). This source is not an ERS10-400 or F2050 fan reading."),
    _input("ers_exhaust_fan_speed", 2251, "ERS 1, Abluftventilatordrehzahl (GQ2)", "Abluftventilator", DeviceKey.ERS, "u8", 1, "%", "speed", diagnostic=True, verification="probable"),
    _input("ers_supply_fan_speed", 2252, "Fan speed ERS1 (GQ3)", "Zuluftventilator", DeviceKey.ERS, "u8", 1, "%", "speed", diagnostic=True, verification="probable"),
    # Fan stage percentages are shown as read-only settings pending S320 firmware verification.
    *tuple(
        _holding(f"ers_exhaust_stage_{stage}", address, f"Abluftventilator Drehzahl {stage} (ERS 1)", f"Abluft Stufe {stage} Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", diagnostic=True, verification="probable", note="Read-only until write support is verified on VVM S320 firmware.")
        for stage, address in ((4, 1021), (3, 1022), (2, 1023), (1, 1024))
    ),
    *tuple(
        _holding(f"ers_supply_stage_{stage}", address, f"Zuluftventilator Drehzahl {stage} (ERS 1)", f"Zuluft Stufe {stage} Sollwert", DeviceKey.ERS, "u8", 1, "%", "speed", diagnostic=True, verification="probable", note="Read-only until write support is verified on VVM S320 firmware.")
        for stage, address in ((4, 1038), (3, 1039), (2, 1040), (1, 1041))
    ),

    # F2050-6 compressor and refrigerant circuit (EB101/EP14).
    _input("bp8_dew_temperature", 550, "Niederdruck (EB101 BP8 dew)", "BP8 Taupunkttemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", diagnostic=True, verification="confirmed"),
    _input("f2050_fan_rpm", 557, "Ventilator U/min (EB101-EP14)", "Ventilatordrehzahl", DeviceKey.F2050, "u16", 1, "rpm", "rotational_speed", verification="probable"),
    _input("f2050_fan_status_raw", 556, "Ventilatorstatus (EB101-EP14)", "Ventilatorstatus Rohwert", DeviceKey.F2050, "u8", state_class=None, diagnostic=True, verification="unknown", note="Read-only raw status candidate for the fan that currently reports 0 rpm."),
    _input("f2050_fan_speed_candidate_1968", 1968, "Ventilatordrehzahl (EB101-EP14), Register 1968", "Ventilatordrehzahl Kandidat 1968 Rohwert", DeviceKey.F2050, "u8", state_class=None, diagnostic=True, verification="unknown", note="CSV lists a second fan-speed candidate without a unit or scaling; keep as a raw diagnostic value until compared live."),
    _input("f2050_fan_speed_candidate_1974", 1974, "Ventilatordrehzahl (EB100-EP14), Register 1974", "Ventilatordrehzahl Kandidat 1974 Rohwert", DeviceKey.F2050, "u8", state_class=None, diagnostic=True, verification="unknown", note="CSV lists a second fan-speed candidate without a unit or scaling; keep as a raw diagnostic value until compared live."),
    _input("dhw_comfort_mode_raw", 1129, "Betriebsmodus Brauchwasserkomfort", "Brauchwasserkomfort Betriebsmodus Rohwert", DeviceKey.VVM, "u8", diagnostic=True, verification="unknown", note="Enum encoding not verified; raw numeric value only."),
    _input("compressor_status_raw", 1484, "Verdichterstatus (EB101)", "Verdichterstatus Rohwert", DeviceKey.F2050, "u8", diagnostic=True, verification="unknown", note="Value encoding not verified."),
    _input("compressor_starts", 1489, "Verdichter, Anzahl Starts (EB101-EP14)", "Verdichterstarts", DeviceKey.F2050, "u32", state_class=None, diagnostic=True, verification="confirmed", note="Live test with little word order: 3880 starts."),
    _input("compressor_runtime", 1491, "Verdichter, Gesamtbetriebszeit (EB101-EP14)", "Verdichterbetriebszeit Rohwert", DeviceKey.F2050, "u32", 1, "h", state_class=None, diagnostic=True, verification="unknown", note="CSV u32/factor 1 differs from published NIBE tables; validate before treating as an accurate total."),
    _input("condenser_supply_temperature", 1478, "Kondensatorfühler, Vorlauf (EB101-BT12)", "Kondensator Vorlauf", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("discharge_temperature", 1479, "Heißgas (EB101-BT14)", "Heißgastemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("liquid_line_temperature", 1480, "Flüssigkeitsleitung (EB101-BT15)", "Flüssigkeitsleitung", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="unknown"),
    _input("evaporator_temperature", 1622, "Verdampfer (EB101-BT16)", "Verdampfertemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("condenser_pressure", 1801, "Druckgeber, Kondensator (EB101-BP4)", "Kondensatordruck BP4", DeviceKey.F2050, "s16", 10, "bar", "pressure", diagnostic=True, verification="confirmed"),
    _input("compressor_frequency", 1803, "Aktuelle Verdichterfrequenz (EB101)", "Aktuelle Frequenz Verdichter", DeviceKey.F2050, "s16", 10, "Hz", "frequency", verification="probable"),
    _input("compressor_frequency_requested", 1854, "Angeforderte Verdichterfrequenz (EB101)", "Angeforderte Frequenz Verdichter", DeviceKey.F2050, "u8", 1, "Hz", "frequency", diagnostic=True, verification="probable"),
    _input("defrost_raw", 1805, "Enteisung (EB101)", "Abtauung Rohzustand", DeviceKey.F2050, "u8", diagnostic=True, verification="confirmed", note="0=off, 1=active, 2=passive."),
    _input("compressor_power_eb101", 1806, "Leistung (EB101-EP14)", "Thermische Leistung aktuell", DeviceKey.F2050, "u8", 1, "kW", "power", verification="unknown", note="Renamed as requested. Thermal interpretation/system boundary is not confirmed; COP is provisional."),
    _input("dhw_diverter_qn10", 2196, "Umschaltventil Brauchwasser (QN10)", "Brauchwasserumschaltventil Rohwert", DeviceKey.VVM, "u8", diagnostic=True, verification="confirmed", note="NIBE documents 0=heating, 1=domestic hot water; this alone is not the complete system mode."),

    # Energy-log values remain separate from the provisional current-power COP.
    _input("energy_heat_produced_last_hour", 2283, "Energieprotokoll – Erzeugte Energie für Heizung in der letzten Stunde", "Erzeugte Energie Heizung letzte Stunde", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="probable", note="NIBE describes this as last/current-hour energy; the register can legitimately remain unchanged between log updates."),
    _input("energy_dhw_produced_last_hour", 2285, "Energieprotokoll – Erzeugte Energie für Brauchwasser in der letzten Stunde", "Erzeugte Energie Warmwasser letzte Stunde", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="probable", note="NIBE describes this as last/current-hour energy; the register can legitimately remain unchanged between log updates."),
    _input("energy_heat_consumed_last_hour", 2291, "Energieprotokoll – Energieverbrauch für Heizung in der letzten Stunde", "Verbrauch Heizung letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_dhw_consumed_last_hour", 2293, "Energieprotokoll – Energieverbrauch für Brauchwasser in der letzten Stunde", "Verbrauch Warmwasser letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_heat_additional_last_hour", 2299, "Energieprotokoll – Energieverbrauch der Zusatzheizung für Heizung in der letzten Stunde", "Zusatzheizung Heizung letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_dhw_additional_last_hour", 2301, "Energieprotokoll – Energieverbrauch der Zusatzheizung für Brauchwasser in der letzten Stunde", "Zusatzheizung Warmwasser letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_power_total_now", 2305, "Energieprotokoll – Tatsächlicher Energieverbrauch", "Elektrische Leistung aktuell", DeviceKey.VVM, "u32", 100, "kW", "power", verification="unknown", note="Renamed as requested. The previously observed 22,282.24 kW is implausible and must be checked before interpreting the COP."),
    _input("energy_power_components_now", 2408, "Energieprotokoll – Tatsächlicher Energieverbrauch, Komponenten", "Komponenten-Unterzähler", DeviceKey.VVM, "u32", 100, "kW", "power", diagnostic=True, verification="unknown", note="Sub-meter of register 2305; diagnostic only and never added to 2305."),
)

REGISTERS_BY_KEY = {spec.key: spec for spec in REGISTERS}
