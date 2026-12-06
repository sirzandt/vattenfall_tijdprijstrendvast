"""Config flow for the Vattenfall TijdPrijs Trend Vast stroomtarieven integration."""

import logging
from typing import Any

import voluptuous as vol

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig

from .const import (
    CONF_INPUT_HOLIDAY,
    CONF_INPUT_LIST,
    CONF_TARIFF_1_PRICE,
    CONF_TARIFF_2_PRICE,
    CONF_TARIFF_3_PRICE,
    CONF_TARIFF_4_PRICE,
    CONF_TARIFF_5_PRICE,
    CONF_TARIFF_6_PRICE,
    DEFAULT_NAME,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_NAME, default=DEFAULT_NAME): str,
        vol.Required(CONF_INPUT_LIST): EntitySelector(
            EntitySelectorConfig(device_class=SensorDeviceClass.ENERGY, multiple=True)
        ),
        vol.Required(CONF_TARIFF_1_PRICE): vol.Coerce(float),
        vol.Required(CONF_TARIFF_2_PRICE): vol.Coerce(float),
        vol.Required(CONF_TARIFF_3_PRICE): vol.Coerce(float),
        vol.Required(CONF_TARIFF_4_PRICE): vol.Coerce(float),
        vol.Required(CONF_TARIFF_5_PRICE): vol.Coerce(float),
        vol.Required(CONF_TARIFF_6_PRICE): vol.Coerce(float),
        vol.Required(CONF_INPUT_HOLIDAY): EntitySelector(
            EntitySelectorConfig(domain="calendar", multiple=False)
        ),
    }
)


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate the user input allows us to connect.

    Data has the keys from STEP_USER_DATA_SCHEMA with values provided by the user.
    """
    if not len(data[CONF_INPUT_LIST]) > 0:
        raise CannotConnect
    return {"title": data.get(CONF_NAME, DEFAULT_NAME)}


class VattenfallTijdPrijsTrendVastConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Vattenfall TijdPrijs Trend Vast stroomtarieven."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except Exception:
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(title=info["title"], data=user_input)

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors
        )


class CannotConnect(Exception):
    """Error to indicate we cannot connect."""


class InvalidAuth(Exception):
    """Error to indicate there is invalid auth."""
