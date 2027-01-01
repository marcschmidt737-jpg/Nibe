"""Default Material Design icons by stable register key, independent of entity names."""

HEAT = "mdi:heat-wave"
ELECTRICITY = "mdi:lightning-bolt-outline"
HOT = "mdi:thermometer-high"
COLD = "mdi:thermometer-low"
ALARM_KEYS = {"alarm_number", "alarm_number_general"}


def alarm_icon(active: bool | None) -> str:
    """Never represent missing data as a confirmed all-clear."""
    if active is None:
        return "mdi:help-circle-outline"
    return "mdi:alarm-light" if active else "mdi:alarm-light-outline"


REGISTER_ICONS = {
    # ERS10-400
    "ers_exhaust_air": HOT,
    "ers_exhaust_air_out": COLD,
    "ers_supply_air": HOT,
    "ers_outdoor_air": COLD,
    "ers_exhaust_fan_speed": "mdi:fan-chevron-down",
    "ers_supply_fan_speed": "mdi:fan-chevron-down",
    "ventilation_mode": "mdi:fan-auto",
    "filter_change_interval": "mdi:calendar-clock",
    "ers_bypass_temperature": "mdi:thermometer-auto",
    # F2050
    "defrost_raw": "mdi:snowflake-melt",
    "bp8_dew_temperature": COLD,
    "condenser_supply_temperature": HOT,
    "discharge_temperature": HOT,
    "liquid_line_temperature": COLD,
    "evaporator_temperature": COLD,
    "condenser_pressure": "mdi:gauge",
    "compressor_frequency": "mdi:sine-wave",
    "compressor_frequency_requested": "mdi:waveform",
    "max_compressor_frequency_heating": "mdi:heat-pump",
    "compressor_status_raw": "mdi:heat-pump-outline",
    "compressor_starts": "mdi:counter",
    "compressor_runtime": "mdi:clock-outline",
    "compressor_runtime_dhw": "mdi:clock-outline",
    "eb101_size": "mdi:heat-pump-outline",
    "f2050_fan_speed_candidate_1968": "mdi:fan",
    # Power and energy across device boundaries
    "compressor_power_eb101": HEAT,
    "total_production": HEAT,
    "total_thermal_dhw": HEAT,
    "total_thermal_heating": HEAT,
    "total_energy_eme20": HEAT,
    "energy_heat_produced_last_hour": HEAT,
    "energy_dhw_produced_last_hour": HEAT,
    "total_consumption": ELECTRICITY,
    "energy_heat_consumed_last_hour": ELECTRICITY,
    "energy_dhw_consumed_last_hour": ELECTRICITY,
    "energy_power_total_now": ELECTRICITY,
    "energy_power_components_now": ELECTRICITY,
    # VVM S320
    "bt1_outdoor": "mdi:thermometer",
    "damped_outdoor_temperature": "mdi:weather-cloudy-clock",
    "bt2_supply": HOT,
    "bt3_return": COLD,
    "supply_target": "mdi:thermometer-check",
    "bt5_hot_water_start": "mdi:water-thermometer-outline",
    "bt6_hot_water_charge": "mdi:water-thermometer",
    "bt7_hot_water_top": "mdi:water-thermometer",
    "room_sensor_1_1": "mdi:home-thermometer",
    "room_target": "mdi:home-thermometer-outline",
    "room_influence": "mdi:thermostat-auto",
    "room_factor": "mdi:tune",
    "heating_curve": "mdi:chart-line",
    "heating_curve_offset": "mdi:plus-minus",
    "design_outdoor_temperature": "mdi:snowflake-thermometer",
    "delta_t_nat": "mdi:thermometer-lines",
    "degree_minutes": "mdi:chart-timeline-variant",
    "flow_bf1": "mdi:waves-arrow-right",
    "pump_speed_gp1": "mdi:water-pump",
    "dhw_diverter_qn10": "mdi:pipe-valve",
    "frost_protection": "mdi:snowflake",
    "additional_heat_runtime": "mdi:clock-outline",
    "additional_heat_steps": "mdi:radiator",
    "extra_dhw_active": "mdi:water-plus",
    "extra_dhw_minutes": "mdi:timer-outline",
    "extra_dhw_switch": "mdi:water-plus-outline",
    "hot_water_mode": "mdi:water-boiler",
    "pv_heating_influence": "mdi:solar-power",
    "pv_dhw_influence": "mdi:solar-power",
}


def register_icon(key: str) -> str | None:
    """Share icons between related sensors, selectors and controls."""
    if key.startswith(("ers_exhaust_stage_", "ers_supply_stage_")):
        return "mdi:fan-auto" if key.endswith("_normal") else "mdi:fan"
    if key.startswith("dhw_start_"):
        return "mdi:thermometer-chevron-up"
    if key.startswith("dhw_stop_"):
        return "mdi:thermometer-check"
    return REGISTER_ICONS.get(key)
