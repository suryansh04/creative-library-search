"""Finds the images that match a search. No AI here, so the same query gives the same result."""

import re
from calendar import month_name
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date

from pydantic import BaseModel

from app.models import Creative, DateFilter, SearchQuery

MAX_CLOSE_RESULTS = 6


@dataclass
class Condition:
    label: str
    matches: Callable[[Creative], bool]


class CloseResult(BaseModel):
    creative: Creative
    not_matched: list[str]


class SearchResults(BaseModel):
    understood_as: list[str]
    exact: list[Creative]
    close: list[CloseResult]


def find_matches(query: SearchQuery, creatives: list[Creative]) -> SearchResults:
    conditions = _build_conditions(query)
    if not conditions:
        return SearchResults(understood_as=[], exact=[], close=[])

    exact = [c for c in creatives if all(condition.matches(c) for condition in conditions)]
    # sort() keeps the order of equal items, so the newest-first order of the library stays.
    exact.sort(key=lambda creative: _count_words(query.related_words, creative), reverse=True)
    return SearchResults(
        understood_as=[condition.label for condition in conditions],
        exact=exact,
        close=[] if exact else _find_close_results(conditions, creatives),
    )


def _find_close_results(
    conditions: list[Condition], creatives: list[Creative]
) -> list[CloseResult]:
    results = []
    for creative in creatives:
        not_matched = [c.label for c in conditions if not c.matches(creative)]
        if len(not_matched) < len(conditions):
            results.append(CloseResult(creative=creative, not_matched=not_matched))
    return sorted(results, key=lambda result: len(result.not_matched))[:MAX_CLOSE_RESULTS]


def _build_conditions(query: SearchQuery) -> list[Condition]:
    conditions = []
    if query.shapes:
        conditions.append(
            Condition(f"Shape: {' or '.join(query.shapes)}", lambda c: c.shape in query.shapes)
        )
    if query.topics:
        conditions.append(
            Condition(
                f"Topic: {' or '.join(query.topics)}",
                lambda c: not set(query.topics).isdisjoint(c.tags.topics),
            )
        )
    if query.has_person_photo is not None:
        conditions.append(
            Condition(
                f"Person's photo: {_yes_or_no(query.has_person_photo)}",
                lambda c: c.tags.has_person_photo == query.has_person_photo,
            )
        )
    if query.is_testimonial is not None:
        conditions.append(
            Condition(
                f"Testimonial: {_yes_or_no(query.is_testimonial)}",
                lambda c: c.tags.is_testimonial == query.is_testimonial,
            )
        )
    if query.has_free_guidance is not None:
        conditions.append(
            Condition(
                f"Free guidance: {_yes_or_no(query.has_free_guidance)}",
                lambda c: c.tags.has_free_guidance == query.has_free_guidance,
            )
        )
    if query.theme:
        conditions.append(Condition(f"Theme: {query.theme}", lambda c: c.tags.theme == query.theme))
    if query.has_class_date is not None:
        conditions.append(
            Condition(
                f"Class date shown: {_yes_or_no(query.has_class_date)}",
                lambda c: (c.class_date is not None) == query.has_class_date,
            )
        )
    if query.date_filter and (label := _describe_date_filter(query.date_filter)):
        conditions.append(Condition(label, lambda c: _matches_date(query.date_filter, c)))
    if query.instructor_names:
        conditions.append(
            Condition(
                f"Instructor: {' or '.join(query.instructor_names)}",
                lambda c: _any_contains(c.tags.instructor_names, query.instructor_names),
            )
        )
    if query.instructor_companies:
        conditions.append(
            Condition(
                f"Instructor's company: {' or '.join(query.instructor_companies)}",
                lambda c: _any_contains(c.tags.instructor_companies, query.instructor_companies),
            )
        )
    if query.related_words:
        conditions.append(
            Condition(
                f"Any of these words: {', '.join(query.related_words)}",
                lambda c: _count_words(query.related_words, c) > 0,
            )
        )
    return conditions


def _yes_or_no(value: bool) -> str:
    return "yes" if value else "no"


def _describe_date_filter(date_filter: DateFilter) -> str | None:
    start, end = (
        day and f"{day.day} {month_name[day.month]}{'' if date_filter.any_year else f' {day.year}'}"
        for day in (date_filter.start, date_filter.end)
    )
    if start and end:
        days = start if start == end else f"{start} to {end}"
    elif start or end:
        days = f"from {start}" if start else f"up to {end}"
    else:
        return None
    name = "Class date" if date_filter.kind == "class" else "File date"
    return f"{name}: {days}{', any year' if date_filter.any_year else ''}"


def _matches_date(date_filter: DateFilter, creative: Creative) -> bool:
    day = creative.file_date
    if date_filter.kind == "class" and creative.class_date:
        day = creative.class_date
    start, end = date_filter.start or date.min, date_filter.end or date.max
    if not date_filter.any_year:
        return start <= day <= end

    day_in_year, first, last = ((d.month, d.day) for d in (day, start, end))
    if first != last and last == (2, 28):
        last = (2, 29)  # "February" also includes the leap day.
    if first <= last:
        return first <= day_in_year <= last
    # The range goes over the new year, such as 20 December to 10 January.
    return day_in_year >= first or day_in_year <= last


def _any_contains(saved_names: list[str], wanted_names: list[str]) -> bool:
    return any(_contains_phrase(saved, wanted) for saved in saved_names for wanted in wanted_names)


def _count_words(words: list[str], creative: Creative) -> int:
    tags = creative.tags
    text = " ".join(
        [
            tags.visible_text,
            *tags.topics,
            *tags.instructor_names,
            *tags.instructor_companies,
            *tags.tools,
            *tags.colours,
            tags.offer or "",
            tags.audience or "",
            *tags.search_phrases,
        ]
    )
    return sum(_contains_phrase(text, word) for word in words)


def _contains_phrase(text: str, phrase: str) -> bool:
    """Match full words, so "RAG" does not match "storage"."""
    phrase = _simplify(phrase)
    return bool(phrase) and f" {phrase} " in f" {_simplify(text)} "


def _simplify(text: str) -> str:
    """Make "Non-Tech" and "non tech" the same, and also "jobs" and "job". Keep C++ and C#."""
    words = re.findall(r"\b[cf]#|\b\w\+\+|\w+", text.lower())
    return " ".join(re.sub(r"(?<=\w\w[^s])s$", "", word) for word in words)
