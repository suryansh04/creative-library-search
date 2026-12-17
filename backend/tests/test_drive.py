"""Checks how the app reads Google errors. It does not connect to Google."""

import json

import pytest
from googleapiclient.errors import HttpError
from httplib2 import Response

from app.drive import DriveError, DriveFileError, DriveFolder


class FakeRequest:
    def __init__(self, status: int, reason: str) -> None:
        details = {"error": {"code": status, "message": "no", "errors": [{"reason": reason}]}}
        self.error = HttpError(Response({"status": status}), json.dumps(details).encode())

    def execute(self, num_retries: int):
        raise self.error


class FakeFiles:
    def __init__(self, request: FakeRequest) -> None:
        self.request = request

    def get_media(self, **arguments) -> FakeRequest:
        return self.request

    def list(self, **arguments) -> FakeRequest:
        return self.request


def make_folder(status: int, reason: str) -> DriveFolder:
    folder = DriveFolder.__new__(DriveFolder)  # Skips the sign-in.
    folder._files = FakeFiles(FakeRequest(status, reason))
    folder._folder_id = "folder"
    return folder


@pytest.mark.parametrize(
    ("status", "reason"),
    [(404, "notFound"), (403, "cannotDownloadFile"), (403, "cannotDownloadAbusiveFile")],
)
def test_problem_with_one_file(status, reason):
    with pytest.raises(DriveFileError):
        make_folder(status, reason).download("1")


@pytest.mark.parametrize(
    ("status", "reason"),
    [(403, "userRateLimitExceeded"), (429, "rateLimitExceeded"), (500, "backendError")],
)
def test_problem_with_the_service(status, reason):
    with pytest.raises(DriveError):
        make_folder(status, reason).download("1")


def test_missing_folder_is_not_a_file_problem():
    with pytest.raises(DriveError):
        make_folder(404, "notFound").list_images()
