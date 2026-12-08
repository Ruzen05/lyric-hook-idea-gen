"""Configuration settings for lyric-hook-idea-gen."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Application settings."""

    db_path: Path
    default_theme: str


def load_settings(db_path: str | Path | None = None) -> Settings:
    """Load database path and theme defaults."""
    load_dotenv()
    raw_db = db_path or os.getenv("LYRICGEN_DB_PATH", "data/lyric_ideas.db")
    theme = os.getenv("LYRICGEN_DEFAULT_THEME", "late_night")
    return Settings(db_path=Path(raw_db), default_theme=theme)
