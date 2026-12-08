# Lyric & Hook Idea Generator

[![CI](https://github.com/Ruzen05/lyric-hook-idea-gen/actions/workflows/ci.yml/badge.svg)](https://github.com/Ruzen05/lyric-hook-idea-gen/actions/workflows/ci.yml)

An offline songwriting studio for generating rhymed chorus hooks, verse prompts, phonetic/slant rhyme matches, syllable-balanced meter scores, and song structure blueprints (`pop_modern`, `classic_aaba`, `trap_hook_first`), backed by SQLite, FastAPI, and a Rich CLI.

## Architecture

```mermaid
flowchart LR
    Prompt[Theme + BPM + Rhyme Scheme] --> Engine[Phonetic Rhyme & Imagery Engine]
    Engine --> Meter[Syllable Counter & Catchiness Scorer]
    Engine --> Struct[Arrangement Template Planner]
    Meter --> Vault[SQLite IdeaVault & FastAPI/CLI]
```

## Quickstart

```bash
uv sync --dev
uv run lyric-gen rhymes night
uv run lyric-gen generate --theme late_night --rhyme-scheme ABAB --bpm 108 --seed 42
```

## Development

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
```

## License

MIT
