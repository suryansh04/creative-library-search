"""Compares the saved tags with the correct tags, and measures the cost.

Run the app first, so that the images have tags. Then, in the backend folder:
python -m evaluation.check_tags
"""

import json
from pathlib import Path

from app.config import DATABASE_PATH
from app.database import Database
from app.models import Creative

CORRECT_TAGS_FILE = Path(__file__).with_name("correct_tags.json")
CHECKED_FIELDS = [
    "shape",
    "topics",
    "has_person_photo",
    "is_testimonial",
    "has_free_guidance",
    "theme",
    "class_date",
    "instructor_names",
    "instructor_companies",
]

# Claude Haiku 5.5 price in US dollars for one token.
INPUT_PRICE = 0.10 / 1_000_000
OUTPUT_PRICE = 0.50 / 1_000_000


def calculate_cost(input_tokens: int, output_tokens: int) -> float:
    return input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE


def find_wrong_tags(correct: dict, creative: Creative) -> list[str]:
    saved = creative.tags.model_dump(mode="json") | creative.model_dump(
        mode="json", include={"shape", "class_date"}
    )
    return [
        f"{field}: correct {correct[field]}, got {saved[field]}"
        for field in CHECKED_FIELDS
        if _ignore_order(correct[field]) != _ignore_order(saved[field])
    ]


def _ignore_order(value):
    return sorted(value) if isinstance(value, list) else value


def main() -> None:
    correct_images = json.loads(CORRECT_TAGS_FILE.read_text(encoding="utf-8"))
    creatives = {creative.name: creative for creative in Database(DATABASE_PATH).list_creatives()}

    wrong_count = checked_count = 0
    for correct in correct_images:
        creative = creatives.get(correct["file"])
        if creative is None:
            print(f"NOT TAGGED  {correct['file']}")
            continue
        wrong_tags = find_wrong_tags(correct, creative)
        checked_count += len(CHECKED_FIELDS)
        wrong_count += len(wrong_tags)
        print(f"{'WRONG' if wrong_tags else 'OK':<10}  {correct['file']}")
        for wrong_tag in wrong_tags:
            print(f"            {wrong_tag}")
    print(f"\nCorrect tags: {checked_count - wrong_count} of {checked_count}")

    if creatives:
        total = sum(calculate_cost(c.input_tokens, c.output_tokens) for c in creatives.values())
        average = total / len(creatives)
        print(f"Cost of {len(creatives)} images: ${total:.5f}")
        print(f"Cost of 1,000 images: ${average * 1000:.2f}")


if __name__ == "__main__":
    main()
