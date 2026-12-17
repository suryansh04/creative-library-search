"""The date rules: which day an image was made, and which year a class was in."""

from datetime import date, datetime, timedelta, timezone

INDIA_TIME = timezone(timedelta(hours=5, minutes=30))
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# The same day and weekday come back after 11 years or less (only 29 February takes longer).
YEARS_TO_TRY = 11


def find_file_date(created_time: datetime, modified_time: datetime) -> date:
    """Use the earlier time, because a late upload or a later edit makes the other one too new."""
    return min(created_time, modified_time).astimezone(INDIA_TIME).date()


def find_class_date(
    day: int | None,
    month: int | None,
    weekday: str | None,
    year: int | None,
    file_date: date,
) -> tuple[date | None, bool]:
    """Return the class date, and True if its year is an estimate."""
    if day is None or month is None:
        return None, False
    if year is not None:
        return _make_date(year, month, day), False

    years = range(file_date.year - YEARS_TO_TRY, file_date.year + YEARS_TO_TRY + 1)
    candidates = [made for year in years if (made := _make_date(year, month, day))]
    matches = [c for c in candidates if WEEKDAYS[c.weekday()] == weekday]
    if matches:
        return min(matches, key=lambda match: abs(match - file_date)), True
    same_year_date = _make_date(file_date.year, month, day)
    return same_year_date, same_year_date is not None


def _make_date(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None
