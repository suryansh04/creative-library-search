"""The only module that talks to Google Drive."""

from datetime import datetime
from pathlib import Path

from google.auth.exceptions import GoogleAuthError
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import Error as GoogleApiError
from googleapiclient.errors import HttpError
from httplib2 import HttpLib2Error
from pydantic import BaseModel, Field

READ_ONLY_SCOPE = "https://www.googleapis.com/auth/drive.readonly"
IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"]
FILE_FIELDS = "id, name, webViewLink, createdTime, modifiedTime, md5Checksum"


class DriveError(Exception):
    """Google Drive did not give us what we asked for."""


class DriveFileError(Exception):
    """Drive works, but it does not let us download this one file."""


class DriveFile(BaseModel):
    file_id: str = Field(validation_alias="id")
    name: str
    link: str = Field(validation_alias="webViewLink")
    created_time: datetime = Field(validation_alias="createdTime")
    modified_time: datetime = Field(validation_alias="modifiedTime")
    content_hash: str = Field(validation_alias="md5Checksum")


class DriveFolder:
    def __init__(self, key_file: Path, folder_id: str) -> None:
        credentials = Credentials.from_service_account_file(key_file, scopes=[READ_ONLY_SCOPE])
        service = build("drive", "v3", credentials=credentials, cache_discovery=False)
        self._files = service.files()
        self._folder_id = folder_id

    def list_images(self) -> list[DriveFile]:
        types = " or ".join(f"mimeType = '{image_type}'" for image_type in IMAGE_TYPES)
        request = self._files.list(
            q=f"'{self._folder_id}' in parents and trashed = false and ({types})",
            fields=f"nextPageToken, files({FILE_FIELDS})",
            pageSize=1000,
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
        )
        images: list[DriveFile] = []
        while request is not None:
            response = _send_request(request)
            images += [DriveFile.model_validate(file) for file in response["files"]]
            request = self._files.list_next(request, response)
        return images

    def download(self, file_id: str) -> bytes:
        try:
            return _send_request(self._files.get_media(fileId=file_id, supportsAllDrives=True))
        except DriveError as error:
            if _is_file_problem(error.__cause__):
                raise DriveFileError(f"Cannot download the file: {error}") from error
            raise


def _is_file_problem(error: BaseException | None) -> bool:
    # Google also uses 403 when the app sends too many requests. That is not a file problem.
    return (
        isinstance(error, HttpError)
        and error.status_code in (403, 404)
        and "LimitExceeded" not in str(error)
    )


def _send_request(request):
    try:
        return request.execute(num_retries=2)
    except (GoogleApiError, GoogleAuthError, HttpLib2Error, OSError) as error:
        raise DriveError(f"Google Drive error: {error}") from error
