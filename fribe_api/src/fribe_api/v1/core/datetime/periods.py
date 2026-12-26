from calendar import monthrange
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

BUSINESS_TIMEZONE = ZoneInfo("America/Sao_Paulo")


@dataclass(frozen=True, slots=True)
class DateRange:
    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        if self.start.tzinfo is None or self.end.tzinfo is None:
            raise ValueError("Date range must use timezone-aware datetimes")

        if self.start >= self.end:
            raise ValueError("Start must be earlier than end")


def _to_utc_range(start_date: date, end_date: date) -> DateRange:
    start_local = datetime.combine(
        start_date, time.min, tzinfo=BUSINESS_TIMEZONE
    )

    end_local = datetime.combine(end_date, time.min, tzinfo=BUSINESS_TIMEZONE)

    return DateRange(
        start=start_local.astimezone(UTC), end=end_local.astimezone(UTC)
    )


def daily_range(target_date: date) -> DateRange:
    return _to_utc_range(target_date, target_date + timedelta(days=1))


def weekly_range(target_date: date) -> DateRange:
    monday = target_date - timedelta(days=target_date.weekday())

    return _to_utc_range(monday, monday + timedelta(days=7))


def monthly_range(target_date: date) -> DateRange:
    last_day = monthrange(target_date.year, target_date.month)[1]

    start = target_date.replace(day=1)
    end = target_date.replace(day=last_day) + timedelta(days=1)

    return _to_utc_range(start, end)


def yearly_range(target_date: date) -> DateRange:
    start = date(target_date.year, 1, 1)
    end = date(target_date.year + 1, 1, 1)

    return _to_utc_range(start, end)


def custom_range(start_date: date, end_date: date) -> DateRange:
    return _to_utc_range(
        start_date,
        end_date + timedelta(days=1),
    )
