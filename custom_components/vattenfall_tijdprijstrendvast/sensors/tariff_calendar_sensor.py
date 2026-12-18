"""Calendar sensor for Vattenfall tariffs."""

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.util import dt as dt_util

from custom_components.vattenfall_tijdprijstrendvast.tariffs import TariffManager


class CalendarTariffsSensor(CalendarEntity):
    """Representation of a Sensor."""

    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, config_entry, calendar_id: str) -> None:
        """Initialize the sensor."""
        super().__init__()
        # Copy data from config_entry
        self.config = config_entry.data.copy()
        self.config.update(
            {attr: value for attr, value in config_entry.options.items() if value}
        )
        self._attr_unique_id = f"{config_entry.entry_id}_{calendar_id}"
        # Local variables
        self._event: CalendarEvent | None = None
        self.tariff_manager = TariffManager(self.config)

    @property
    def event(self) -> CalendarEvent | None:
        """Return the current event."""
        return self._event

    async def async_update(self) -> None:
        """Update the sensor."""
        today = dt_util.now()
        current_tariff = self.tariff_manager.get_tariffs_for_timeframe(today, today)[0]
        self._event = CalendarEvent(
            start=current_tariff.start_time,
            end=current_tariff.end_time,
            summary=f"Current Tariff: {current_tariff.tariff_type}",
            description=f"Price: {current_tariff.tariff_price} EUR/kWh",
        )

    async def async_get_events(self, hass, start_date, end_date):
        """Return the events for the calendar."""
        events = []
        for tariff in self.tariff_manager.get_tariffs_for_timeframe(start_date, end_date):
            events.append(
                CalendarEvent(
                    start=tariff.start_time,
                    end=tariff.end_time,
                    summary=f"Current Tariff: {tariff.tariff_type}",
                    description=f"Price: {tariff.tariff_price} EUR/kWh",
                )
            )
        return events
