"""Typer CLI for lyric-hook-idea-gen."""

from __future__ import annotations

from typing import Annotated

import typer
import uvicorn
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from lyric_hook_idea_gen.config import load_settings
from lyric_hook_idea_gen.models import HookIdeaRequest, SongTheme, StructureName
from lyric_hook_idea_gen.services.generator import (
    STRUCTURE_TEMPLATES,
    find_rhymes,
    generate_hook_concept,
)
from lyric_hook_idea_gen.services.vault import IdeaVault
from lyric_hook_idea_gen.web import create_app

app = typer.Typer(help="Generate song hooks, rhymes, and structure templates offline.")
console = Console()


@app.command("rhymes")
def rhymes(
    word: Annotated[str, typer.Argument(help="Target end-word to find rhymes for.")],
    limit: Annotated[int, typer.Option(help="Maximum rhyme suggestions.")] = 8,
) -> None:
    """List perfect and slant rhyme suggestions for a word."""
    matches = find_rhymes(word, limit=limit)
    table = Table(title=f"Rhyme Suggestions for '{word}'")
    table.add_column("Word")
    table.add_column("Type")
    table.add_column("Syllables", justify="right")
    for m in matches:
        table.add_row(m.word, m.rhyme_type, str(m.syllables))
    console.print(table)


@app.command("templates")
def templates() -> None:
    """Display built-in song arrangement templates."""
    for name, specs in STRUCTURE_TEMPLATES.items():
        console.print(f"[bold cyan]{name.value}[/bold cyan]")
        for s in specs:
            console.print(
                f"  - {s.name}: {s.bars} bars | {s.rhyme_scheme} | ~{s.target_syllables} syl/line"
            )


@app.command("generate")
def generate(
    theme: Annotated[SongTheme, typer.Option(help="Mood & motif theme.")] = SongTheme.LATE_NIGHT,
    structure: Annotated[
        StructureName, typer.Option(help="Song arrangement template.")
    ] = StructureName.POP_MODERN,
    rhyme_scheme: Annotated[str, typer.Option(help="AABB | ABAB | ABCB")] = "ABAB",
    bpm: Annotated[int, typer.Option(help="Track tempo in BPM.")] = 105,
    seed: Annotated[int | None, typer.Option(help="Deterministic RNG seed.")] = None,
    save: Annotated[bool, typer.Option(help="Persist idea into SQLite vault.")] = True,
    db: Annotated[str | None, typer.Option(help="SQLite database path.")] = None,
) -> None:
    """Generate a rhymed chorus hook + verse draft."""
    concept = generate_hook_concept(
        HookIdeaRequest(
            theme=theme,
            structure=structure,
            rhyme_scheme=rhyme_scheme,
            bpm=bpm,
            seed=seed,
        )
    )
    if save:
        settings = load_settings(db_path=db)
        concept = IdeaVault(settings.db_path).save_concept(concept)

    lines = "\n".join(
        f"[{ln.rhyme_group} | {ln.syllables} syl] {ln.text}" for ln in concept.hook_lines
    )
    panel_title = f"{concept.title_idea} ({concept.theme.value}, Score {concept.catchiness_score}%)"
    console.print(Panel(lines, title=panel_title))


@app.command("serve")
def serve(
    host: Annotated[str, typer.Option(help="Bind host.")] = "127.0.0.1",
    port: Annotated[int, typer.Option(help="Bind port.")] = 8000,
    db: Annotated[str | None, typer.Option(help="SQLite database path.")] = None,
) -> None:
    """Run the FastAPI songwriting assistant server."""
    uvicorn.run(create_app(db_path=db), host=host, port=port)
