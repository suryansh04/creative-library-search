"""Saves the library in one SQLite file."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from app.models import Creative

SCHEMA = """
CREATE TABLE IF NOT EXISTS files (
    file_id      TEXT PRIMARY KEY,
    name         TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    in_folder    INTEGER NOT NULL DEFAULT 1,
    attempts     INTEGER NOT NULL DEFAULT 0,
    error        TEXT,
    creative     TEXT
)
"""


class Database:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._path = path
        with self._connect() as connection:
            connection.execute(SCHEMA)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        # A new connection each time, because the timer and the web page use different threads.
        connection = sqlite3.connect(self._path)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def find_file(self, file_id: str) -> sqlite3.Row | None:
        with self._connect() as connection:
            return connection.execute(
                "SELECT * FROM files WHERE file_id = ?", (file_id,)
            ).fetchone()

    def list_creatives(self) -> list[Creative]:
        """All tagged images that are in the folder now, newest first."""
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT creative FROM files WHERE in_folder = 1 AND creative IS NOT NULL"
            ).fetchall()
        creatives = [Creative.model_validate_json(row["creative"]) for row in rows]
        return sorted(creatives, key=lambda creative: creative.created_time, reverse=True)

    def list_failures(self) -> list[dict[str, str]]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT name, error FROM files WHERE in_folder = 1 AND error IS NOT NULL"
            ).fetchall()
        return [dict(row) for row in rows]

    def save_creative(self, creative: Creative, content_hash: str) -> None:
        with self._connect() as connection:
            connection.execute(
                "INSERT OR REPLACE INTO files (file_id, name, content_hash, creative) "
                "VALUES (?, ?, ?, ?)",
                (creative.file_id, creative.name, content_hash, creative.model_dump_json()),
            )

    def save_failure(self, file_id: str, name: str, content_hash: str, error: str) -> None:
        """Count one more failed try. If the image content is new, the count starts again."""
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO files (file_id, name, content_hash, attempts, error)
                VALUES (?, ?, ?, 1, ?)
                ON CONFLICT (file_id) DO UPDATE SET
                    attempts = CASE WHEN content_hash = excluded.content_hash
                               THEN attempts + 1 ELSE 1 END,
                    name = excluded.name,
                    content_hash = excluded.content_hash,
                    error = excluded.error,
                    creative = NULL
                """,
                (file_id, name, content_hash, error),
            )

    def rename_file(self, file_id: str, name: str) -> None:
        """Change the name in both places. A failed image has no creative, so that stays empty."""
        with self._connect() as connection:
            connection.execute(
                "UPDATE files SET name = ?, creative = json_set(creative, '$.name', ?) "
                "WHERE file_id = ?",
                (name, name, file_id),
            )

    def reset_failures(self) -> None:
        with self._connect() as connection:
            connection.execute("UPDATE files SET attempts = 0 WHERE error IS NOT NULL")

    def mark_files_in_folder(self, file_ids: list[str]) -> None:
        with self._connect() as connection:
            connection.execute("UPDATE files SET in_folder = 0")
            connection.executemany(
                "UPDATE files SET in_folder = 1 WHERE file_id = ?",
                [(file_id,) for file_id in file_ids],
            )
