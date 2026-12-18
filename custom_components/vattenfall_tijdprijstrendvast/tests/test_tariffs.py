"""Test tariffs."""

import pytest

import custom_components.vattenfall_tijdprijstrendvast.tariffs as tariffs

@pytest.mark.parametrize("month", [4, 5, 6, 7, 8, 9])
def test_get_season_summer(month):
    """Test get_season function for summer months."""
    tariffManager = tariffs.TarrifTemplateManager()
    assert tariffManager.get_season(tariffs.datetime(2023, month, 1)) == tariffs.TARIFF_SEASONS[0]

@pytest.mark.parametrize("month", [1, 2, 3, 10, 11, 12])
def test_get_season_winter(month):
    """Test get_season function for winter months."""
    tariffManager = tariffs.TarrifTemplateManager()
    assert tariffManager.get_season(tariffs.datetime(2023, month, 1)) == tariffs.TARIFF_SEASONS[1]

def test_get_today_tariff():
    """Test get_today_tariff_templates function."""
    config = {
        tariffs.CONF_TARIFF_1_PRICE: 0.20,
        tariffs.CONF_TARIFF_2_PRICE: 0.30,
        tariffs.CONF_TARIFF_3_PRICE: 0.25,
        tariffs.CONF_TARIFF_4_PRICE: 0.15,
        tariffs.CONF_TARIFF_5_PRICE: 0.35,
        tariffs.CONF_TARIFF_6_PRICE: 0.10,
    }
    tariffManager = tariffs.TariffManager(config)
    now = tariffs.datetime(2023, 6, 15, 10, 0)  # A summer weekday
    tariffs_today = tariffManager.get_current_tariff(now)
    assert tariffs_today is not None
    assert tariffs_today.tariff_type == tariffs.TARIFF_TYPES[0]

def _create_tariff_manager():
    config = {
        tariffs.CONF_TARIFF_1_PRICE: 0.20,
        tariffs.CONF_TARIFF_2_PRICE: 0.30,
        tariffs.CONF_TARIFF_3_PRICE: 0.25,
        tariffs.CONF_TARIFF_4_PRICE: 0.15,
        tariffs.CONF_TARIFF_5_PRICE: 0.35,
        tariffs.CONF_TARIFF_6_PRICE: 0.10,
    }
    return tariffs.TariffManager(config)


def test_get_tariffs_for_timeframe():
    """Test get_tariffs_for_timeframe returns the correct tariffs for a full day."""
    tariff_manager = _create_tariff_manager()
    from_datetime = tariffs.datetime(2026, 12, 13, 0, 0)
    to_datetime = tariffs.datetime(2026, 12, 13, 23, 59)
    tariffs_list = list(
        tariff_manager.get_tariffs_for_timeframe(from_datetime, to_datetime)
    )

    assert [
        (
            tariff.start_time,
            tariff.end_time,
            tariff.tariff_type,
            tariff.tariff_price,
        )
        for tariff in tariffs_list
    ] == [
        (
            tariffs.datetime(2026, 12, 13, 0),
            tariffs.datetime(2026, 12, 13, 1),
            tariffs.TARIFF_TYPES[3],
            0.15,
        ),
        (
            tariffs.datetime(2026, 12, 13, 1),
            tariffs.datetime(2026, 12, 13, 6),
            tariffs.TARIFF_TYPES[5],
            0.10,
        ),
        (
            tariffs.datetime(2026, 12, 13, 6),
            tariffs.datetime(2026, 12, 13, 12),
            tariffs.TARIFF_TYPES[3],
            0.15,
        ),
        (
            tariffs.datetime(2026, 12, 13, 12),
            tariffs.datetime(2026, 12, 13, 16),
            tariffs.TARIFF_TYPES[4],
            0.35,
        ),
        (
            tariffs.datetime(2026, 12, 13, 16),
            tariffs.datetime(2026, 12, 14, 0),
            tariffs.TARIFF_TYPES[3],
            0.15,
        ),
    ]


def test_get_tariffs_for_timeframe_returns_blocks_overlapping_partial_range():
    """Test partial ranges return complete overlapping tariff blocks."""
    tariff_manager = _create_tariff_manager()
    from_datetime = tariffs.datetime(2026, 12, 13, 8, 30)
    to_datetime = tariffs.datetime(2026, 12, 13, 14, 30)

    tariffs_list = list(
        tariff_manager.get_tariffs_for_timeframe(from_datetime, to_datetime)
    )

    assert [
        (tariff.start_time, tariff.end_time, tariff.tariff_type)
        for tariff in tariffs_list
    ] == [
        (
            tariffs.datetime(2026, 12, 13, 6),
            tariffs.datetime(2026, 12, 13, 12),
            tariffs.TARIFF_TYPES[3],
        ),
        (
            tariffs.datetime(2026, 12, 13, 12),
            tariffs.datetime(2026, 12, 13, 16),
            tariffs.TARIFF_TYPES[4],
        ),
    ]


def test_get_tariffs_for_timeframe_crosses_midnight():
    """Test tariffs continue into the following day when the range crosses midnight."""
    tariff_manager = _create_tariff_manager()
    from_datetime = tariffs.datetime(2026, 12, 13, 23, 30)
    to_datetime = tariffs.datetime(2026, 12, 14, 0, 30)

    tariffs_list = list(
        tariff_manager.get_tariffs_for_timeframe(from_datetime, to_datetime)
    )

    assert [
        (tariff.start_time, tariff.end_time, tariff.tariff_type)
        for tariff in tariffs_list
    ] == [
        (
            tariffs.datetime(2026, 12, 13, 16),
            tariffs.datetime(2026, 12, 14, 0),
            tariffs.TARIFF_TYPES[3],
        ),
        (
            tariffs.datetime(2026, 12, 14, 0),
            tariffs.datetime(2026, 12, 14, 1),
            tariffs.TARIFF_TYPES[3],
        ),
    ]


def test_get_tariffs_for_timeframe_with_empty_range():
    """Test an empty timeframe returns no tariffs."""
    tariff_manager = _create_tariff_manager()
    from_datetime = tariffs.datetime(2026, 12, 13, 8)

    assert list(
        tariff_manager.get_tariffs_for_timeframe(from_datetime, from_datetime)
    ) == []

