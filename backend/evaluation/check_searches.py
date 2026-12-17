"""Runs test searches with the real Claude and the saved library.

Run the app first, so that the images have tags. Then, in the backend folder:
python -m evaluation.check_searches
python -m evaluation.check_searches extra_searches.json
"""

import json
import sys
from collections import Counter
from pathlib import Path

from app.claude import create_client
from app.config import DATABASE_PATH, load_settings
from app.database import Database
from app.search import search_library
from evaluation.check_tags import calculate_cost

RULE_NAMES = {
    "exact": "Exact searches (only the correct images)",
    "first": "Loose searches (a correct image is first)",
}


def is_pass(rule: str, expected: list[str], found: list[str]) -> bool:
    if rule == "exact":
        return set(found) == set(expected)
    return bool(found) and found[0] in expected


def main() -> None:
    settings = load_settings()
    client = create_client(settings.anthropic_api_key.get_secret_value())
    database = Database(DATABASE_PATH)
    file_name = sys.argv[1] if len(sys.argv) > 1 else "searches.json"
    searches = json.loads(Path(__file__).with_name(file_name).read_text(encoding="utf-8"))

    passes = Counter()
    total_cost = 0.0
    for search in searches:
        results, answer = search_library(client, database, search["sentence"])
        found = [creative.name for creative in results.exact]
        passed = is_pass(search["rule"], search["expected"], found)
        passes[search["rule"]] += passed
        total_cost += calculate_cost(answer.input_tokens, answer.output_tokens)

        print(f"{'PASS' if passed else 'FAIL'}  {search['number']}. {search['sentence']}")
        print(f"      Understood as: {'; '.join(results.understood_as)}")
        print(f"      Found: {', '.join(found) or 'nothing'}")
        if not passed:
            print(f"      Expected: {', '.join(search['expected']) or 'nothing'}")

    print()
    totals = Counter(search["rule"] for search in searches)
    for rule, total in totals.items():
        print(f"{RULE_NAMES[rule]}: {passes[rule]} of {total} passed")
    print(f"Average cost of one search: ${total_cost / len(searches):.6f}")


if __name__ == "__main__":
    main()
