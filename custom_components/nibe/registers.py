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
    _input("heat_pump_1_requested_frequency", 301, "Wärmepumpe 1 angeforderte Verdichterfrequenz", "Angeforderte Verdichterfrequenz Wärmepumpe 1", DeviceKey.F2050, "u8", 10, "Hz", "frequency", diagnostic=True, verification="probable", note="NIBE documents ID 301 as u8/Hz with divisor 10; this corrects the CSV divisor 1."),
    _input("main_unit_requested_frequency", 302, "Haupteinheit angeforderte Verdichterfrequenz", "Angeforderte Verdichterfrequenz Haupteinheit", DeviceKey.F2050, "u8", 1, "Hz", "frequency", diagnostic=True, verification="probable", note="F2050 device assignment requested by operator; datatype/factor retained from the CSV because no NIBE source for ID 302 was found."),
    _holding("degree_minutes", 11, "Gradminuten", "Gradminuten", DeviceKey.VVM, "s32", 10, "GM", diagnostic=True, verification="confirmed", note="Live test with little word order: -105.2 GM."),
    _holding("heating_curve", 26, "Heizkurve Klimatisierungssystem 1", "Heizkurve", DeviceKey.VVM, "s8", verification="probable"),
    _holding("heating_curve_offset", 30, "Verschieb. Heizkurve Klimatisierungssystem 1", "Parallelverschiebung", DeviceKey.VVM, "s8", verification="probable"),
    _holding("hot_water_mode", 56, "Brauchwasserstellung", "Warmwasserkomfort Rohwert", DeviceKey.VVM, "s8", verification="confirmed", note="NIBE documents R/W codes 0=small, 1=medium, 2=large. Other CSV values are not exposed for writing."),
    _holding("ventilation_mode", 104, "Ventilationsmodus", "Ventilationsmodus Rohwert", DeviceKey.ERS, "u8", diagnostic=True, verification="unknown", note="CSV range 0–4; enum not verified."),
    _holding("design_outdoor_temperature", 140, "Dimensionierte Außenlufttemperatur", "NAT / dimensionierte Außenlufttemperatur", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable"),
    _holding("delta_t_nat", 141, "Delta-T für NAT", "Delta T NAT", DeviceKey.VVM, "s16", 10, "°C", "temperature", verification="probable"),
    _holding("hot_water_comfort_raw", 694, "Brauchwasserkomfort", "Brauchwasserkomfort Rohwert", DeviceKey.VVM, "u8", diagnostic=True, verification="unknown", note="CSV gives 0/1; meaning not verified."),

    # ERS1/AZ30, confirmed by the operator to be the ERS10-400.
    _input("ers_exhaust_air", 19, "Abluft (AZ30-BT20)", "Ablufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="probable"),
    _input("ers_exhaust_air_out", 20, "Fortluft (AZ30-BT21)", "Fortlufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="probable"),
    _input("ers_supply_air", 42, "Zuluft (AZ30-BT22)", "Zulufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="probable"),
    _input("ers_outdoor_air", 107, "Außenlufttemperatur (AZ30-BT23)", "Außenlufttemperatur", DeviceKey.ERS, "s16", 10, "°C", "temperature", verification="probable"),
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
    _input("bp9_dew_temperature", 551, "Hochdruck (EB101 BP9 dew)", "BP9 Taupunkttemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", diagnostic=True, verification="confirmed"),
    _input("f2050_fan_rpm", 557, "Ventilator U/min (EB101-EP14)", "Ventilatordrehzahl", DeviceKey.F2050, "u16", 1, "rpm", "rotational_speed", verification="probable"),
    _input("dhw_comfort_mode_raw", 1129, "Betriebsmodus Brauchwasserkomfort", "Brauchwasserkomfort Betriebsmodus Rohwert", DeviceKey.VVM, "u8", diagnostic=True, verification="unknown", note="Enum encoding not verified; raw numeric value only."),
    _input("compressor_status_raw", 1484, "Verdichterstatus (EB101)", "Verdichterstatus Rohwert", DeviceKey.F2050, "u8", diagnostic=True, verification="unknown", note="Value encoding not verified."),
    _input("compressor_starts", 1489, "Verdichter, Anzahl Starts (EB101-EP14)", "Verdichterstarts", DeviceKey.F2050, "u32", state_class=None, diagnostic=True, verification="confirmed", note="Live test with little word order: 3880 starts."),
    _input("compressor_runtime", 1491, "Verdichter, Gesamtbetriebszeit (EB101-EP14)", "Verdichterbetriebszeit Rohwert", DeviceKey.F2050, "u32", 1, "h", state_class=None, diagnostic=True, verification="unknown", note="CSV u32/factor 1 differs from published NIBE tables; validate before treating as an accurate total."),
    _input("condenser_supply_temperature", 1478, "Kondensatorfühler, Vorlauf (EB101-BT12)", "Kondensator Vorlauf", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("discharge_temperature", 1479, "Heißgas (EB101-BT14)", "Heißgastemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("liquid_line_temperature", 1480, "Flüssigkeitsleitung (EB101-BT15)", "Flüssigkeitsleitung", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="unknown"),
    _input("suction_gas_temperature", 1481, "Sauggas (EB101-BT17)", "Sauggas", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="unknown", note="NIBE specifies s16 with divisor 10. The live-test raw value -32760 (0x8008) is physically impossible; no extra bit mask is documented, so this value is marked invalid rather than converted to a guessed temperature.", invalid_raw_values=(-32760, -32768)),
    _input("evaporator_temperature", 1622, "Verdampfer (EB101-BT16)", "Verdampfertemperatur", DeviceKey.F2050, "s16", 10, "°C", "temperature", verification="probable"),
    _input("condenser_pressure", 1801, "Druckgeber, Kondensator (EB101-BP4)", "Kondensatordruck BP4", DeviceKey.F2050, "s16", 10, "bar", "pressure", diagnostic=True, verification="confirmed"),
    _input("low_pressure_register_1802", 1802, "Niederdruck (EB101-BP8)", "Niederdruckwert Register 1802", DeviceKey.F2050, "s16", 10, "bar", "pressure", diagnostic=True, verification="unknown", note="CSV says BP8; published NIBE S-Series table labels ID 1802 BP2. NIBE's unavailable s16 sentinel -32768 is not a pressure reading.", invalid_raw_values=(-32768,)),
    _input("compressor_frequency", 1803, "Aktuelle Verdichterfrequenz (EB101)", "Verdichterfrequenz", DeviceKey.F2050, "s16", 10, "Hz", "frequency", verification="probable"),
    _input("compressor_frequency_requested", 1854, "Angeforderte Verdichterfrequenz (EB101)", "Angeforderte Verdichterfrequenz", DeviceKey.F2050, "u8", 1, "Hz", "frequency", diagnostic=True, verification="probable"),
    _input("low_pressure_sensor_raw", 1902, "Niederdruckfühler, unbearbeitet (EB101-EP14)", "Niederdruckfühler Rohwert", DeviceKey.F2050, "s16", diagnostic=True, verification="probable", note="Raw sensor value; scale and physical interpretation are not specified here."),
    _input("defrost_raw", 1805, "Enteisung (EB101)", "Abtauung Rohzustand", DeviceKey.F2050, "u8", diagnostic=True, verification="confirmed", note="0=off, 1=active, 2=passive."),
    _input("compressor_power_eb101", 1806, "Leistung (EB101-EP14)", "F2050 Leistung (Systemgrenze offen)", DeviceKey.F2050, "u8", 1, "kW", "power", verification="unknown", note="Electrical/thermal system boundary is unverified; visible as a candidate, not labelled as electrical or thermal power."),
    _input("dhw_diverter_qn10", 2196, "Umschaltventil Brauchwasser (QN10)", "Brauchwasserumschaltventil Rohwert", DeviceKey.VVM, "u8", diagnostic=True, verification="confirmed", note="NIBE documents 0=heating, 1=domestic hot water; this alone is not the complete system mode."),

    # Energy-log values for later boundary validation. No COP is derived yet.
    _input("energy_heat_produced_last_hour", 2283, "Energieprotokoll – Erzeugte Energie für Heizung in der letzten Stunde", "Erzeugte Energie Heizung heute", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="unknown", note="Display name and device assignment requested by operator. Source datatype is u32/100; NIBE register descriptions call ID 2283 last/current-hour energy, so the daily interval still needs confirmation."),
    _input("energy_dhw_produced_last_hour", 2285, "Energieprotokoll – Erzeugte Energie für Brauchwasser in der letzten Stunde", "Erzeugte Energie Warmwasser heute", DeviceKey.F2050, "u32", 100, "kWh", state_class=None, verification="unknown", note="Display name and device assignment requested by operator. Source datatype is u32/100; NIBE register descriptions call ID 2285 last/current-hour energy, so the daily interval still needs confirmation."),
    _input("energy_heat_consumed_last_hour", 2291, "Energieprotokoll – Energieverbrauch für Heizung in der letzten Stunde", "Verbrauch Heizung letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_dhw_consumed_last_hour", 2293, "Energieprotokoll – Energieverbrauch für Brauchwasser in der letzten Stunde", "Verbrauch Warmwasser letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_heat_additional_last_hour", 2299, "Energieprotokoll – Energieverbrauch der Zusatzheizung für Heizung in der letzten Stunde", "Zusatzheizung Heizung letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_dhw_additional_last_hour", 2301, "Energieprotokoll – Energieverbrauch der Zusatzheizung für Brauchwasser in der letzten Stunde", "Zusatzheizung Warmwasser letzte Stunde", DeviceKey.VVM, "u32", 100, "kWh", diagnostic=True, verification="unknown"),
    _input("energy_power_total_now", 2305, "Energieprotokoll – Tatsächlicher Energieverbrauch", "Aktuelle elektrische Leistungsaufnahme", DeviceKey.VVM, "u32", 100, "kW", "power", verification="unknown", note="NIBE's register name is current power consumption. Keep its kW value separate from the kWh energy-log registers."),
    _input("energy_power_components_now", 2408, "Energieprotokoll – Tatsächlicher Energieverbrauch, Komponenten", "Komponenten-Unterzähler", DeviceKey.VVM, "u32", 100, "kW", "power", diagnostic=True, verification="unknown", note="Sub-meter of register 2305; diagnostic only and never added to 2305."),
)

REGISTERS_BY_KEY = {spec.key: spec for spec in REGISTERS}
