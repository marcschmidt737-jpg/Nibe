"""Regression tests for the NIBE controls. Run in a Home Assistant environment."""

import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, call

from homeassistant.components.climate import HVACMode
from homeassistant.exceptions import HomeAssistantError

from custom_components.nibe.climate import NibeRoomThermostat, NibeVentilation
from custom_components.nibe.coordinator import NibeCoordinator, NibeSnapshot
from custom_components.nibe.image import HeatingCurve
from custom_components.nibe.modbus import RegisterReading, decode_words
from custom_components.nibe.number import NibeRegisterNumber
from custom_components.nibe.registers import REGISTERS_BY_KEY
from custom_components.nibe.sensor import NibeRegisterSensor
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
            self.coordinator.data = snapshot(ventilation_mode=code, ers_exhaust_air=218)
            self.assertEqual(ventilation.fan_mode, label)
            self.assertEqual(ventilation.native_current_temperature, 21.8)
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
        self.unit.read_holding_registers.side_effect = [[1], [215], [0]]
        await thermostat.async_turn_on()
        self.coordinator.data = snapshot(room_sensor_1_1=214, room_target=210, room_influence=1)
        self.assertEqual(thermostat.hvac_mode, HVACMode.HEAT)
        self.assertEqual(thermostat.native_target_temperature, 21)
        await thermostat.async_set_temperature(temperature=21.5)
        await thermostat.async_set_hvac_mode(HVACMode.AUTO)
        self.assertEqual(self.unit.write_register.await_args_list, [
            call(202, 1), call(206, 215), call(202, 0),
        ])
        self.assertNotIn(HVACMode.OFF, thermostat._attr_hvac_modes)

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
        for address, raw in ((181, 0), (237, 1), (2743, 1), (210, 10), (206, 301), (202, 2)):
            with self.assertRaises(HomeAssistantError):
                await self.coordinator.async_write_control_register(address, raw)
        self.unit.write_register.assert_not_awaited()

    async def test_failed_setpoint_readback_prevents_activation(self):
        thermostat = NibeRoomThermostat(self.coordinator)
        self.coordinator.data = snapshot(room_sensor_1_1=201, room_target=210, room_influence=0)
        self.unit.read_holding_registers.return_value = [210]
        with self.assertRaises(HomeAssistantError):
            await thermostat.async_set_temperature(temperature=22, hvac_mode=HVACMode.HEAT)
        self.unit.write_register.assert_awaited_once_with(206, 220)

    def test_numeric_display_and_sparse_modes(self):
        for key, raw, expected in (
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
