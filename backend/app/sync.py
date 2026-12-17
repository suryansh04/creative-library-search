"""Compares the Drive folder with the database and tags what is new."""

import logging
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from app.claude import ClaudeAnswer, ClaudeAnswerError
from app.config import MAX_TAG_ATTEMPTS
from app.database import Database
from app.dates import find_class_date, find_file_date
from app.drive import DriveFile, DriveFolder
from app.images import ImageError, make_claude_copy, measure_shape, open_image, save_thumbnail
from app.models import Creative, ImageTags

logger = logging.getLogger(__name__)


@dataclass
class LibrarySync:
    folder: DriveFolder
    database: Database
    tag_image: Callable[[bytes], ClaudeAnswer[ImageTags]]
    thumbnails_dir: Path

    def run(self) -> None:
        files = self.folder.list_images()
        self.database.mark_files_in_folder([file.file_id for file in files])
        for file in files:
            saved = self.database.find_file(file.file_id)
            if _needs_tags(file, saved):
                self._tag_file(file)
            elif saved["creative"] and saved["name"] != file.name:
                self._rename(file, Creative.model_validate_json(saved["creative"]))

    def _rename(self, file: DriveFile, creative: Creative) -> None:
        renamed = creative.model_copy(update={"name": file.name})
        self.database.save_creative(renamed, file.content_hash)

    def _tag_file(self, file: DriveFile) -> None:
        # Only a problem with this one image counts as a failed try. If Drive or Claude is down,
        # the error stops this check, and the next check tries again.
        content = self.folder.download(file.file_id)
        try:
            image = open_image(content)
            answer = self.tag_image(make_claude_copy(image))
        except (ImageError, ClaudeAnswerError) as error:
            logger.warning("Could not tag %s: %s", file.name, error)
            self.database.save_failure(file.file_id, file.name, file.content_hash, str(error))
            return

        tags = answer.value
        file_date = find_file_date(file.created_time, file.modified_time)
        class_date, class_year_is_estimated = find_class_date(
            tags.class_day, tags.class_month, tags.class_weekday, tags.class_year, file_date
        )
        creative = Creative(
            **file.model_dump(exclude={"content_hash"}),
            file_date=file_date,
            shape=measure_shape(*image.size),
            tags=tags,
            class_date=class_date,
            class_year_is_estimated=class_year_is_estimated,
            tagged_at=datetime.now(UTC),
            input_tokens=answer.input_tokens,
            output_tokens=answer.output_tokens,
        )
        save_thumbnail(image, self.thumbnails_dir / f"{file.file_id}.jpg")
        self.database.save_creative(creative, file.content_hash)
        logger.info("Tagged %s", file.name)


def _needs_tags(file: DriveFile, saved: sqlite3.Row | None) -> bool:
    if saved is None or saved["content_hash"] != file.content_hash:
        return True
    return saved["creative"] is None and saved["attempts"] < MAX_TAG_ATTEMPTS
