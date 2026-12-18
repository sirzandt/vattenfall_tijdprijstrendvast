"""Sensor for current tariff type."""

from datetime import datetime, timedelta
from typing import Any, override

from homeassistant.components.sensor import RestoreSensor, SensorDeviceClass
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from custom_components.vattenfall_tijdprijstrendvast.const import (
    ATTR_CURRENT_PUBLIC_HOLIDAY,
    ATTR_CURRENT_TARIFF_PRICE,
    ATTR_CURRENT_TARIFF_START_TIME,
    ATTR_CURRENT_TARIFF_TYPE,
    ATTR_NEXT_TARIFF_END_TIME,
    ATTR_NEXT_TARIFF_PRICE,
    ATTR_NEXT_TARIFF_START_TIME,
    ATTR_NEXT_TARIFF_TYPE,
    CURRENT_TARIFF_TYPE_SENSOR,
    TARIFF_TYPES,
)
from custom_components.vattenfall_tijdprijstrendvast.tariffs import TariffManager


class CurrentTariffTypeSensor(RestoreSensor):
    """Representation of a Sensor."""

    def __init__(self, config_entry) -> None:
        """Initialize the sensor."""
        super().__init__()
        # Copy data from config_entry
        self.config = config_entry.data.copy()
        self.config.update(
            {attr: value for attr, value in config_entry.options.items() if value}
        )
        self._attr_name = "Current Tariff"
        self._attr_device_class = SensorDeviceClass.ENUM
        self._attr_options = list(TARIFF_TYPES)
        self._attr_native_value = None
        self._attr_unique_id = f"{config_entry.entry_id}_{CURRENT_TARIFF_TYPE_SENSOR}"
        # Local variables
        self.tariff_manager = TariffManager(self.config)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes."""
        current_tariff = self.current_tariff
        next_tariff = self.next_tariff
        if current_tariff is None or next_tariff is None:
            return {}
        return {
            ATTR_CURRENT_TARIFF_START_TIME: current_tariff.start_time,
            ATTR_CURRENT_TARIFF_TYPE: current_tariff.tariff_type,
            ATTR_CURRENT_TARIFF_PRICE: current_tariff.tariff_price,
            ATTR_CURRENT_PUBLIC_HOLIDAY: current_tariff.is_public_holiday,
            ATTR_NEXT_TARIFF_START_TIME: next_tariff.start_time,
            ATTR_NEXT_TARIFF_END_TIME: next_tariff.end_time,
            ATTR_NEXT_TARIFF_TYPE: next_tariff.tariff_type,
            ATTR_NEXT_TARIFF_PRICE: next_tariff.tariff_price,
        }

    @override
    async def async_added_to_hass(self) -> None:
        """Call when entity about to be added to hass."""
        stored_data = await self.async_get_last_sensor_data()
        if stored_data is not None:
            self._attr_native_value = stored_data.native_value
            self._update_entity_state(dt_util.now())
        self.async_on_remove(
            async_track_time_change(
                self.hass, self.update_current_type, second=[0], minute=[0]
            )
        )

    @callback
    def update_current_type(self, now: datetime) -> None:
        """Update the sensor state, by selecting the current type for this hour."""
        self._update_entity_state(now)
        self.async_write_ha_state()

    def _update_entity_state(self, now: datetime | None = None) -> None:
        tomorrow = now + timedelta(days=1)
        tariffs = self.tariff_manager.get_tariffs_for_timeframe(now, tomorrow)
        if tariffs.length > 0:
            self.current_tariff = tariffs[0]
        else:
            self.current_tariff = None
        if tariffs.length > 1:
            self.next_tariff = tariffs[1]
        else:
            self.next_tariff = None
        self._attr_native_value = self.current_tariff.tariff_type
