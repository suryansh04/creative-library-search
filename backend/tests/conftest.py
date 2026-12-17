import json
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from app.models import Creative, ImageTags, SearchQuery

CORRECT_TAGS_FILE = Path(__file__).parents[1] / "evaluation" / "correct_tags.json"
DRIVE_TIME = datetime(2026, 12, 17, 9, 0, tzinfo=UTC)


def make_tags(**changes) -> ImageTags:
    empty_tags = {
        "visible_text": "",
        "topics": [],
        "has_person_photo": False,
        "is_testimonial": False,
        "has_free_guidance": False,
        "theme": "light",
        "class_day": None,
        "class_month": None,
        "class_weekday": None,
        "class_year": None,
        "class_time": None,
        "instructor_names": [],
        "instructor_companies": [],
        "tools": [],
        "offer": None,
        "colours": [],
        "audience": None,
        "search_phrases": [],
    }
    return ImageTags(**(empty_tags | changes))


def make_query(**changes) -> SearchQuery:
    empty_query = {
        "shapes": [],
        "topics": [],
        "has_person_photo": None,
        "is_testimonial": None,
        "has_free_guidance": None,
        "theme": None,
        "has_class_date": None,
        "date_filter": None,
        "instructor_names": [],
        "instructor_companies": [],
        "related_words": [],
    }
    return SearchQuery(**(empty_query | changes))


def make_creative(name: str, shape: str, class_date: date | None, **tags) -> Creative:
    return Creative(
        file_id=name,
        name=name,
        link="https://drive.example/file",
        created_time=DRIVE_TIME,
        modified_time=DRIVE_TIME,
        file_date=DRIVE_TIME.date(),
        shape=shape,
        tags=make_tags(**tags),
        class_date=class_date,
        class_year_is_estimated=True,
        tagged_at=DRIVE_TIME,
        input_tokens=0,
        output_tokens=0,
    )


@pytest.fixture
def library() -> list[Creative]:
    """The 11 test images with their correct tags."""
    images = json.loads(CORRECT_TAGS_FILE.read_text(encoding="utf-8"))
    return [make_creative(image.pop("file"), **image) for image in images]
