from datetime import UTC, date, datetime

from fribe_api.v1.core.datetime.periods import (
    daily_range,
    monthly_range,
    weekly_range,
    yearly_range,
)

DAY_21 = 21
DAY_28 = 28
START_MONTH = 2
END_MONTH = 3
END_YEAR = 2027


def test_daily_range():
    result = daily_range(date(2026, 12, 26))

    assert result.start == datetime(2026, 12, 26, 3, tzinfo=UTC)
    assert result.end == datetime(2026, 12, 27, 3, tzinfo=UTC)


def test_weekly_range():
    result = weekly_range(date(2026, 12, 26))

    assert result.start.day == DAY_21
    assert result.end.day == DAY_28


def test_monthly_range():
    result = monthly_range(date(2026, 2, 15))

    assert result.start.month == START_MONTH
    assert result.start.day == 1

    assert result.end.month == END_MONTH
    assert result.end.day == 1


def test_yearly_range():
    result = yearly_range(date(2026, 6, 15))

    assert result.start.month == 1
    assert result.start.day == 1

    assert result.end.year == END_YEAR
    assert result.end.month == 1
    assert result.end.day == 1


def test_leap_year():
    result = monthly_range(date(2028, 2, 15))

    assert result.end.month == END_MONTH
    assert result.end.day == 1
