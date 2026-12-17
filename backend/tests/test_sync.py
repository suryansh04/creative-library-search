from datetime import date

import pytest

from app.claude import ClaudeAnswer, ClaudeAnswerError, ClaudeUnavailableError
from app.database import Database
from app.drive import DriveError, DriveFile, DriveFileError
from app.sync import LibrarySync
from tests.conftest import make_tags
from tests.test_images import make_png


class FakeFolder:
    def __init__(self) -> None:
        self.files: list[DriveFile] = []

    def add(self, name: str, file_id: str = "1", content_hash: str = "hash-1") -> None:
        self.files = [file for file in self.files if file.file_id != file_id]
        self.files.append(
            DriveFile(
                id=file_id,
                name=name,
                webViewLink="https://drive.example/file",
                createdTime="2026-04-17T09:00:00Z",
                modifiedTime="2026-03-02T09:00:00Z",
                md5Checksum=content_hash,
            )
        )

    def list_images(self) -> list[DriveFile]:
        return self.files

    def download(self, file_id: str) -> bytes:
        return make_png((941, 1672))


class FakeTagger:
    def __init__(self) -> None:
        self.calls = 0
        self.error: Exception | None = None

    def __call__(self, jpeg: bytes) -> ClaudeAnswer:
        self.calls += 1
        if self.error:
            raise self.error
        tags = make_tags(class_day=5, class_month=3, class_weekday="Thursday")
        return ClaudeAnswer(tags, input_tokens=100, output_tokens=50)


@pytest.fixture
def folder():
    return FakeFolder()


@pytest.fixture
def tagger():
    return FakeTagger()


@pytest.fixture
def sync(folder, tagger, tmp_path):
    return LibrarySync(folder, Database(tmp_path / "library.db"), tagger, tmp_path / "thumbnails")


def test_new_image_is_tagged_one_time(sync, folder, tagger):
    folder.add("image (1).png")
    sync.run()
    sync.run()

    [creative] = sync.database.list_creatives()
    assert tagger.calls == 1
    assert creative.shape == "9:16"
    assert creative.file_date == date(2026, 3, 2)
    assert creative.class_date == date(2026, 3, 5)
    assert creative.class_year_is_estimated
    assert (sync.thumbnails_dir / "1.jpg").exists()


def test_new_name_needs_no_new_tags(sync, folder, tagger):
    folder.add("old.png")
    sync.run()
    folder.add("new.png")
    sync.run()
    assert [creative.name for creative in sync.database.list_creatives()] == ["new.png"]
    assert tagger.calls == 1


def test_new_content_gets_new_tags(sync, folder, tagger):
    folder.add("image.png")
    sync.run()
    folder.add("image.png", content_hash="hash-2")
    sync.run()
    assert tagger.calls == 2


def test_removed_image_is_hidden_and_comes_back_free(sync, folder, tagger):
    folder.add("image.png")
    sync.run()
    files, folder.files = folder.files, []
    sync.run()
    assert sync.database.list_creatives() == []
    folder.files = files
    sync.run()
    assert len(sync.database.list_creatives()) == 1
    assert tagger.calls == 1


def test_bad_image_stops_after_three_tries(sync, folder, tagger):
    folder.add("bad.png")
    tagger.error = ClaudeAnswerError("no answer")
    for _ in range(5):
        sync.run()
    assert tagger.calls == 3
    assert sync.database.list_failures() == [{"name": "bad.png", "error": "no answer"}]

    sync.database.reset_failures()
    tagger.error = None
    sync.run()
    assert len(sync.database.list_creatives()) == 1
    assert sync.database.list_failures() == []


def test_one_bad_image_does_not_block_the_next(sync, folder, monkeypatch):
    folder.add("broken.png", file_id="1")
    folder.add("good.png", file_id="2")
    good_image = make_png((100, 100))
    monkeypatch.setattr(folder, "download", lambda id: b"broken" if id == "1" else good_image)
    sync.run()
    assert [creative.name for creative in sync.database.list_creatives()] == ["good.png"]


def test_one_locked_file_does_not_block_the_next(sync, folder, monkeypatch):
    folder.add("locked.png", file_id="1")
    folder.add("good.png", file_id="2")

    def download(file_id):
        if file_id == "1":
            raise DriveFileError("no download")
        return make_png((100, 100))

    monkeypatch.setattr(folder, "download", download)
    sync.run()
    assert [creative.name for creative in sync.database.list_creatives()] == ["good.png"]
    assert sync.database.list_failures() == [{"name": "locked.png", "error": "no download"}]


def test_drive_failure_does_not_count_as_a_try(sync, folder, monkeypatch):
    folder.add("image.png")
    with monkeypatch.context() as broken:
        broken.setattr(
            folder, "download", lambda file_id: (_ for _ in ()).throw(DriveError("down"))
        )
        for _ in range(5):
            with pytest.raises(DriveError):
                sync.run()
    sync.run()
    assert len(sync.database.list_creatives()) == 1


def test_failed_image_shows_its_new_name(sync, folder, tagger):
    folder.add("old.png")
    tagger.error = ClaudeAnswerError("no answer")
    for _ in range(3):
        sync.run()
    folder.add("new.png")
    sync.run()
    assert sync.database.list_failures() == [{"name": "new.png", "error": "no answer"}]
    assert tagger.calls == 3


def test_service_failure_does_not_count_as_a_try(sync, folder, tagger):
    folder.add("image.png")
    tagger.error = ClaudeUnavailableError("no credit")
    for _ in range(5):
        with pytest.raises(ClaudeUnavailableError):
            sync.run()
    tagger.error = None
    sync.run()
    assert len(sync.database.list_creatives()) == 1
