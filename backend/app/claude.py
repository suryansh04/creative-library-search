"""One shared way to ask Claude for an answer in a fixed shape."""

from dataclasses import dataclass

import anthropic
from pydantic import BaseModel, ValidationError

from app.config import CLAUDE_MODEL

# A normal answer has about 300 tokens. A very long one must end before the timeout.
MAX_ANSWER_TOKENS = 4000
# The default is 10 minutes. A lost connection would stop all tagging and searches for that time.
TIMEOUT_SECONDS = 60
# Claude can use the "bad request" status for these, but the request itself is good.
ACCOUNT_PROBLEMS = ("credit balance", "usage limits")


class ClaudeUnavailableError(Exception):
    """The service did not work: bad key, no credit, rate limit or no network."""


class ClaudeAnswerError(Exception):
    """The service worked, but this request gave no usable answer."""


def create_client(api_key: str) -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=api_key, timeout=TIMEOUT_SECONDS)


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
    except ValidationError as error:
        raise ClaudeAnswerError(f"Claude gave an answer in a wrong shape: {error}") from error
    except anthropic.AnthropicError as error:
        if _is_request_problem(error):
            raise ClaudeAnswerError(f"Claude could not process this request: {error}") from error
        raise ClaudeUnavailableError(f"Claude is not available: {error}") from error

    if response.stop_reason != "end_turn" or response.parsed_output is None:
        raise ClaudeAnswerError(f"Claude gave no full answer (reason: {response.stop_reason})")
    return ClaudeAnswer(
        value=response.parsed_output,
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
    )


def _is_request_problem(error: anthropic.AnthropicError) -> bool:
    return isinstance(error, anthropic.BadRequestError) and not any(
        problem in str(error) for problem in ACCOUNT_PROBLEMS
    )
