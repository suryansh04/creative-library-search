"""One full search: Claude reads the sentence, then code finds the images."""

from datetime import datetime

import anthropic

from app.claude import ClaudeAnswer
from app.database import Database
from app.dates import INDIA_TIME
from app.matcher import SearchResults, find_matches
from app.models import SearchQuery
from app.query_reader import read_query


def search_library(
    client: anthropic.Anthropic, database: Database, sentence: str
) -> tuple[SearchResults, ClaudeAnswer[SearchQuery]]:
    creatives = database.list_creatives()
    answer = read_query(
        client,
        sentence,
        instructor_names=sorted({name for c in creatives for name in c.tags.instructor_names}),
        instructor_companies=sorted(
            {company for c in creatives for company in c.tags.instructor_companies}
        ),
        today=datetime.now(INDIA_TIME).date(),
    )
    return find_matches(answer.value, creatives), answer
