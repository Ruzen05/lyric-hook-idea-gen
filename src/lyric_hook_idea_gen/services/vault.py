"""SQLite persistence vault for saved lyric & hook concepts."""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from lyric_hook_idea_gen.models import HookConcept


class IdeaVault:
    """Saves generated hook ideas in SQLite for songwriting sessions."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS lyric_ideas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title_idea TEXT NOT NULL,
                    theme TEXT NOT NULL,
                    structure TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def save_concept(self, concept: HookConcept) -> HookConcept:
        now = datetime.now(UTC).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO lyric_ideas (title_idea, theme, structure, payload_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    concept.title_idea,
                    concept.theme.value,
                    concept.structure.value,
                    concept.model_dump_json(),
                    now,
                ),
            )
            idea_id = int(cur.lastrowid)
        return concept.model_copy(update={"id": idea_id})

    def list_concepts(self) -> list[HookConcept]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, payload_json FROM lyric_ideas ORDER BY id DESC"
            ).fetchall()
        results: list[HookConcept] = []
        for row in rows:
            data = json.loads(str(row["payload_json"]))
            data["id"] = int(row["id"])
            results.append(HookConcept.model_validate(data))
        return results
