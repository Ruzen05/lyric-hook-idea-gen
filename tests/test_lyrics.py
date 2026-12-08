"""Tests for rhyme matching, syllable counting, hook generation, CLI, and API."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
from typer.testing import CliRunner

from lyric_hook_idea_gen.cli import app as cli_app
from lyric_hook_idea_gen.services.generator import count_syllables, find_rhymes
from lyric_hook_idea_gen.web import create_app


def test_rhyme_and_syllable_engine() -> None:
    assert count_syllables("midnight glow") >= 3
    matches = find_rhymes("night")
    words = {m.word for m in matches}
    assert "light" in words
    assert "bright" in words


def test_cli_and_api_hook_generation(tmp_path: Path) -> None:
    db_file = tmp_path / "ideas.db"
    runner = CliRunner()
    res = runner.invoke(
        cli_app,
        [
            "generate",
            "--theme",
            "hustle",
            "--rhyme-scheme",
            "AABB",
            "--seed",
            "11",
            "--db",
            str(db_file),
        ],
    )
    assert res.exit_code == 0, res.output

    client = TestClient(create_app(db_path=db_file))
    assert client.get("/health").json() == {"status": "ok"}
    resp = client.post(
        "/api/generate",
        json={"theme": "euphoria", "structure": "trap_hook_first", "rhyme_scheme": "ABAB"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["hook_lines"]) == 4
    assert data["catchiness_score"] >= 55.0
    assert len(client.get("/api/ideas").json()) >= 2
