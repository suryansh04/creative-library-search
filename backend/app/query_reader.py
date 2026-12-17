"""Claude changes a search sentence into filters and related words."""

import json
from datetime import date

import anthropic

from app.claude import ClaudeAnswer, ask_claude
from app.models import SearchQuery

INSTRUCTIONS = """\
You change a search sentence into filters for a library of marketing images. The images \
advertise live tech classes. Code then keeps only the images that match every filter, so a \
wrong filter hides correct images.

Filters
- Set a filter only if the sentence asks for it. If it is not mentioned, use null or an empty list.
- "Without" or "no" before a yes/no filter means false.
- Know common short forms, such as ML, GenAI, FSD, vertical, story and headshot.
- Set a topic only if the sentence names the subject. If it describes a goal, a feeling or a \
use, set no topic and use related_words.

Names
- The user message lists the saved instructors and companies. If the sentence has a spelling \
error or only part of a saved name, return the saved name.
- If a name is not in the list, return it as the user typed it.

Dates
- Change date words into start and end days. "Before" and "after" do not include the named day, \
month or year.
- A year alone is the full year.

Related words
- First set the filters. Then look at what is left of the sentence. If nothing is left, or only \
general words such as "images" or "creatives", return an empty list. Do not repeat a filter \
as words.
- If a need is left, think about which words a designer would print on such an image: the \
technical name, the benefit, or the type of learner. Give 6 to 12 phrases of one to three plain \
words. Include the key words of that need.
- Do not give a word alone if it is on almost every image: image, creative, ad, class, course, \
masterclass, session, learn, career, AI."""


def read_query(
    client: anthropic.Anthropic,
    sentence: str,
    instructor_names: list[str],
    instructor_companies: list[str],
    today: date,
) -> ClaudeAnswer[SearchQuery]:
    content = json.dumps(
        {
            "today": today.isoformat(),
            "saved_instructors": instructor_names,
            "saved_companies": instructor_companies,
            "search_sentence": sentence,
        },
        ensure_ascii=False,
    )
    return ask_claude(client, INSTRUCTIONS, content, SearchQuery)
