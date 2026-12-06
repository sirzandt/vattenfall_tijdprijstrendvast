"""Sensor for current tariff type."""

from typing import override

from homeassistant.components.sensor import (
    RestoreSensor,
    SensorDeviceClass,
    callback,
)
from homeassistant.const import UnitOfEnergy
from homeassistant.core import State
from homeassistant.helpers.event import (
    Event,
    EventStateChangedData,
    async_track_state_change_event,
)

from config.custom_components.vattenfall_tijdprijstrendvast.const import (
    CONF_INPUT_LIST,
)


class TariffImportSensor(RestoreSensor):
    """Representation of a Sensor."""

    def __init__(
        self, sensor_name, active_tariff, config_entry, current_tariff_sensor_entity_id
    ) -> None:
        """Initialize the sensor."""
        super().__init__()
        self._attr_name = sensor_name
        self._attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
        self._attr_device_class = SensorDeviceClass.ENERGY
        self._attr_native_value = None
        self._attr_unique_id = f"{config_entry.entry_id}_{sensor_name}"
        self.config = config_entry.data.copy()
        self.config.update(
            {attr: value for attr, value in config_entry.options.items() if value}
        )
        self.active_tariff = active_tariff
        self.current_tariff_sensor_entity_id = current_tariff_sensor_entity_id
        self.current_active_tariff = None

    @override
    async def async_added_to_hass(self) -> None:
        """Call when entity about to be added to hass."""
        await super().async_added_to_hass()
        self.async_on_remove(
            async_track_state_change_event(
                self.hass,
                self.current_tariff_sensor_entity_id,
                self._track_current_tariff_sensor_state_change,
            )
        )
        # also a sensor for tracking the current tariff type, so we can update the import sensor when the tariff changes
        for input_sensor in self.config[CONF_INPUT_LIST]:
            self.async_on_remove(
                async_track_state_change_event(
                    self.hass,
                    input_sensor,
                    self._track_input_sensor_state_change,
                )
            )

    def _update_entity_state(
        self, old_state: State | None, new_state: State | None
    ) -> None:
        """Update the entity state based on the input sensor delta."""
        if old_state is None or new_state is None:
            return

        current_tariff_state = self.hass.states.get(
            self.current_tariff_sensor_entity_id
        )
        if current_tariff_state is not None:
            self.current_active_tariff = current_tariff_state.state

        try:
            diff = float(new_state.state) - float(old_state.state)
        except TypeError, ValueError:
            return

        if self.active_tariff == self.current_active_tariff:
            self._attr_native_value = (self._attr_native_value or 0) + diff

    @callback
    def _track_input_sensor_state_change(
        self, event: Event[EventStateChangedData]
    ) -> None:
        """Handle sensor state changes."""
        if event.data["old_state"] is None:
            return
        if event.data["new_state"] is None:
            return

        self._update_entity_state(event.data["old_state"], event.data["new_state"])
        self.async_write_ha_state()

    @callback
    def _track_current_tariff_sensor_state_change(
        self, event: Event[EventStateChangedData]
    ) -> None:
        """Handle current tariff sensor state changes."""
        if event.data["new_state"] is None:
            return

        self.current_active_tariff = event.data["new_state"].state
        self.async_write_ha_state()
