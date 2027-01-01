"""Config and options flows for the NIBE integration."""

from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components.modbus import async_get_temporary_unit
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.selector import NumberSelector, NumberSelectorConfig, NumberSelectorMode
from modbus_connection import ModbusError, ModbusTcpParams

from .const import (
    CONF_ENABLE_VERIFIED_CONTROLS,
    CONF_ERS_WRITES,
    CONF_DHW_RUNTIME_OFFSET,
    CONF_RUNTIME_OFFSET,
    CONF_SHOW_DIAGNOSTICS,
    CONF_UNIT_ID,
    CONF_VVM_WRITES,
    CONF_WORD_ORDER,
    DEFAULT_OPTIONS,
    DEFAULT_PORT,
    DEFAULT_UNIT_ID,
    DOMAIN,
    MAX_RUNTIME_OFFSET,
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
    """Keep calibration separate from connection and permission settings."""

    _pending_hours: int | None = None
    _dhw: bool = False

    async def async_step_init(self, user_input: dict | None = None) -> FlowResult:
        """Choose an independent options workflow."""
        return self.async_show_menu(
            step_id="init", menu_options=["settings", "runtime", "dhw_runtime"]
        )

    async def async_step_settings(self, user_input: dict | None = None) -> FlowResult:
        """Change diagnostics and word order, dropping legacy permission flags."""
        if user_input is not None:
            options = {**self.config_entry.options, **user_input}
            options.pop(CONF_ENABLE_VERIFIED_CONTROLS, None)
            options.pop(CONF_ERS_WRITES, None)
            options.pop(CONF_VVM_WRITES, None)
            return self.async_create_entry(title="", data=options)

        current = {**DEFAULT_OPTIONS, **self.config_entry.options}
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SHOW_DIAGNOSTICS, default=current[CONF_SHOW_DIAGNOSTICS]
                ): bool,
                vol.Required(
                    CONF_WORD_ORDER, default=current[CONF_WORD_ORDER]
                ): vol.In(["big", "little"]),
            }
        )
        return self.async_show_form(step_id="settings", data_schema=schema)

    async def async_step_runtime(self, user_input: dict | None = None) -> FlowResult:
        return await self._async_runtime_form(user_input, dhw=False)

    async def async_step_dhw_runtime(self, user_input: dict | None = None) -> FlowResult:
        return await self._async_runtime_form(user_input, dhw=True)

    @property
    def _offset_key(self) -> str:
        return CONF_DHW_RUNTIME_OFFSET if self._dhw else CONF_RUNTIME_OFFSET

    async def _async_runtime_form(self, user_input: dict | None, *, dhw: bool) -> FlowResult:
        """Choose the counter explicitly and never prefill the stored adjustment."""
        self._dhw = dhw
        self._pending_hours = None
        errors = {}
        if user_input is not None:
            hours = user_input.get("hours")
            if type(hours) in (float, int) and 0 <= hours <= MAX_RUNTIME_OFFSET and int(hours) == hours:
                self._pending_hours = int(hours)
                return await self.async_step_confirm_runtime()
            errors["hours"] = "invalid_hours"

        return self.async_show_form(
            step_id="dhw_runtime" if dhw else "runtime",
            data_schema=vol.Schema({
                vol.Required("hours"): NumberSelector(
                    NumberSelectorConfig(
                        min=0, max=MAX_RUNTIME_OFFSET, step=1,
                        mode=NumberSelectorMode.BOX, unit_of_measurement="h",
                    )
                )
            }),
            description_placeholders={
                "current": str(self.config_entry.options.get(self._offset_key, 0))
            },
            errors=errors,
            last_step=False,
        )

    async def async_step_confirm_runtime(self, user_input: dict | None = None) -> FlowResult:
        """Show the exact hours before updating local options."""
        if self._pending_hours is None:
            return await self._async_runtime_form(None, dhw=self._dhw)
        return self.async_show_menu(
            step_id="confirm_dhw_runtime" if self._dhw else "confirm_runtime",
            description_placeholders={"hours": str(self._pending_hours)},
            menu_options=["apply_runtime", "cancel_runtime"],
        )

    async def async_step_confirm_dhw_runtime(self, user_input: dict | None = None) -> FlowResult:
        """Render the confirmation again if Home Assistant resumes the flow."""
        return await self.async_step_confirm_runtime(user_input)

    async def async_step_apply_runtime(self, user_input: dict | None = None) -> FlowResult:
        """Replace the stored offset only after explicit confirmation."""
        hours, self._pending_hours = self._pending_hours, None
        if hours is None:
            return await self._async_runtime_form(None, dhw=self._dhw)
        return self.async_create_entry(
            title="", data={**self.config_entry.options, self._offset_key: hours}
        )

    async def async_step_cancel_runtime(self, user_input: dict | None = None) -> FlowResult:
        """Discard the draft without changing any option."""
        self._pending_hours = None
        return await self._async_runtime_form(None, dhw=self._dhw)
