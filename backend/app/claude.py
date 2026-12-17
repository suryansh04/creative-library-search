from dataclasses import dataclass

import anthropic
from pydantic import BaseModel, ValidationError

from app.config import CLAUDE_MODEL

# Normal answers are around 300 tokens.
MAX_ANSWER_TOKENS = 4000
# The SDK waits 10 minutes by default, so one lost connection would block all tagging.
TIMEOUT_SECONDS = 60
# Claude sends these as a 400, but there's nothing wrong with the request.
ACCOUNT_PROBLEMS = ("credit balance", "usage limits")


# Bad key, no credit, rate limit or no network. Not the image's fault, so we try again later.
class ClaudeUnavailableError(Exception):
    pass


# Claude works, but it can't give a usable answer for this one request.
class ClaudeAnswerError(Exception):
    pass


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
