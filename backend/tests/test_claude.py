"""Checks our Claude calls against a fake web server, so they are free."""

import json
from datetime import date

import anthropic
import httpx2
import pytest

from app.claude import ClaudeAnswerError, ClaudeUnavailableError, create_client
from app.query_reader import read_query
from app.tagger import tag_image
from tests.conftest import make_query, make_tags


def make_client(status: int, body: dict, requests: list | None = None) -> anthropic.Anthropic:
    def answer(request: httpx2.Request) -> httpx2.Response:
        if requests is not None:
            requests.append(json.loads(request.content))
        return httpx2.Response(status, json=body)

    http_client = httpx2.Client(transport=httpx2.MockTransport(answer))
    return anthropic.Anthropic(api_key="test", http_client=http_client, max_retries=0)


def make_message(text: str, stop_reason: str = "end_turn") -> dict:
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-haiku-5-5",
        "content": [{"type": "text", "text": text}] if text else [],
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 2500, "output_tokens": 400},
    }


def test_tag_image_sends_the_image_and_returns_tags_and_tokens():
    requests = []
    tags = make_tags(topics=["DSA"])
    client = make_client(200, make_message(tags.model_dump_json()), requests)

    answer = tag_image(client, b"jpeg")

    assert answer.value == tags
    assert (answer.input_tokens, answer.output_tokens) == (2500, 400)
    [request] = requests
    assert request["model"] == "claude-haiku-5-5"
    assert request["output_config"]["effort"] == "low"
    assert request["output_config"]["format"]["type"] == "json_schema"
    assert request["messages"][0]["content"][0]["type"] == "image"


def test_read_query_sends_saved_names_and_today():
    requests = []
    client = make_client(200, make_message(make_query().model_dump_json()), requests)
    read_query(client, "kango", ["Saurabh Kango"], ["LinkedIn"], date(2026, 12, 18))
    content = json.loads(requests[0]["messages"][0]["content"])
    assert content == {
        "today": "2026-12-18",
        "saved_instructors": ["Saurabh Kango"],
        "saved_companies": ["LinkedIn"],
        "search_sentence": "kango",
    }


@pytest.mark.parametrize("status", [401, 402, 429, 500, 529])
def test_service_problem(status):
    with pytest.raises(ClaudeUnavailableError):
        tag_image(make_client(status, {"type": "error", "error": {"message": "no"}}), b"jpeg")


@pytest.mark.parametrize(
    "message",
    [
        "Your credit balance is too low to access the Anthropic API.",
        "You have reached your specified API usage limits.",
    ],
)
def test_account_problem_is_a_service_problem(message):
    body = {"type": "error", "error": {"type": "invalid_request_error", "message": message}}
    with pytest.raises(ClaudeUnavailableError):
        tag_image(make_client(400, body), b"jpeg")


def test_claude_client_does_not_wait_for_minutes():
    assert create_client("key").timeout == 60


@pytest.mark.parametrize(
    ("status", "body"),
    [
        (400, {"type": "error", "error": {"message": "bad image"}}),
        (200, make_message("", stop_reason="refusal")),
        (200, make_message('{"visible_text": "cut', stop_reason="max_tokens")),
        (200, make_message('{"visible_text": "missing fields"}')),
    ],
)
def test_no_usable_answer(status, body):
    with pytest.raises(ClaudeAnswerError):
        tag_image(make_client(status, body), b"jpeg")
