from datetime import UTC, date, datetime

import pytest

from app.dates import find_class_date, find_file_date

FILE_DATE = date(2026, 12, 17)


def test_file_date_is_the_earlier_time():
    march, april = datetime(2026, 3, 2, tzinfo=UTC), datetime(2026, 4, 17, tzinfo=UTC)
    assert find_file_date(created_time=april, modified_time=march) == date(2026, 3, 2)
    assert find_file_date(created_time=march, modified_time=april) == date(2026, 3, 2)


def test_file_date_uses_india_time():
    late_evening_utc = datetime(2026, 3, 1, 20, 0, tzinfo=UTC)
    assert find_file_date(late_evening_utc, late_evening_utc) == date(2026, 3, 2)


def test_printed_year_is_not_an_estimate():
    assert find_class_date(5, 3, "Thursday", 2020, FILE_DATE) == (date(2020, 3, 5), False)


@pytest.mark.parametrize(
    ("day", "month", "weekday", "expected"),
    [
        (5, 3, "Thursday", date(2026, 3, 5)),
        (1, 12, "Tuesday", date(2026, 12, 1)),
        # A class in January can be on an image from December of the year before.
        (10, 1, "Sunday", date(2027, 1, 10)),
    ],
)
def test_weekday_gives_the_year(day, month, weekday, expected):
    assert find_class_date(day, month, weekday, None, FILE_DATE) == (expected, True)


def test_no_weekday_uses_the_year_of_the_file():
    assert find_class_date(5, 3, None, None, FILE_DATE) == (date(2026, 3, 5), True)


def test_leap_day_with_no_weekday_uses_the_nearest_leap_year():
    assert find_class_date(29, 2, None, None, FILE_DATE) == (date(2028, 2, 29), True)


@pytest.mark.parametrize(("day", "month"), [(None, 3), (5, None), (31, 2)])
def test_missing_or_impossible_date_gives_no_date(day, month):
    assert find_class_date(day, month, None, None, FILE_DATE) == (None, False)
