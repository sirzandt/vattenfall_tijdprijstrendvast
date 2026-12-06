"""Platform for sensor integration."""

from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import TARIFF_TYPES
from .sensors.current_tariff_type_sensor import CurrentTariffTypeSensor
from .sensors.tariff_import_sensor import TariffImportSensor


async def async_setup_entry(
    _hass: HomeAssistant,
    config_entry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    current_tariff_type_sensor = CurrentTariffTypeSensor(config_entry)
    async_add_entities(
        [
            current_tariff_type_sensor,
        ]
    )
    # today_tariffs_sensor = TodayTariffsSensor()
    tariff_import_sensor_1 = TariffImportSensor(
        "Import Tariff 1",
        TARIFF_TYPES[0],
        config_entry,
        current_tariff_type_sensor.entity_id,
    )
    tariff_import_sensor_2 = TariffImportSensor(
        "Import Tariff 2",
        TARIFF_TYPES[1],
        config_entry,
        current_tariff_type_sensor.entity_id,
    )
    tariff_import_sensor_3 = TariffImportSensor(
        "Import Tariff 3",
        TARIFF_TYPES[2],
        config_entry,
        current_tariff_type_sensor.entity_id,
    )
    tariff_import_sensor_4 = TariffImportSensor(
        "Import Tariff 4",
        TARIFF_TYPES[3],
        config_entry,
        current_tariff_type_sensor.entity_id,
    )
    tariff_import_sensor_5 = TariffImportSensor(
        "Import Tariff 5",
        TARIFF_TYPES[4],
        config_entry,
        current_tariff_type_sensor.entity_id,
    )
    tariff_import_sensor_6 = TariffImportSensor(
        "Import Tariff 6",
        TARIFF_TYPES[5],
        config_entry,
        current_tariff_type_sensor.entity_id,
    )
    async_add_entities(
        [
            # today_tariffs_sensor,
            tariff_import_sensor_1,
            tariff_import_sensor_2,
            tariff_import_sensor_3,
            tariff_import_sensor_4,
            tariff_import_sensor_5,
            tariff_import_sensor_6,
        ]
    )
