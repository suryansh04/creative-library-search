"""Settings and fixed values. Keys come from the .env file in the project folder."""

from pathlib import Path

from pydantic import Field, FilePath, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_DIR / "data" / "library.db"
THUMBNAILS_DIR = PROJECT_DIR / "data" / "thumbnails"
FRONTEND_DIR = PROJECT_DIR / "frontend" / "dist"

CLAUDE_MODEL = "claude-haiku-5-5"
CHECK_INTERVAL_SECONDS = 30
MAX_TAG_ATTEMPTS = 3


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_DIR / ".env", extra="ignore")

    anthropic_api_key: SecretStr = Field(min_length=1)
    google_key_file: FilePath
    drive_folder_id: str = Field(min_length=1)


def load_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as error:
        problems = "\n".join(
            f"- {str(problem['loc'][0]).upper()}: {problem['msg']}" for problem in error.errors()
        )
        # "from None" hides the original error, because it can show a key value.
        raise SystemExit(f"Correct these settings in {PROJECT_DIR / '.env'}:\n{problems}") from None
