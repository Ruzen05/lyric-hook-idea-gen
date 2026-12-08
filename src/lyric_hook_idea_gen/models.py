"""Domain schemas for lyric concepts, rhymes, and song structures."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class SongTheme(StrEnum):
    """Curated lyrical mood & motif presets."""

    LATE_NIGHT = "late_night"
    HUSTLE = "hustle"
    HEARTBREAK = "heartbreak"
    EUPHORIA = "euphoria"


class StructureName(StrEnum):
    """Song arrangement templates."""

    POP_MODERN = "pop_modern"
    CLASSIC_AABA = "classic_aaba"
    TRAP_HOOK_FIRST = "trap_hook_first"


class SongSectionSpec(BaseModel):
    """Blueprint specification for one song section."""

    name: str
    bars: int
    rhyme_scheme: str
    target_syllables: int
    energy: str


class RhymeMatch(BaseModel):
    """Candidate rhyme match with similarity kind."""

    word: str
    rhyme_type: str
    syllables: int


class HookIdeaRequest(BaseModel):
    """Parameters for generating lyric hooks and section drafts."""

    theme: SongTheme = SongTheme.LATE_NIGHT
    structure: StructureName = StructureName.POP_MODERN
    rhyme_scheme: str = Field(default="ABAB", pattern="^(AABB|ABAB|ABCB)$")
    bpm: int = Field(default=105, ge=50, le=200)
    seed: int | None = None


class LyricLine(BaseModel):
    """Single generated line with meter & end-word metadata."""

    text: str
    syllables: int
    end_word: str
    rhyme_group: str


class HookConcept(BaseModel):
    """Complete generated hook, verse draft, and structure roadmap."""

    id: int | None = None
    theme: SongTheme
    structure: StructureName
    title_idea: str
    hook_lines: list[LyricLine]
    verse_lines: list[LyricLine]
    catchiness_score: float
    blueprint: list[SongSectionSpec]
