"""Starts the app: the 30-second timer, the web addresses and the web page."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from functools import partial
from threading import Event, Thread
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints

from app.claude import ClaudeAnswerError, ClaudeUnavailableError, create_client
from app.config import (
    CHECK_INTERVAL_SECONDS,
    DATABASE_PATH,
    FRONTEND_DIR,
    THUMBNAILS_DIR,
    load_settings,
)
from app.database import Database
from app.drive import DriveFolder
from app.matcher import SearchResults
from app.models import Creative
from app.search import search_library
from app.sync import LibrarySync
from app.tagger import tag_image

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


# Spaces do not count, so that an empty search never goes to Claude.
SearchSentence = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=300)
]


class Status(BaseModel):
    is_checking: bool = False
    last_check: datetime | None = None
    last_error: str | None = None
    tagged: int = 0
    failures: list[dict[str, str]] = []


def check_folder_until_stopped(sync: LibrarySync, status: Status, stop: Event) -> None:
    while not stop.is_set():
        status.is_checking = True
        try:
            sync.run()
            status.last_error = None
        except Exception as error:
            # Catch all errors here. If one escapes, the timer stops and nobody sees it.
            logger.exception("The folder check failed")
            status.last_error = str(error)
        status.is_checking = False
        status.last_check = datetime.now(UTC)
        stop.wait(CHECK_INTERVAL_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = load_settings()
    client = create_client(settings.anthropic_api_key.get_secret_value())
    database = Database(DATABASE_PATH)
    database.reset_failures()
    sync = LibrarySync(
        folder=DriveFolder(settings.google_key_file, settings.drive_folder_id),
        database=database,
        tag_image=partial(tag_image, client),
        thumbnails_dir=THUMBNAILS_DIR,
    )
    app.state.client = client
    app.state.database = database
    app.state.status = Status()

    stop = Event()
    timer = Thread(
        target=check_folder_until_stopped, args=(sync, app.state.status, stop), daemon=True
    )
    timer.start()
    yield
    stop.set()


app = FastAPI(title="Creative Library Search", lifespan=lifespan)


@app.get("/api/search")
def search(q: Annotated[SearchSentence, Query()]) -> SearchResults:
    try:
        results, _ = search_library(app.state.client, app.state.database, q)
    except (ClaudeUnavailableError, ClaudeAnswerError) as error:
        logger.error("Search failed: %s", error)
        raise HTTPException(503, "Search is not available now. Try again soon.") from error
    return results


@app.get("/api/creatives")
def list_creatives() -> list[Creative]:
    return app.state.database.list_creatives()


@app.get("/api/status")
def show_status() -> Status:
    database = app.state.database
    return app.state.status.model_copy(
        update={"tagged": len(database.list_creatives()), "failures": database.list_failures()}
    )


THUMBNAILS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/thumbnails", StaticFiles(directory=THUMBNAILS_DIR))
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True))
