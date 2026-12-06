"""The Vattenfall TijdPrijs Trend Vast stroomtarieven integration."""

import asyncio
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME, Platform
from homeassistant.core import HomeAssistant

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.CALENDAR]

type VattenfallTijdPrijsTrendVastConfigEntry = ConfigEntry[
    VattenfallTijdPrijsTrendVastConfigData
]


class VattenfallTijdPrijsTrendVastConfigData:
    """Config Data for Vattenfall TijdPrijs Trend Vast stroomtarieven."""

    listen_task: asyncio.Task


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Vattenfall TijdPrijs Trend Vast stroomtarieven from a config entry."""

    _LOGGER.info("Setting up Vattenfall TijdPrijs Trend Vast stroomtarieven")

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = entry

    _LOGGER.debug("Setup %s.%s", DOMAIN, entry.data[CONF_NAME])

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
