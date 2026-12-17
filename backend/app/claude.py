"""One shared way to ask Claude for an answer in a fixed shape."""

from dataclasses import dataclass

import anthropic
from pydantic import BaseModel, ValidationError

from app.config import CLAUDE_MODEL

MAX_ANSWER_TOKENS = 8000


class ClaudeUnavailable(Exception):
    """The service did not work: bad key, no credit, rate limit or no network."""


class ClaudeAnswerError(Exception):
    """The service worked, but this request gave no usable answer."""


@dataclass
class ClaudeAnswer[T: BaseModel]:
    value: T
    input_tokens: int
    output_tokens: int


def ask_claude[T: BaseModel](
    client: anthropic.Anthropic,
    instructions: str,
    content: str | list[dict],
    answer_type: type[T],
) -> ClaudeAnswer[T]:
    try:
        response = client.messages.parse(
            model=CLAUDE_MODEL,
            max_tokens=MAX_ANSWER_TOKENS,
            system=instructions,
            messages=[{"role": "user", "content": content}],
            output_config={"effort": "low"},
            output_format=answer_type,
        )
    except (anthropic.BadRequestError, ValidationError) as error:
        raise ClaudeAnswerError(f"Claude could not process this request: {error}") from error
    except anthropic.AnthropicError as error:
        raise ClaudeUnavailable(f"Claude is not available: {error}") from error

    if response.stop_reason != "end_turn" or response.parsed_output is None:
        raise ClaudeAnswerError(f"Claude gave no full answer (reason: {response.stop_reason})")
    return ClaudeAnswer(
        value=response.parsed_output,
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
    )
