from datetime import date

from dates import quarter, week_number


def test_quarter():
    assert quarter(date(2024, 5, 1)) == 2


def test_week_number_year_boundary():
    # 2021-01-03 is a Sunday; ISO-8601 puts it in week 53 of 2020
    assert week_number(date(2021, 1, 3)) == 53


def test_week_number_midyear():
    assert week_number(date(2024, 7, 1)) == 27
