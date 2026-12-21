"""Select local data sources without requesting supplier credentials."""

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig

from . import DOMAIN


class VirtualBatteryFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        errors = {}
        if user_input is not None:
            source = self.hass.states.get(user_input["meter"])
            if (
                not source
                or source.attributes.get("is_export")
                or "charges" not in source.attributes
            ):
                errors["meter"] = "invalid_meter"
            elif len(set(user_input.values())) != len(user_input):
                errors["base"] = "duplicate_source"
            else:
                return self.async_create_entry(title="Virtual Battery", data=user_input)
        return self.async_show_form(
            step_id="user",
            errors=errors,
            data_schema=vol.Schema(
                {
                    vol.Required("meter"): EntitySelector(
                        EntitySelectorConfig(domain="sensor")
                    ),
                    vol.Optional("ev"): EntitySelector(
                        EntitySelectorConfig(domain=["input_text", "sensor"])
                    ),
                    vol.Optional("free"): EntitySelector(
                        EntitySelectorConfig(domain=["event", "sensor"])
                    ),
                }
            ),
        )
