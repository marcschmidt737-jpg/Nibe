"""Regression tests for the NIBE controls. Run in a Home Assistant environment."""

import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock, call, patch

from homeassistant.components.climate import HVACMode
from homeassistant.exceptions import HomeAssistantError

from custom_components.nibe import _remove_retired_entities, _setup_options, sensor
from custom_components.nibe.binary_sensor import NibeErsFault, NibeFilterAlarm, NibeStateSensor
from custom_components.nibe.button import NibeFilterResetButton
from custom_components.nibe.config_flow import NibeOptionsFlow
from custom_components.nibe.const import (
    CONF_DHW_RUNTIME_OFFSET, CONF_RUNTIME_OFFSET, CONF_SHOW_DIAGNOSTICS, DeviceKey,
)
from custom_components.nibe.climate import NibeRoomThermostat, NibeVentilation
from custom_components.nibe.coordinator import READ_PLAN, NibeCoordinator, NibeSnapshot
from custom_components.nibe.image import HeatingCurve
from custom_components.nibe.modbus import RegisterReading, decode_words
from custom_components.nibe.number import NibeRegisterNumber
from custom_components.nibe.registers import DHW_TEMPERATURES, NUMBER_KEYS, REGISTERS_BY_KEY
from custom_components.nibe.sensor import NibeCurrentCopSensor, NibeRegisterSensor, NibeSpreadSensor
from custom_components.nibe.water_heater import NibeWaterHeater


def snapshot(**values: int) -> NibeSnapshot:
    """Create one poll from raw single-word register values."""
    readings = {}
    for key, word in values.items():
        spec = REGISTERS_BY_KEY[key]
        raw, value = decode_words(spec, (word,))
        readings[key] = RegisterReading(spec, (word,), raw, value)
    return NibeSnapshot(readings, datetime.now(timezone.utc))


class TestControls(unittest.IsolatedAsyncioTestCase):
    """Use a simulated Modbus unit without scheduling a poll or touching hardware."""

    def setUp(self):
        self.unit = AsyncMock()
        self.coordinator = coordinator = object.__new__(NibeCoordinator)
        coordinator.unit = self.unit
        coordinator.entry = SimpleNamespace(entry_id="test", options={})
        coordinator.last_update_success = True
        coordinator.data = snapshot(alarm_number=222, alarm_number_general=0)
        coordinator._filter_reset_lock = asyncio.Lock()
        coordinator._control_lock = asyncio.Lock()
        coordinator.async_request_refresh = AsyncMock()

    async def test_reset_requires_fresh_isolated_alarm_before_each_write(self):
        self.unit.read_input_registers.side_effect = [[222, 0], [0, 222]]
        await self.coordinator.async_reset_filter_alarm()
        self.assertEqual(self.unit.mock_calls, [
            call.read_input_registers(1975, 2), call.write_register(22, 0),
            call.read_input_registers(1975, 2), call.write_register(22, 1),
        ])

    async def test_missing_other_or_stale_alarm_blocks_reset(self):
        for pair in ([], [222], [0, 0], [222, 23], [65535, 222]):
            with self.subTest(pair=pair):
                self.unit.read_input_registers.return_value = pair
                with self.assertRaises(HomeAssistantError):
                    await self.coordinator.async_reset_filter_alarm()
        self.unit.write_register.assert_not_awaited()

    async def test_competing_alarm_stops_reset_before_rising_edge(self):
        self.unit.read_input_registers.side_effect = [[222, 0], [222, 123]]
        with self.assertRaises(HomeAssistantError):
            await self.coordinator.async_reset_filter_alarm()
        self.unit.write_register.assert_awaited_once_with(22, 0)

    async def test_no_unrestricted_reset_timer_or_invalid_control_writes(self):
        for address, value in ((22, 1), (225, 60), (26, 16), (30, -11), (30, 11),
                               (56, 3), (104, 5), (697, 0), (1069, 2), (1070, -1)):
            with self.subTest(address=address, value=value):
                with self.assertRaises(HomeAssistantError):
                    await self.coordinator.async_write_control_register(address, value)
        self.unit.write_register.assert_not_awaited()

    async def test_signed_offset_smart_control_and_one_shot(self):
        self.unit.read_holding_registers.side_effect = [[0xFFFE], [0xFE], [4], [1]]
        for address, value in ((30, -2), (30, -2), (56, 4), (697, 1)):
            await self.coordinator.async_write_control_register(address, value)
        self.assertEqual(self.unit.write_register.await_args_list, [
            call(30, 0xFFFE), call(30, 0xFFFE), call(56, 4), call(697, 1)
        ])

    async def test_nat_fields_use_signed_tenths_and_independent_limits(self):
        for key, address, low, high in (
            ("design_outdoor_temperature", 140, -40, 20), ("delta_t_nat", 141, 1, 25),
        ):
            field = NibeRegisterNumber(self.coordinator, REGISTERS_BY_KEY[key])
            self.assertEqual(field._attr_native_step, 0.1)
            for value in (low, high, low + 0.3):
                word = round(value * 10) & 0xFFFF
                self.coordinator.data = snapshot(**{key: word})
                self.assertEqual(field.native_value, value)
                self.unit.read_holding_registers.return_value = [word]
                await field.async_set_native_value(value)
                self.unit.write_register.assert_awaited_with(address, word)
            self.unit.write_register.reset_mock()
            for invalid in (low - 0.1, high + 0.1, 1.01, float("nan"), True):
                with self.assertRaises(HomeAssistantError):
                    await field.async_set_native_value(invalid)
            self.unit.write_register.assert_not_awaited()

    async def test_boiler_uses_bt7_and_only_known_comfort_codes(self):
        boiler = NibeWaterHeater(self.coordinator)
        for code, label in ((0, "Niedrig"), (1, "Mittel"), (2, "Hoch"), (4, "Smart Control")):
            self.coordinator.data = snapshot(hot_water_mode=code, bt7_hot_water_top=473)
            self.assertEqual(boiler.native_current_temperature, 47.3)
            self.assertEqual(boiler.current_operation, label)
            self.unit.read_holding_registers.return_value = [code]
            await boiler.async_set_operation_mode(label)
            self.unit.write_register.assert_awaited_with(56, code)
        self.coordinator.data = snapshot(hot_water_mode=3)
        self.assertIsNone(boiler.current_operation)
        self.assertIsNone(boiler.native_current_temperature)
        with self.assertRaises(HomeAssistantError):
            await boiler.async_set_operation_mode("off")
        self.assertEqual(self.unit.write_register.await_count, 4)

    async def test_ventilation_normal_is_not_off(self):
        ventilation = NibeVentilation(self.coordinator)
        for code in range(5):
            label = f"Stufe {code}" if code else "Normal"
            self.coordinator.data = snapshot(ventilation_mode=code, ers_exhaust_air=218, ers_supply_air=183)
            self.assertEqual(ventilation.fan_mode, label)
            self.assertEqual(ventilation.native_current_temperature, 18.3)
            self.unit.read_holding_registers.return_value = [code]
            await ventilation.async_set_fan_mode(label)
            self.unit.write_register.assert_awaited_with(104, code)
        with self.assertRaises(HomeAssistantError):
            await ventilation.async_set_hvac_mode(HVACMode.OFF)
        with self.assertRaises(HomeAssistantError):
            await ventilation.async_set_fan_mode("Stufe 5")
        self.assertEqual(self.unit.write_register.await_count, 5)

    async def test_thermostat_never_switches_the_plant_to_manual(self):
        thermostat = NibeRoomThermostat(self.coordinator)
        self.coordinator.data = snapshot(room_sensor_1_1=214, room_target=210, room_influence=0)
        self.assertEqual(thermostat.hvac_mode, HVACMode.AUTO)
        self.assertEqual(thermostat.native_current_temperature, 21.4)
        self.assertIsNone(thermostat.native_target_temperature)
        self.unit.read_input_registers.return_value = [216]
        self.unit.read_holding_registers.side_effect = [[0], [1], [216], [1], [215], [1], [200], [0]]
        await thermostat.async_turn_on()
        self.unit.read_input_registers.assert_awaited_once_with(26, 1)
        self.coordinator.data = snapshot(room_sensor_1_1=214, room_target=210, room_influence=1)
        self.assertEqual(thermostat.hvac_mode, HVACMode.HEAT)
        self.assertEqual(thermostat.native_target_temperature, 21.6)
        await thermostat.async_set_temperature(temperature=21.5)
        self.assertEqual(thermostat.native_target_temperature, 21.5)
        await thermostat.async_set_hvac_mode(HVACMode.AUTO)
        self.assertEqual(self.unit.write_register.await_args_list, [
            call(202, 1), call(206, 216), call(206, 215), call(206, 200), call(202, 0),
        ])
        self.assertNotIn(HVACMode.OFF, thermostat._attr_hvac_modes)

    async def test_heat_start_checks_live_mode_and_bt50_before_writing(self):
        thermostat = NibeRoomThermostat(self.coordinator)
        self.coordinator.data = snapshot(room_sensor_1_1=209, room_influence=0)
        self.unit.read_holding_registers.return_value = [0]
        for reply in ([159], [251], [32768], [32767], [], TimeoutError()):
            self.unit.read_input_registers.side_effect = [reply]
            with self.assertRaises(HomeAssistantError):
                await thermostat.async_turn_on()
        self.unit.read_holding_registers.return_value = [1]
        self.coordinator.last_room_target = 23.0
        await thermostat.async_turn_on()
        self.assertEqual(self.coordinator.last_room_target, 23)
        self.unit.write_register.assert_not_awaited()

    async def test_heat_start_does_not_report_unconfirmed_target(self):
        thermostat = NibeRoomThermostat(self.coordinator)
        self.coordinator.data = snapshot(room_sensor_1_1=209, room_influence=0)
        self.unit.read_input_registers.return_value = [209]
        self.unit.read_holding_registers.side_effect = [[0], [1], [230]]
        with self.assertRaisesRegex(HomeAssistantError, "BT50-Sollwert"):
            await thermostat.async_turn_on()
        self.assertIsNone(self.coordinator.last_room_target)
        self.assertEqual(self.unit.write_register.await_args_list, [call(202, 1), call(206, 209)])
        self.coordinator.async_request_refresh.assert_awaited_once()

    async def test_thermostat_blocks_off_invalid_inputs_and_missing_room_sensor(self):
        thermostat = NibeRoomThermostat(self.coordinator)
        self.coordinator.data = snapshot(room_target=210, room_influence=0)
        with self.assertRaises(HomeAssistantError):
            await thermostat.async_turn_on()
        self.coordinator.data = snapshot(room_sensor_1_1=201, room_target=210, room_influence=0)
        with self.assertRaises(HomeAssistantError):
            await thermostat.async_set_temperature(temperature=22)
        with self.assertRaises(HomeAssistantError):
            await thermostat.async_set_hvac_mode(HVACMode.OFF)
        for value in (4.9, 30.1, 20.05):
            with self.assertRaises(HomeAssistantError):
                await thermostat.async_set_temperature(temperature=value, hvac_mode=HVACMode.HEAT)
        for address, raw in ((181, 0), (237, 1), (2743, 1), (210, 61), (206, 301), (202, 2)):
            with self.assertRaises(HomeAssistantError):
                await self.coordinator.async_write_control_register(address, raw)
        self.unit.write_register.assert_not_awaited()

    async def test_failed_setpoint_readback_never_changes_mode(self):
        thermostat = NibeRoomThermostat(self.coordinator)
        self.coordinator.data = snapshot(room_sensor_1_1=201, room_target=210, room_influence=1)
        self.unit.read_holding_registers.side_effect = [[1], [210]]
        with self.assertRaises(HomeAssistantError):
            await thermostat.async_set_temperature(temperature=22, hvac_mode=HVACMode.HEAT)
        self.unit.write_register.assert_awaited_once_with(206, 220)

    async def test_heat_to_auto_resets_once_even_without_bt50(self):
        thermostat = NibeRoomThermostat(self.coordinator)
        self.coordinator.data = snapshot(room_influence=1)
        self.unit.read_holding_registers.side_effect = [[1], [200], [0]]
        await thermostat.async_set_hvac_mode(HVACMode.AUTO)
        self.assertEqual(self.unit.mock_calls, [
            call.read_holding_registers(202, 1),
            call.write_register(206, 200), call.read_holding_registers(206, 1),
            call.write_register(202, 0), call.read_holding_registers(202, 1),
        ])
        self.unit.reset_mock()
        self.unit.read_holding_registers.side_effect = [[0]]
        await thermostat.async_set_hvac_mode(HVACMode.AUTO)
        self.unit.write_register.assert_not_awaited()
        self.coordinator.data = snapshot(room_influence=0)
        self.unit.reset_mock()
        await thermostat.async_set_hvac_mode(HVACMode.AUTO)
        self.assertEqual(self.unit.mock_calls, [])
        self.assertIsNone(thermostat.native_target_temperature)

    async def test_auto_never_disables_influence_before_confirmed_reset(self):
        thermostat = NibeRoomThermostat(self.coordinator)
        self.coordinator.data = snapshot(room_influence=1, room_sensor_1_1=214)
        for reply in ([230], [], TimeoutError()):
            self.unit.reset_mock()
            self.unit.read_holding_registers.side_effect = [[1], reply]
            with self.assertRaises(HomeAssistantError):
                await thermostat.async_set_hvac_mode(HVACMode.AUTO)
            self.unit.write_register.assert_awaited_once_with(206, 200)
        self.unit.reset_mock()
        self.unit.read_holding_registers.side_effect = [[1], [200], [1]]
        with self.assertRaisesRegex(HomeAssistantError, "20 °C bestätigt"):
            await thermostat.async_set_hvac_mode(HVACMode.AUTO)
        self.assertEqual(self.unit.write_register.await_args_list, [call(206, 200), call(202, 0)])

    async def test_room_target_is_input_only_and_rechecks_influence(self):
        field = NibeRegisterNumber(self.coordinator, REGISTERS_BY_KEY["room_target"])
        self.assertFalse(any(s.key == "room_target" for b in READ_PLAN for s in b.specs))
        self.assertEqual(field.icon, "mdi:home-thermometer-outline")
        self.coordinator.data = snapshot(room_influence=0, room_target=217, room_sensor_1_1=208)
        self.assertIsNone(field.native_value)
        self.assertFalse(field.available)
        self.assertFalse(field.editable)
        with self.assertRaises(HomeAssistantError):
            await field.async_set_native_value(21.3)
        with self.assertRaises(HomeAssistantError):
            await NibeRoomThermostat(self.coordinator).async_set_temperature(
                temperature=21.3, hvac_mode=HVACMode.HEAT
            )
        self.coordinator.data = snapshot(room_influence=1, room_sensor_1_1=208)
        self.assertTrue(field.available)
        self.assertTrue(field.editable)
        for value in (15.9, 25.1, 21.05):
            with self.assertRaises(HomeAssistantError):
                await field.async_set_native_value(value)
        for response in ([0], [], [255], TimeoutError()):
            self.unit.read_holding_registers.side_effect = [response]
            with self.assertRaises(HomeAssistantError):
                await field.async_set_native_value(21.3)
        self.unit.write_register.assert_not_awaited()
        for value in (16, 21.3, 25):
            raw = round(value * 10)
            self.unit.read_holding_registers.side_effect = [[1], [raw]]
            await field.async_set_native_value(value)
            self.unit.write_register.assert_awaited_with(206, raw)
            self.assertIsNone(field.native_value)
            self.assertIsNotNone(field.extra_state_attributes["last_submission"])
            self.assertNotIn("raw_value", field.extra_state_attributes)
            self.assertEqual(NibeRoomThermostat(self.coordinator).native_target_temperature, value)

    async def test_six_dhw_fields_read_and_write_only_the_requested_setting(self):
        words = [450, 420, 390, 480, 450, 420]
        self.assertEqual([s.address for s in DHW_TEMPERATURES], [58, 59, 60, 62, 63, 64])
        self.coordinator.data = snapshot(**{s.key: w for s, w in zip(DHW_TEMPERATURES, words)})
        for spec, raw in zip(DHW_TEMPERATURES, words):
            self.assertIn(spec.key, NUMBER_KEYS)
            field = NibeRegisterNumber(self.coordinator, spec)
            self.assertEqual(field._attr_native_step, 1)
            self.assertEqual(field.native_value, raw / 10)
            if spec.address == 63:
                self.assertEqual(field.native_min_value, 44)
                self.assertEqual(field.native_max_value, 47)
            self.unit.reset_mock()
            self.unit.read_holding_registers.side_effect = [words[:3], words[3:], [raw + 10]]
            await field.async_set_native_value((raw + 10) / 10)
            self.assertEqual(self.unit.mock_calls, [
                call.read_holding_registers(58, 3), call.read_holding_registers(62, 3),
                call.write_register(spec.address, raw + 10), call.read_holding_registers(spec.address, 1),
            ])

    async def test_dhw_legacy_tenths_read_without_fractional_writes(self):
        words = [455, 420, 390, 480, 452, 420]
        self.coordinator.data = snapshot(**{s.key: w for s, w in zip(DHW_TEMPERATURES, words)})
        for spec, raw in zip(DHW_TEMPERATURES, words):
            field = NibeRegisterNumber(self.coordinator, spec)
            self.assertEqual(field.native_value, raw / 10)
            with self.assertRaises(HomeAssistantError):
                await field.async_set_native_value(44.1)
            with self.assertRaises(HomeAssistantError):
                await self.coordinator.async_write_control_register(spec.address, 441)
        self.unit.read_holding_registers.assert_not_awaited()
        self.unit.write_register.assert_not_awaited()

    async def test_dhw_rejects_conflicts_missing_or_stale_neighbours(self):
        starts, stops = [450, 420, 390], [480, 450, 420]
        for address, raw in ((61, 460), (58, 480), (60, 420), (63, 430), (64, 471),
                             (62, 450), (62, 701), (59, 49), (59, 451)):
            self.unit.read_holding_registers.side_effect = [starts, stops]
            with self.assertRaises(HomeAssistantError):
                await self.coordinator.async_write_control_register(address, raw)
        for response in ([], [450, 420], [450, 65535, 390], TimeoutError(), [450, 420, 435]):
            self.unit.read_holding_registers.side_effect = [response, stops]
            with self.assertRaises(HomeAssistantError):
                await self.coordinator.async_write_control_register(64, 420)
        self.unit.write_register.assert_not_awaited()

    async def test_room_factor_configuration_and_readback(self):
        self.assertIn("room_factor", NUMBER_KEYS)
        field = NibeRegisterNumber(self.coordinator, REGISTERS_BY_KEY["room_factor"])
        self.assertEqual((field.native_min_value, field.native_max_value), (0, 6))
        self.assertEqual(field._attr_native_step, 0.1)
        self.assertEqual(field._attr_suggested_display_precision, 1)
        self.assertEqual(field._attr_entity_category, "config")
        for raw in (0, 15, 20, 37, 60):
            self.coordinator.data = snapshot(room_factor=raw, room_influence=0)
            self.assertEqual(field.native_value, raw / 10)
            self.assertTrue(field.editable)
            self.unit.reset_mock()
            self.unit.read_holding_registers.return_value = [raw]
            await field.async_set_native_value(raw / 10)
            self.assertEqual(self.unit.mock_calls, [
                call.write_register(210, raw), call.read_holding_registers(210, 1)
            ])
        self.unit.reset_mock()
        for value in (-0.1, 6.1, 1.05, True, float("nan")):
            with self.assertRaises(HomeAssistantError):
                await field.async_set_native_value(value)
        self.unit.write_register.assert_not_awaited()
        self.unit.read_holding_registers.return_value = [15]
        with self.assertRaises(HomeAssistantError):
            await field.async_set_native_value(2.1)
        self.unit.write_register.assert_awaited_once_with(210, 21)

    def test_compressor_size_is_rated_thermal_capacity(self):
        capacity = NibeRegisterSensor(self.coordinator, REGISTERS_BY_KEY["eb101_size"])
        self.assertEqual(capacity._attr_name, "Verdichterleistung Werksangabe")
        self.assertEqual(capacity._attr_native_unit_of_measurement, "kW")
        for code, expected in ((6, 6), (10, 10), (0, None), (21, None), (255, None)):
            self.coordinator.data = snapshot(eb101_size=code)
            self.assertEqual(capacity.native_value, expected)

    def test_ers_fault_uses_only_documented_first_unit_codes(self):
        fault = NibeErsFault(self.coordinator)
        reminder = NibeFilterAlarm(self.coordinator)
        for code in (113, 114, 115, 130, 270, 388):
            for a, b in ((code, 222), (222, code), (code, code)):
                self.coordinator.data = snapshot(alarm_number=a, alarm_number_general=b)
                self.assertIs(fault.is_on, True)
                self.assertEqual(fault.extra_state_attributes["ers_fault_codes"], [code])
                self.assertIs(reminder.is_on, 222 in (a, b))
        for code in (0, 221, 222, 389, 423, 434, 999):
            self.coordinator.data = snapshot(alarm_number=code, alarm_number_general=0)
            self.assertIs(fault.is_on, False)
        self.coordinator.data = snapshot(alarm_number=388, alarm_number_general=113)
        self.assertEqual(fault.extra_state_attributes["ers_fault_codes"], [113, 388])

    def test_ers_fault_partial_and_stale_data(self):
        fault = NibeErsFault(self.coordinator)
        self.coordinator.data = snapshot(alarm_number=65535, alarm_number_general=0)
        self.assertIsNone(fault.is_on)
        self.assertEqual(fault.icon, "mdi:help-circle-outline")
        self.coordinator.data = snapshot(alarm_number_general=270)
        self.assertTrue(fault.available)
        self.assertIs(fault.is_on, True)
        self.coordinator.last_update_success = False
        self.assertFalse(fault.available)
        self.assertIsNone(fault.is_on)
        self.assertEqual(fault.extra_state_attributes["ers_fault_codes"], [])

    def test_alarm_icons_follow_valid_live_readings(self):
        alarms = [
            NibeRegisterSensor(self.coordinator, REGISTERS_BY_KEY[key])
            for key in ("alarm_number", "alarm_number_general")
        ]
        reminder = NibeFilterAlarm(self.coordinator)
        clear = "mdi:alarm-light-outline"
        active = "mdi:alarm-light"
        missing = "mdi:help-circle-outline"
        for values, expected in (
            ({"alarm_number": 0, "alarm_number_general": 0}, [clear, clear, clear]),
            ({"alarm_number": 221, "alarm_number_general": 0}, [active, clear, clear]),
            ({"alarm_number": 0, "alarm_number_general": 222}, [clear, active, active]),
            ({"alarm_number": 222}, [active, missing, active]),
            ({"alarm_number": 0}, [clear, missing, missing]),
            ({"alarm_number": 65535, "alarm_number_general": 0}, [missing, clear, missing]),
            ({}, [missing, missing, missing]),
        ):
            self.coordinator.data = snapshot(**values)
            self.assertEqual([entity.icon for entity in (*alarms, reminder)], expected)
        self.coordinator.data = snapshot(alarm_number=0, alarm_number_general=0)
        self.coordinator.last_update_success = False
        self.assertTrue(all(entity.icon == missing for entity in (*alarms, reminder)))

    async def test_energy_dashboard_sensor_metadata_and_scaling(self):
        """Keep instantaneous power and meter readings selectable without diagnostics."""
        entry = self.coordinator.entry
        entry.options = {CONF_SHOW_DIAGNOSTICS: False}
        entry.runtime_data = SimpleNamespace(coordinator=self.coordinator)
        entities = []
        await sensor.async_setup_entry(None, entry, entities.extend)
        sensors = {e.spec.key: e for e in entities if isinstance(e, NibeRegisterSensor)}
        power = ("power", "measurement", "kW")
        energy = ("energy", "total_increasing", "kWh")
        for key, device, metadata, words, expected in (
            ("energy_power_total_now", DeviceKey.F2050, power, (128, 0), 1.28),
            ("energy_power_components_now", DeviceKey.VVM, power, (6, 0), 0.06),
            ("compressor_power_eb101", DeviceKey.F2050, power, (6,), 6),
            ("total_consumption", DeviceKey.F2050, energy, (28479, 0), 2847.9),
            ("total_production", DeviceKey.F2050, energy, (47811, 1), 11334.7),
        ):
            with self.subTest(key=key):
                entity = sensors[key]
                spec = entity.spec
                self.assertEqual(spec.device, device)
                self.assertIsNone(entity.entity_category)
                self.assertEqual(
                    (entity.device_class, entity.state_class, entity.native_unit_of_measurement),
                    metadata,
                )
                raw, value = decode_words(spec, words)
                reading = RegisterReading(spec, words, raw, value)
                self.coordinator.data = NibeSnapshot({key: reading}, datetime.now(timezone.utc))
                self.assertEqual(entity.native_value, expected)
        # Rated capacity is a specification, never a live measurement.
        self.assertIsNone(REGISTERS_BY_KEY["eb101_size"].state_class)

    async def test_default_icons_and_energy_direction(self):
        entry = self.coordinator.entry
        entry.runtime_data = SimpleNamespace(coordinator=self.coordinator)
        entities = []
        await sensor.async_setup_entry(None, entry, entities.extend)
        icons = {e._attr_name: e.icon for e in entities}
        self.assertTrue(all(icon and icon.startswith("mdi:") for icon in icons.values()))
        energy = {name: icon for name, icon in icons.items() if name.startswith("Energy log")}
        self.assertEqual(len(energy), 10)
        for name, icon in energy.items():
            expected = "mdi:heat-wave" if "produktion" in name.lower() else "mdi:lightning-bolt-outline"
            self.assertEqual(icon, expected, name)
        self.assertEqual(NibeVentilation(self.coordinator).icon, "mdi:fan")
        self.assertEqual(NibeRoomThermostat(self.coordinator).icon, "mdi:heating-coil")
        reset = NibeFilterResetButton(self.coordinator)
        self.assertEqual(reset.icon, "mdi:alarm-light-off-outline")
        self.coordinator.data = snapshot(alarm_number=0, alarm_number_general=0)
        self.assertEqual(reset.icon, "mdi:alarm-light-off-outline")
        for code in (0, 1, 2):
            self.coordinator.data = snapshot(defrost_raw=code)
            binary = NibeStateSensor(self.coordinator, "defrost_raw", (1, 2))
            self.assertEqual(binary.icon, "mdi:snowflake-melt")
            self.assertEqual(binary.is_on, code != 0)

    async def test_device_variants_and_diagnostic_visibility(self):
        for size, kind, expected in (
            (6, 21, "F2050-6, Luft-Wasser-Wärmepumpe"),
            (10, 21, "F2050-10, Luft-Wasser-Wärmepumpe"),
            (6, 99, "F2050-6"), (0, 0, "F2050"), (255, 255, "F2050"),
        ):
            self.coordinator.data = snapshot(eb101_type=kind, eb101_size=size)
            for show in (False, True):
                entry = self.coordinator.entry
                entry.options[CONF_SHOW_DIAGNOSTICS] = show
                entry.runtime_data = SimpleNamespace(coordinator=self.coordinator)
                entities = []
                await sensor.async_setup_entry(None, entry, entities.extend)
                keys = {e.spec.key for e in entities if hasattr(e, "spec")}
                self.assertNotIn("eb101_type", keys)
                self.assertNotIn("room_factor", keys)
                self.assertNotIn("gp6_status", REGISTERS_BY_KEY)
                self.assertIn("room_influence", keys)
                self.assertTrue({"eb101_size", "defrost_raw", "alarm_number_general",
                                 "compressor_runtime_dhw"}.issubset(keys))
                models = {
                    DeviceKey.VVM: ("NIBE VVM S320", "VVM S320, Inneneinheit Hydraulikmodul"),
                    DeviceKey.ERS: ("NIBE ERS10-400", "ERS10-400, Kontrollierte Wohnraumlüftung"),
                    DeviceKey.F2050: ("NIBE F2050", expected),
                }
                seen = set()
                for entity in entities:
                    info = entity._attr_device_info
                    self.assertEqual(info["manufacturer"], "Nibe Energy Systems")
                    for device, labels in models.items():
                        if ("nibe", f"test_{device.value}") in info["identifiers"]:
                            self.assertEqual((info["name"], info["model"]), labels)
                            seen.add(device)
                self.assertEqual(seen, set(models))
        self.coordinator.data = snapshot()
        self.assertEqual(NibeCurrentCopSensor(self.coordinator)._attr_device_info["model"], "F2050")

    def test_retire_obsolete_sensors_only_for_this_entry(self):
        registry = Mock()
        entries = [
            SimpleNamespace(platform="nibe", entity_id="sensor." + key, unique_id=key)
            for key in ("test_input_1452_eb101_type", "test_input_1453_eb101_size",
                        "test_input_2128_gp6_status", "test_holding_210_room_factor",
                        "other_input_1452_eb101_type", "test_holding_202_room_influence")
        ]
        entries.append(SimpleNamespace(platform="nibe", entity_id="number.room_factor",
                                       unique_id="test_holding_210_room_factor"))
        with patch("custom_components.nibe.er") as er:
            er.async_get.return_value = registry
            er.async_entries_for_config_entry.return_value = entries
            _remove_retired_entities(Mock(), self.coordinator.entry)
        self.assertEqual(registry.async_remove.call_args_list, [
            call("sensor.test_input_1452_eb101_type"), call("sensor.test_input_2128_gp6_status"),
            call("sensor.test_holding_210_room_factor"),
        ])

    def test_defrost_binary_and_details_verified(self):
        self.coordinator.data = snapshot(defrost_raw=2)
        binary = NibeStateSensor(self.coordinator, "defrost_raw", (1, 2))
        self.assertTrue(binary.is_on)
        self.assertEqual(binary.extra_state_attributes["verification_status"], "confirmed")
        self.assertEqual(REGISTERS_BY_KEY["defrost_raw"].verification, "confirmed")

    async def test_reset_idle_is_healthy_but_inert(self):
        button = NibeFilterResetButton(self.coordinator)
        self.assertTrue(button.extra_state_attributes["reset_allowed"])
        self.coordinator.data = snapshot(alarm_number=0, alarm_number_general=0)
        self.assertTrue(button.available)
        self.assertFalse(button.extra_state_attributes["reset_allowed"])
        await button.async_press()
        self.assertEqual(self.unit.mock_calls, [])
        self.coordinator.data = snapshot(alarm_number=222, alarm_number_general=221)
        self.assertFalse(button.extra_state_attributes["reset_allowed"])
        with self.assertRaises(HomeAssistantError):
            await button.async_press()
        self.coordinator.data = snapshot(alarm_number=0)
        self.assertFalse(button.available)
        self.unit.write_register.assert_not_awaited()

    def test_degree_minutes_round_half_away_from_zero(self):
        spec = REGISTERS_BY_KEY["degree_minutes"]
        entity = NibeRegisterSensor(self.coordinator, spec)
        for raw, expected in ((-1054, -105), (-1055, -106), (-5, -1), (5, 1), (1045, 105)):
            words = (raw & 0xFFFF, (raw >> 16) & 0xFFFF)
            code, value = decode_words(spec, words)
            self.coordinator.data = NibeSnapshot(
                {spec.key: RegisterReading(spec, words, code, value)}, datetime.now(timezone.utc)
            )
            self.assertEqual(entity.native_value, expected)
            self.assertEqual(entity.extra_state_attributes["scaled_value"], raw / 10)

    def test_dhw_hours_are_independent_and_unadjusted(self):
        spec = REGISTERS_BY_KEY["compressor_runtime_dhw"]
        self.assertEqual((spec.address, spec.width, spec.unit), (1493, 2, "h"))
        self.assertTrue(any(b.specs == (spec,) for b in READ_PLAN))
        self.assertEqual(decode_words(spec, (5, 1)), (65541, 65541))
        self.assertEqual(spec.state_class, "total_increasing")
        self.assertEqual(REGISTERS_BY_KEY["compressor_runtime"].state_class, "total_increasing")
        self.assertEqual(sensor.NibeCorrectedRuntimeSensor._attr_state_class, "total")

    def test_corrected_hours_keep_counters_separate(self):
        entry = self.coordinator.entry
        entry.options = {CONF_RUNTIME_OFFSET: 50}
        data = self.coordinator.data = snapshot()
        for key, hours in (("compressor_runtime", 300), ("compressor_runtime_dhw", 90)):
            spec = REGISTERS_BY_KEY[key]
            data.readings[key] = RegisterReading(spec, (hours, 0), hours, hours)
        total = sensor.NibeCorrectedRuntimeSensor(self.coordinator)
        dhw = sensor.NibeCorrectedRuntimeSensor(self.coordinator, dhw=True)
        self.assertNotEqual(total._attr_unique_id, dhw._attr_unique_id)
        self.assertEqual((total.native_value, dhw.native_value), (350, 90))
        entry.options[CONF_DHW_RUNTIME_OFFSET] = 15
        self.assertEqual((total.native_value, dhw.native_value), (350, 105))
        self.assertEqual(dhw.extra_state_attributes["source_registers"], [1493])
        self.assertEqual(data.readings["compressor_runtime_dhw"].raw_value, 90)
        self.assertEqual(_setup_options(entry), {})
        del data.readings["compressor_runtime_dhw"]
        self.assertFalse(dhw.available)
        self.assertEqual(total.native_value, 350)

    async def test_correct_counter_only_after_confirmation(self):
        entry = self.coordinator.entry

        class Options(NibeOptionsFlow):
            @property
            def config_entry(self):
                return entry

            def async_show_menu(self, **kwargs):
                return kwargs

            async_show_form = async_create_entry = async_show_menu

        flow = Options()
        menu = await flow.async_step_init()
        self.assertEqual(menu["menu_options"], ["settings", "runtime", "dhw_runtime"])
        for step, key in (("dhw_runtime", CONF_DHW_RUNTIME_OFFSET), ("runtime", CONF_RUNTIME_OFFSET)):
            entry.options = original = {
                CONF_RUNTIME_OFFSET: 30, CONF_DHW_RUNTIME_OFFSET: 10, CONF_SHOW_DIAGNOSTICS: True
            }
            start = getattr(flow, f"async_step_{step}")
            current = str(original[key])
            for bad in (-1, 0.1, True):
                self.assertEqual((await start({"hours": bad}))["errors"]["hours"], "invalid_hours")
            confirm = await start({"hours": 25})
            self.assertEqual(confirm["step_id"], f"confirm_{step}")
            self.assertEqual(confirm["description_placeholders"]["hours"], "25")
            cancel = await flow.async_step_cancel_runtime()
            self.assertEqual(cancel["step_id"], step)
            self.assertEqual(cancel["description_placeholders"]["current"], current)
            self.assertIsNone(flow._pending_hours)
            for value in (25, 25, 0):
                await start({"hours": value})
                result = await flow.async_step_apply_runtime()
                self.assertEqual(result["data"], {**original, key: value})
                entry.options = result["data"]
                self.assertIsNone(flow._pending_hours)

    async def test_bypass_and_filter_maintenance(self):
        field = NibeRegisterNumber(self.coordinator, REGISTERS_BY_KEY["ers_bypass_temperature"])
        alarm = NibeFilterAlarm(self.coordinator)
        self.assertTrue(alarm.extra_state_attributes["Wartung"])
        self.coordinator.data = snapshot(ers_bypass_temperature=4, alarm_number=221, alarm_number_general=0)
        self.assertFalse(alarm.extra_state_attributes["Wartung"])
        self.assertEqual(field.native_value, 4)
        for value in (1, 4.5, 11):
            with self.assertRaises(HomeAssistantError):
                await field.async_set_native_value(value)
        self.unit.read_holding_registers.return_value = [5]
        await field.async_set_native_value(5)
        self.unit.write_register.assert_awaited_once_with(1044, 5)

    def test_signed_spread_and_missing_source(self):
        sensor = NibeSpreadSensor(self.coordinator)
        self.coordinator.data = snapshot(bt2_supply=300, bt3_return=312)
        self.assertEqual(sensor.native_value, -1.2)
        self.coordinator.data = snapshot(bt2_supply=300)
        self.assertFalse(sensor.available)
        self.assertIsNone(sensor.native_value)

    def test_cop_idle_is_distinct_from_missing_power(self):
        sensor = NibeCurrentCopSensor(self.coordinator)
        self.assertFalse(sensor.available)
        self.assertEqual(sensor._attr_state_class, "measurement")
        for heat, power, expected in ((4, 1, 4.0), (0, 1, None), (0, 0, None)):
            self.coordinator.data = NibeSnapshot({
                key: RegisterReading(REGISTERS_BY_KEY[key], (), None, value)
                for key, value in (("compressor_power_eb101", heat), ("energy_power_total_now", power))
            }, datetime.now(timezone.utc))
            self.assertTrue(sensor.available)
            self.assertEqual(sensor.native_value, expected)
            self.assertEqual(sensor.extra_state_attributes["status_text"],
                             "aktiv" if expected else "inaktiv")

    def test_numeric_display_and_sparse_modes(self):
        for key, raw, expected in (
            ("alarm_number_general", 0, "nein"), ("alarm_number_general", 222, "222"),
            ("alarm_number", 0, "nein"), ("alarm_number", 221, "Niederdruckalarm (221)"),
            ("alarm_number", 303, "Alarm (303)"), ("room_influence", 1, "ja"),
            ("room_influence", 0, "nein"), ("room_influence", 2, None),
            ("defrost_raw", 0, "Inaktiv"),
            ("defrost_raw", 1, "Aktive Abtauung"), ("defrost_raw", 2, "Passive Abtauung"),
            ("defrost_raw", 3, None),
            ("hot_water_mode", 4, "Smart Control"), ("hot_water_mode", 3, None),
            ("compressor_status_raw", 20, "Standby"), ("compressor_status_raw", 40, "Abtauung"),
            ("compressor_status_raw", 60, "Heizbetrieb"), ("frost_protection", 1, "Aktiv"),
            ("flow_bf1", 106, 10.6), ("f2050_fan_speed_candidate_1968", 2, 20),
            ("extra_dhw_minutes", 59, "59 min"), ("extra_dhw_minutes", 0, "Inaktiv"),
            ("extra_dhw_minutes", 65535, "Inaktiv"),
        ):
            with self.subTest(key=key, raw=raw):
                self.coordinator.data = snapshot(**{key: raw})
                entity = NibeRegisterSensor(self.coordinator, REGISTERS_BY_KEY[key])
                self.assertEqual(entity.native_value, expected)

    def test_curve_shift_and_controller_target_are_independent(self):
        data = snapshot(heating_curve=9, heating_curve_offset=2, bt1_outdoor=0, supply_target=385)
        curve = HeatingCurve.from_snapshot(data)
        self.assertEqual(curve.supply(0, 2) - curve.supply(0, 0), 5)
        self.assertEqual(curve.target, 38.5)
        self.assertIn("38,5 °C", curve.svg().decode())
        custom = HeatingCurve(0, -2, 0, 24, 20, 40, (15, 15, 26, 32, 35, 40, 45))
        self.assertEqual(custom.supply(-5, -2), 24)
        self.assertEqual(custom.supply(-40, 0), 40)
        self.assertEqual(custom.supply(20, 0), 20)
        self.assertIsNone(HeatingCurve.from_snapshot(snapshot(heating_curve=0, heating_curve_offset=0)))
