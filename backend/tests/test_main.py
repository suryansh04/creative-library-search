from pathlib import Path
from threading import Event

import pytest
from fastapi.testclient import TestClient

from app import config, main
from app.claude import ClaudeAnswer, ClaudeUnavailableError
from app.database import Database
from tests.conftest import make_query


@pytest.fixture
def web(library, tmp_path):
    """The web addresses, with the 11 images and without the timer."""
    database = Database(tmp_path / "library.db")
    for creative in library:
        database.save_creative(creative, content_hash="hash")
    main.app.state.database = database
    main.app.state.client = None
    main.app.state.status = main.Status()
    return TestClient(main.app)


def test_search_returns_results(web, monkeypatch):
    answer = ClaudeAnswer(make_query(topics=["DSA"]), input_tokens=1, output_tokens=1)
    monkeypatch.setattr("app.search.read_query", lambda *args, **kwargs: answer)
    body = web.get("/api/search", params={"q": "dsa"}).json()
    assert body["understood_as"] == ["Topic: DSA"]
    assert [creative["name"] for creative in body["exact"]] == ["image (103).png"]


def test_search_gives_saved_names_to_claude(web, monkeypatch):
    seen = {}

    def fake_read_query(client, sentence, **saved):
        seen.update(saved)
        return ClaudeAnswer(make_query(), input_tokens=1, output_tokens=1)

    monkeypatch.setattr("app.search.read_query", fake_read_query)
    web.get("/api/search", params={"q": "kango"})
    assert "Saurabh Kango" in seen["instructor_names"]
    assert "Amazon" in seen["instructor_companies"]


def test_search_says_when_claude_is_down(web, monkeypatch):
    def fail(*args, **kwargs):
        raise ClaudeUnavailableError("secret detail")

    monkeypatch.setattr("app.search.read_query", fail)
    response = web.get("/api/search", params={"q": "dsa"})
    assert response.status_code == 503
    assert "secret detail" not in response.text


@pytest.mark.parametrize("sentence", ["", "a", "a" * 301, "     ", " a "])
def test_search_refuses_bad_input(web, sentence):
    assert web.get("/api/search", params={"q": sentence}).status_code == 422


def test_library_and_status(web):
    assert len(web.get("/api/creatives").json()) == 11
    assert web.get("/api/status").json()["tagged"] == 11


def test_timer_continues_after_an_error(monkeypatch):
    stop, status = Event(), main.Status()
    monkeypatch.setattr(main, "CHECK_INTERVAL_SECONDS", 0)

    class FailingSync:
        runs = 0

        def run(self):
            self.runs += 1
            if self.runs == 1:
                raise RuntimeError("Drive is down")
            assert status.last_error == "Drive is down"
            stop.set()

    sync = FailingSync()
    main.check_folder_until_stopped(sync, status, stop)
    assert sync.runs == 2
    assert status.last_error is None


def test_missing_settings_are_named(monkeypatch, tmp_path):
    for name in ("ANTHROPIC_API_KEY", "GOOGLE_KEY_FILE", "DRIVE_FOLDER_ID"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setitem(config.Settings.model_config, "env_file", Path(tmp_path / "no.env"))
    with pytest.raises(SystemExit) as stopped:
        config.load_settings()
    for name in ("ANTHROPIC_API_KEY", "GOOGLE_KEY_FILE", "DRIVE_FOLDER_ID"):
        assert name in str(stopped.value)
