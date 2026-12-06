"""Calendar platform for Vattenfall time-of-use pricing data."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .sensors.tariff_calendar_sensor import CalendarTariffsSensor


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the calendar platform for a config entry."""
    async_add_entities(
        [
            CalendarTariffsSensor(
                config_entry,
                config_entry.entry_id,
            )
        ],
        True,
    )
