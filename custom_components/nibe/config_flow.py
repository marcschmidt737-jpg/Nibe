"""Config and options flows for the NIBE integration."""

from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components.modbus import async_get_temporary_unit
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.exceptions import HomeAssistantError
from modbus_connection import ModbusError, ModbusTcpParams

from .const import (
    CONF_ENABLE_VERIFIED_CONTROLS,
    CONF_ERS_WRITES,
    CONF_SHOW_DIAGNOSTICS,
    CONF_UNIT_ID,
    CONF_VVM_WRITES,
    CONF_WORD_ORDER,
    DEFAULT_OPTIONS,
    DEFAULT_PORT,
    DEFAULT_UNIT_ID,
    DOMAIN,
)


async def _validate_connection(
    hass: HomeAssistant, host: str, port: int, unit_id: int
) -> None:
    """Perform a read-only test against input register 1 (BT1)."""
    params = ModbusTcpParams(host=host, port=port)
    async with async_get_temporary_unit(hass, params, unit_id) as unit:
        result = await unit.read_input_registers(1, 1)
        if len(result) != 1:
            raise HomeAssistantError("NIBE returned no value for input register 1")


class NibeConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up one NIBE Modbus TCP endpoint."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, object] | None = None
    ) -> FlowResult:
        """Collect connection parameters and validate by reading only."""
        errors: dict[str, str] = {}
        if user_input is not None:
            host = str(user_input[CONF_HOST]).strip()
            port = int(user_input[CONF_PORT])
            unit_id = int(user_input[CONF_UNIT_ID])
            try:
                await _validate_connection(self.hass, host, port, unit_id)
            except (ModbusError, OSError, TimeoutError, HomeAssistantError):
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(f"{host.lower()}-{port}-{unit_id}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"NIBE ({host})",
                    data={
                        CONF_HOST: host,
                        CONF_PORT: port,
                        CONF_UNIT_ID: unit_id,
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT, default=DEFAULT_PORT): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=65535)
                ),
                vol.Required(CONF_UNIT_ID, default=DEFAULT_UNIT_ID): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=247)
                ),
            }
        )
        return self.async_show_form(
            step_id="user", data_schema=schema, errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> NibeOptionsFlow:
        """Return the NIBE options flow."""
        return NibeOptionsFlow()


class NibeOptionsFlow(config_entries.OptionsFlow):
    """Configure diagnostics, per-device write access and 32-bit word order."""

    async def async_step_init(
        self, user_input: dict[str, object] | None = None
    ) -> FlowResult:
        """Save local display and decoding options."""
        if user_input is not None:
            # Keep the local runtime correction when editing the device flags.
            options = {**self.config_entry.options, **user_input}
            options.pop(CONF_ENABLE_VERIFIED_CONTROLS, None)
            return self.async_create_entry(title="", data=options)

        current = {**DEFAULT_OPTIONS, **self.config_entry.options}
        legacy = current.get(CONF_ENABLE_VERIFIED_CONTROLS, False)
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SHOW_DIAGNOSTICS,
                    default=current[CONF_SHOW_DIAGNOSTICS],
                ): bool,
                vol.Required(
                    CONF_VVM_WRITES, default=current.get(CONF_VVM_WRITES, legacy),
                ): bool,
                vol.Required(
                    CONF_ERS_WRITES, default=current.get(CONF_ERS_WRITES, legacy),
                ): bool,
                vol.Required(
                    CONF_WORD_ORDER,
                    default=current[CONF_WORD_ORDER],
                ): vol.In(["big", "little"]),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
