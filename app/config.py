"""Runtime settings. Every value comes from environment variables only."""
from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_SCHEMA = "podcast_stats"
MAX_RANGE_DAYS = 366


@dataclass(frozen=True)
class Settings:
    database_url: str
    db_schema: str


def load_settings() -> Settings:
    """Read settings from the process environment.

    PODCAST_DATABASE_URL is required; PODCAST_DB_SCHEMA defaults to podcast_stats.
    No credential is ever read from a file or hard coded.
    """
    url = os.environ.get("PODCAST_DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError("PODCAST_DATABASE_URL is not set")
    schema = os.environ.get("PODCAST_DB_SCHEMA", "").strip() or DEFAULT_SCHEMA
    return Settings(database_url=url, db_schema=schema)
