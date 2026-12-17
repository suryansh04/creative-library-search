from datetime import date

import pytest

from app.matcher import find_matches
from tests.conftest import make_creative, make_query

TABLEAU, REACT, GENAI = "tableu.jpg", "react.jpg", "genai.jpg"
SWITCH = "magnific_in-img2-make-his-look-at-_2954967462.png"
ZERO_CODING, PYTHON, RAG = "9master.png", "image (91).png", "image (26).png"
MICROSOFT = "image (31).png"
A, C = "image (101).png", "image (103).png"

# Searches 1 to 10 of the evaluation. The query is typed by hand, so this checks only our code.
SEARCHES = [
    ({"shapes": ["9:16"], "topics": ["Data Science"], "has_person_photo": True}, {A}),
    ({"instructor_names": ["Saurabh Kango"]}, {TABLEAU, PYTHON}),
    ({"topics": ["Data Science"], "has_person_photo": True}, {SWITCH, ZERO_CODING, GENAI, A}),
    ({"instructor_names": ["pulkit"], "is_testimonial": True}, {SWITCH}),
    ({"instructor_companies": ["amazon"]}, {SWITCH, ZERO_CODING}),
    (
        {
            "date_filter": {
                "kind": "class",
                "start": "2026-03-01",
                "end": "2026-04-30",
                "any_year": False,
            }
        },
        {TABLEAU, REACT, GENAI, RAG},
    ),
    ({"theme": "light", "has_person_photo": True}, {TABLEAU, A, C}),
    ({"theme": "dark", "has_free_guidance": False}, {SWITCH, ZERO_CODING, RAG}),
    (
        {
            "topics": ["DSA"],
            "instructor_names": ["Suryansh"],
            "date_filter": {
                "kind": "class",
                "start": "2026-01-01",
                "end": "2026-12-31",
                "any_year": False,
            },
        },
        {C},
    ),
    ({"topics": ["DevOps and Cloud"]}, set()),
]


@pytest.mark.parametrize(("query", "expected"), SEARCHES)
def test_searches_find_exactly_the_correct_images(library, query, expected):
    results = find_matches(make_query(**query), library)
    assert {creative.name for creative in results.exact} == expected


def test_image_with_more_matching_words_comes_first(library):
    words = ["zero coding", "non tech", "no coding"]
    results = find_matches(make_query(related_words=words), library)
    assert [creative.name for creative in results.exact] == [ZERO_CODING, SWITCH]


@pytest.mark.parametrize(
    ("text", "word", "is_match"),
    [
        ("Cloud storage", "RAG", False),
        ("RAG Pipelines", "rag pipeline", True),
        ("For non-tech people", "non tech", True),
        ("From a Marketer to a Data Scientist", "marketers", True),
        ("Land jobs faster", "job", True),
        ("Business class", "busines", False),
        ("Learn C++ today", "C++", True),
        ("Learn C today", "C++", False),
        ("C# for games", "C#", True),
        ("AI+ML bootcamp", "AI", True),
        ("HTML+CSS", "css", True),
        ("#AI jobs", "AI", True),
        ("10+ projects", "10 projects", True),
        ("anything", "!!", False),
    ],
)
def test_words_match_as_full_words(text, word, is_match):
    creative = make_creative("x.png", "1:1", None, visible_text=text)
    results = find_matches(make_query(related_words=[word]), [creative])
    assert bool(results.exact) == is_match


@pytest.mark.parametrize(
    ("start", "end", "label", "expected"),
    [
        ("2027-03-01", "2027-03-31", "1 March to 31 March, any year", {TABLEAU, REACT, GENAI}),
        ("2027-04-02", "2027-04-02", "2 April, any year", {RAG}),
        ("2026-11-25", "2027-01-10", "25 November to 10 January, any year", {PYTHON, MICROSOFT}),
    ],
)
def test_date_with_no_year_matches_any_year(library, start, end, label, expected):
    date_filter = {"kind": "class", "start": start, "end": end, "any_year": True}
    results = find_matches(make_query(date_filter=date_filter), library)
    assert results.understood_as == [f"Class date: {label}"]
    assert {creative.name for creative in results.exact} == expected


@pytest.mark.parametrize(
    ("start", "end", "is_match"),
    [("2027-02-01", "2027-02-28", True), ("2027-02-28", "2027-02-28", False)],
)
def test_february_in_any_year_includes_day_29(start, end, is_match):
    leap_day = make_creative("x.png", "1:1", date(2028, 2, 29))
    date_filter = {"kind": "class", "start": start, "end": end, "any_year": True}
    results = find_matches(make_query(date_filter=date_filter), [leap_day])
    assert bool(results.exact) == is_match


def test_image_with_no_class_date_uses_its_file_date(library):
    december = {"kind": "class", "start": "2026-12-10", "end": "2026-12-31", "any_year": False}
    results = find_matches(make_query(date_filter=december), library)
    assert [creative.name for creative in results.exact] == [MICROSOFT]


def test_close_results_say_what_did_not_match(library):
    query = make_query(topics=["DSA"], instructor_names=["Suryansh"], theme="dark")
    results = find_matches(query, library)
    assert results.exact == []
    assert results.close[0].creative.name == C
    assert results.close[0].not_matched == ["Theme: dark"]


def test_empty_query_shows_nothing(library):
    results = find_matches(make_query(), library)
    assert (results.understood_as, results.exact, results.close) == ([], [], [])
