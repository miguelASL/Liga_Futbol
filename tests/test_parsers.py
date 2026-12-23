from datetime import date

import pytest

from barcelona_analytics.parsers import (
    expected_full_time_result,
    match_result_label,
    parse_date,
    parse_height_m,
    parse_market_value_eur,
    points_for_team,
)


def test_parse_market_value_millions() -> None:
    assert parse_market_value_eur("15,00 mill. €") == 15_000_000
    assert parse_market_value_eur("7,50 mill. €") == 7_500_000
    assert parse_market_value_eur("1,00 mill. €") == 1_000_000


def test_parse_date_dayfirst() -> None:
    assert parse_date("15/08/2024") == date(2024, 8, 15)


def test_parse_height_keeps_meters() -> None:
    assert parse_height_m(1.87) == 1.87
    assert parse_height_m(187) == 1.87


def test_full_time_result_and_points() -> None:
    assert expected_full_time_result(2, 1) == "H"
    assert expected_full_time_result(1, 1) == "D"
    assert expected_full_time_result(0, 3) == "A"
    assert points_for_team(is_home=True, full_time_result="H") == 3
    assert points_for_team(is_home=False, full_time_result="H") == 0
    assert points_for_team(is_home=False, full_time_result="D") == 1
    assert match_result_label(is_home=True, full_time_result="A") == "L"


def test_invalid_market_value() -> None:
    with pytest.raises(ValueError):
        parse_market_value_eur("unknown")
