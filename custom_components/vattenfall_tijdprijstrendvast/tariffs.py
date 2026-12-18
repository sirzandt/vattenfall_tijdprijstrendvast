"""Tariffs for Vattenfall Tijdprijstrendvast."""

from datetime import date, time

import holidays

from homeassistant.components.sensor import datetime, timedelta

from .const import (
    CONF_TARIFF_1_PRICE,
    CONF_TARIFF_2_PRICE,
    CONF_TARIFF_3_PRICE,
    CONF_TARIFF_4_PRICE,
    CONF_TARIFF_5_PRICE,
    CONF_TARIFF_6_PRICE,
    TARIFF_SEASONS,
    TARIFF_TYPES,
)


class Tariff:
    """Class representing a tariff."""

    def __init__(
        self,
        start_time: datetime,
        end_time: datetime,
        tariff_type: str,
        is_public_holiday: bool,
        tariff_price: float,
    ) -> None:
        """Initialize a tariff entry."""
        self.start_time = start_time
        self.end_time = end_time
        self.tariff_type = tariff_type
        self.is_public_holiday = is_public_holiday
        self.tariff_price = tariff_price

class TariffEntry:
    """Class representing a tariff entry."""

    def __init__(
        self,
        start_time: time,
        end_time: time,
        tariff_type: str,
        is_public_holiday: bool,
        tariff_price: float,
    ) -> None:
        """Initialize a tariff entry."""
        self.start_time = start_time
        self.end_time = end_time
        self.tariff_type = tariff_type
        self.is_public_holiday = is_public_holiday
        self.tariff_price = tariff_price

class TariffTemplate:
    """Class representing a tariff template."""

    def __init__(
        self,
        tariff_type: str,
        tariff_price_name: str,
        is_public_holiday: bool,
        time_frames: list[str, str],
    ) -> None:
        """Initialize a tariff template entry."""
        self.time_frames = time_frames
        self.tariff_type = tariff_type
        self.tariff_price_name = tariff_price_name  # This should be a string that corresponds to a price in the config
        self.is_public_holiday = is_public_holiday
        self.time_frames = (
            time_frames  # List of tuples with start and end times in "HH:MM" format
        )


class TariffTemplateManager:
    """Class to manage tariff templates."""

    def __init__(self) -> None:
        """Initialize the tariff template manager with a configuration."""
        self.public_holidays = holidays.country_holidays("NL")

    def get_today_tariff_templates(self, now: datetime) -> list[TariffTemplate]:
        """Return the tariff templates for today based on the time and configuration."""
        # This method should return a list of TariffTemplate objects based on the current date and whether it's a public holiday.
        # The implementation would depend on how the templates are defined in the configuration.
        is_public_holiday = now in self.public_holidays
        if self.get_season(now) == TARIFF_SEASONS[0]:
            if now.isoweekday() in [6, 7] or is_public_holiday:
                # Weekend or public holiday tariffs for summer lowest price
                return [
                    TariffTemplate(
                        TARIFF_TYPES[0],
                        CONF_TARIFF_1_PRICE,
                        is_public_holiday,
                        [("00:00", "12:00"), ("16:00", "00:00")],
                    ),
                    TariffTemplate(
                        TARIFF_TYPES[2],
                        CONF_TARIFF_3_PRICE,
                        is_public_holiday,
                        [("12:00", "16:00")],
                    ),
                ]
            # Summer tariff templates
            return [
                TariffTemplate(
                    TARIFF_TYPES[0],
                    CONF_TARIFF_1_PRICE,
                    is_public_holiday,
                    [("00:00", "12:00"), ("16:00", "00:00")],
                ),
                TariffTemplate(
                    TARIFF_TYPES[1],
                    CONF_TARIFF_2_PRICE,
                    is_public_holiday,
                    [("12:00", "16:00")],
                ),
            ]
        # Winter tariff templates
        return [
            TariffTemplate(
                TARIFF_TYPES[3],
                CONF_TARIFF_4_PRICE,
                is_public_holiday,
                [("06:00", "12:00"), ("16:00", "01:00")],
            ),
            TariffTemplate(
                TARIFF_TYPES[4],
                CONF_TARIFF_5_PRICE,
                is_public_holiday,
                [("12:00", "16:00")],
            ),
            TariffTemplate(
                TARIFF_TYPES[5],
                CONF_TARIFF_6_PRICE,
                is_public_holiday,
                [("01:00", "06:00")],
            ),
        ]

    def get_season(self, now: datetime) -> str:
        """Return the current season based on the month."""
        if now.month in [4, 5, 6, 7, 8, 9]:
            return TARIFF_SEASONS[0]
        return TARIFF_SEASONS[1]

    def get_todays_tariff_entries(self, now: datetime, config: dict) -> list[TariffEntry]:
        """Return the tariff entries for today based on the time and configuration."""
        tariff_templates = self.get_today_tariff_templates(now)
        tariff_entries = []
        current_template = None
        block_start = None

        for hour in range(24):
            current_time = time(hour=hour, minute=0, second=0, microsecond=0)
            matching_template = None

            for template in tariff_templates:
                for start_time_str, end_time_str in template.time_frames:
                    start_time = datetime.strptime(start_time_str, "%H:%M").time()
                    end_time = datetime.strptime(end_time_str, "%H:%M").time()

                    if start_time <= end_time:
                        matches = start_time <= current_time < end_time
                    else:
                        matches = current_time >= start_time or current_time < end_time

                    if matches:
                        matching_template = template
                        break

                if matching_template is not None:
                    break

            if matching_template is None:
                continue

            if current_template is None:
                current_template = matching_template
                block_start = current_time
            elif matching_template is not current_template:
                tariff_entries.append(
                    TariffEntry(
                        start_time=block_start,
                        end_time=current_time,
                        tariff_type=current_template.tariff_type,
                        is_public_holiday=current_template.is_public_holiday,
                        tariff_price=config.get(current_template.tariff_price_name, 0.0),
                    )
                )
                current_template = matching_template
                block_start = current_time

        if current_template is not None and block_start is not None:
            tariff_entries.append(
                TariffEntry(
                    start_time=block_start,
                    end_time=time(hour=0, minute=0, second=0, microsecond=0),
                    tariff_type=current_template.tariff_type,
                    is_public_holiday=current_template.is_public_holiday,
                    tariff_price=config.get(current_template.tariff_price_name, 0.0),
                )
            )

        return tariff_entries


# Backwards-compatible alias for the original misspelled class name.
TarrifTemplateManager = TariffTemplateManager


class TariffManager:
    """Class to manage tariffs."""

    config: dict

    def __init__(self, config: dict) -> None:
        """Initialize the tariff manager with a configuration."""
        self.config = config
        self.tariff_template_manager = TariffTemplateManager()

    def get_today_tariffs(self, now: datetime) -> list[Tariff]:
        """Return the tariffs for today based on the time and configuration."""
        # get list of tariff templates for today
        # tariff_templates = self.tariff_template_manager.get_today_tariff_templates(now)

    def _convert_time_frame_to_datetime(
        self, time_frame: tuple[str, str], now: datetime
    ) -> tuple[datetime, datetime]:
        """Convert a time frame (start_time, end_time) to datetime objects based on the current date."""
        start_time_str, end_time_str = time_frame
        start_time = datetime.strptime(start_time_str, "%H:%M").time()
        end_time = datetime.strptime(end_time_str, "%H:%M").time()
        start_datetime = now.replace(
            hour=start_time.hour, minute=start_time.minute, second=0, microsecond=0
        )
        end_datetime = now.replace(
            hour=end_time.hour, minute=end_time.minute, second=0, microsecond=0
        )
        if end_datetime <= start_datetime:
            # Across midnight
            if now > end_datetime:
                # If now is after the end time, it means the end time is on the next day
                end_datetime += timedelta(days=1)
            elif now < start_datetime:
                # If now is before the start time, it means the start time is on the previous day
                start_datetime -= timedelta(days=1)
        return start_datetime, end_datetime

    # def get_current_tariff(self, now: datetime) -> Tariff | None:
    #     """Return the current tariff based on the time and configuration."""
    #     tariff_templates = self.tariff_template_manager.get_today_tariff_templates(now)
    #     for template in tariff_templates:
    #         for time_frame in template.time_frames:
    #             start_time, end_time = self._convert_time_frame_to_datetime(
    #                 time_frame, now
    #             )
    #             if start_time <= now < end_time:
    #                 tariff_price = self.config.get(template.tariff_price_name, 0.0)
    #                 return Tariff(
    #                     start_time=start_time,
    #                     end_time=end_time,
    #                     tariff_type=template.tariff_type,
    #                     tariff_price=tariff_price,
    #                     is_public_holiday=template.is_public_holiday,
    #                 )
    #     return None  # If no current tariff is found, return None

    # def get_next_tariff(self, now: datetime) -> Tariff:
    #     """Return the next tariff based on the time and configuration."""
    #     current_tariff = self.get_current_tariff(now)
    #     if current_tariff is None:
    #         # If there is no current tariff, we can assume the next tariff is the first one of today
    #         today_tariffs = self.get_today_tariffs(now)
    #         if today_tariffs:
    #             return today_tariffs[0]
    #         else:
    #             # If there are no tariffs for today, we can return a default tariff or raise an exception
    #             raise ValueError("No tariffs available for today.")
    #     next_start_time = current_tariff.end_time
    #     return self.get_current_tariff(next_start_time)

    def get_tariffs_for_timeframe(self, from_datetime: datetime, to_datetime: datetime):
        """Return the tariffs for a given timeframe based on the time and configuration."""
        current_datetime = from_datetime
        while current_datetime < to_datetime:
            current_tariff_entries = (
                self.tariff_template_manager.get_todays_tariff_entries(
                    current_datetime, self.config
                )
            )
            for current_tariff_entry in current_tariff_entries:
                entry_start_datetime = datetime.combine(
                    current_datetime.date(), current_tariff_entry.start_time
                )
                entry_end_datetime = datetime.combine(
                    current_datetime.date(), current_tariff_entry.end_time
                )
                if entry_end_datetime <= entry_start_datetime:
                    entry_end_datetime += timedelta(days=1)
                if (
                    entry_start_datetime <= current_datetime
                    and current_datetime < entry_end_datetime
                ):
                    yield Tariff(
                        start_time=entry_start_datetime,
                        end_time=entry_end_datetime,
                        tariff_type=current_tariff_entry.tariff_type,
                        is_public_holiday=current_tariff_entry.is_public_holiday,
                        tariff_price=current_tariff_entry.tariff_price,
                    )
                    current_datetime = entry_end_datetime
                    break
