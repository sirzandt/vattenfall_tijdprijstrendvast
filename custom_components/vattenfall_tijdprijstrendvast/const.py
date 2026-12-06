"""Constants for the Vattenfall TijdPrijs Trend Vast stroomtarieven integration."""

DOMAIN = "vattenfall_tijdprijstrendvast"

TARIFF_SEASONS = ["Lente / Zomer", "Herfst / Winter"]
TARIFF_TYPES = [
    "Normaal Zomer",
    "Laag Zomer",
    "Laagst Zomer",
    "Normaal Winter",
    "Laag Winter",
    "Lager Winter",
]
DEFAULT_NAME = "Vattenfall TijdPrijs Trend Vast stroomtarieven"

CONF_TARIFF_1_PRICE = "tariff_1_price"
CONF_TARIFF_2_PRICE = "tariff_2_price"
CONF_TARIFF_3_PRICE = "tariff_3_price"
CONF_TARIFF_4_PRICE = "tariff_4_price"
CONF_TARIFF_5_PRICE = "tariff_5_price"
CONF_TARIFF_6_PRICE = "tariff_6_price"

CONF_INPUT_LIST = "input_list"

CONF_INPUT_HOLIDAY = "input_holiday"

CURRENT_TARIFF_TYPE_SENSOR = "current_tariff_type"
ATTR_CURRENT_TARIFF_START_TIME = "current_tariff_start_time"
ATTR_CURRENT_TARIFF_TYPE = "current_tariff_type"
ATTR_CURRENT_TARIFF_PRICE = "current_tariff_price"
ATTR_CURRENT_PUBLIC_HOLIDAY = "current_public_holiday"
ATTR_NEXT_TARIFF_TYPE = "next_tariff_type"
ATTR_NEXT_TARIFF_START_TIME = "next_tariff_start_time"
ATTR_NEXT_TARIFF_END_TIME = "next_tariff_end_time"
ATTR_NEXT_TARIFF_PRICE = "next_tariff_price"

CURRENT_TARIFF_PRICE_SENSOR = "current_tariff_price"

TARIFF_CALENDAR_SENSOR = "tariff_calendar_sensor"

TARIFF_1_IMPORT_SENSOR = "tariff_1_import_sensor"
TARIFF_2_IMPORT_SENSOR = "tariff_2_import_sensor"
TARIFF_3_IMPORT_SENSOR = "tariff_3_import_sensor"
TARIFF_4_IMPORT_SENSOR = "tariff_4_import_sensor"
TARIFF_5_IMPORT_SENSOR = "tariff_5_import_sensor"
TARIFF_6_IMPORT_SENSOR = "tariff_6_import_sensor"
# TARIFF_EXPORT_SENSOR = "tariff_export_sensor"
