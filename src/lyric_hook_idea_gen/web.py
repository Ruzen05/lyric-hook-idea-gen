"""FastAPI studio UI and REST API for lyric-hook-idea-gen."""

from __future__ import annotations

import html
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from lyric_hook_idea_gen.config import load_settings
from lyric_hook_idea_gen.models import (
    HookConcept,
    HookIdeaRequest,
    RhymeMatch,
    SongTheme,
    StructureName,
)
from lyric_hook_idea_gen.services.generator import (
    STRUCTURE_TEMPLATES,
    find_rhymes,
    generate_hook_concept,
)
from lyric_hook_idea_gen.services.vault import IdeaVault


def create_app(db_path: Path | str | None = None) -> FastAPI:
    """Create the FastAPI songwriting assistant app."""
    settings = load_settings(db_path=db_path)
    vault = IdeaVault(settings.db_path)
    app = FastAPI(title="Lyric & Hook Idea Generator", version="0.1.0")
    app.state.vault = vault

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/rhymes/{word}", response_model=list[RhymeMatch])
    def api_rhymes(word: str, limit: int = 8) -> list[RhymeMatch]:
        return find_rhymes(word, limit=limit)

    @app.get("/api/templates")
    def api_templates() -> dict[str, list[dict[str, object]]]:
        return {
            name.value: [spec.model_dump() for spec in specs]
            for name, specs in STRUCTURE_TEMPLATES.items()
        }

    @app.post("/api/generate", response_model=HookConcept)
    def api_generate(request: HookIdeaRequest, save: bool = True) -> HookConcept:
        concept = generate_hook_concept(request)
        if save:
            concept = vault.save_concept(concept)
        return concept

    @app.get("/api/ideas", response_model=list[HookConcept])
    def api_list_ideas() -> list[HookConcept]:
        return vault.list_concepts()

    @app.get("/", response_class=HTMLResponse)
    def studio_home() -> str:
        sample = generate_hook_concept(
            HookIdeaRequest(
                theme=SongTheme.LATE_NIGHT,
                structure=StructureName.POP_MODERN,
                seed=7,
            )
        )
        hook_html = "".join(
            f"<li>{html.escape(ln.text)} <small>({ln.syllables} syl, {ln.rhyme_group})</small></li>"
            for ln in sample.hook_lines
        )
        return (
            "<!doctype html><html><head><meta charset='utf-8'>"
            "<title>Lyric & Hook Idea Generator</title></head><body>"
            f"<h1>{html.escape(sample.title_idea)}</h1>"
            f"<p>Theme: {sample.theme.value} | Catchiness: {sample.catchiness_score}%</p>"
            f"<h2>Hook Concept</h2><ul>{hook_html}</ul>"
            "</body></html>"
        )

    return app
