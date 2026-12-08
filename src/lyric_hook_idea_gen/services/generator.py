"""Offline phonetic rhyme finder, syllable counter, and song hook generator."""

from __future__ import annotations

import random
import re

from lyric_hook_idea_gen.models import (
    HookConcept,
    HookIdeaRequest,
    LyricLine,
    RhymeMatch,
    SongSectionSpec,
    SongTheme,
    StructureName,
)

# Tail vowel-consonant phoneme groups for exact & slant rhyme discovery
RHYME_FAMILIES: dict[str, list[str]] = {
    "ait": ["night", "light", "bright", "flight", "sight", "midnight", "spotlight", "tight"],
    "eim": ["name", "flame", "frame", "game", "same", "blame", "claim", "aim"],
    "oun": ["alone", "phone", "stone", "tone", "throne", "zone", "known", "own"],
    "ai": ["sky", "high", "fly", "goodbye", "lie", "sigh", "try", "why"],
    "ou": ["glow", "slow", "flow", "know", "show", "shadow", "below", "go"],
    "art": ["heart", "start", "apart", "part", "chart", "spark", "dark"],
    "iin": ["dream", "screen", "scene", "seen", "clean", "machine", "between"],
    "aid": ["fade", "shade", "made", "stay", "away", "grey", "play", "day"],
    "aind": ["mind", "find", "behind", "blind", "kind", "rewind", "grind"],
    "un": ["run", "sun", "done", "one", "none", "begun", "won"],
}

THEME_IMAGERY: dict[SongTheme, dict[str, list[str]]] = {
    SongTheme.LATE_NIGHT: {
        "titles": ["Neon Rearview", "3AM Static", "Dashboard Glow", "Midnight Echo"],
        "openers": [
            "City lights blur across the glass",
            "Dashboard humming on an empty street",
            "Headlights cutting through the silver haze",
            "Shadows stretching past the corner sign",
            "Radio playing what we left unsaid",
            "Raindrops tracing lines down the pane",
        ],
        "hooks": [
            "We keep chasing every neon",
            "Turn the static into gold at",
            "Hold the rhythm till the morning",
            "Leave the silence in the rearview",
        ],
        "rhyme_keys": ["ait", "ou", "oun", "iin"],
    },
    SongTheme.HUSTLE: {
        "titles": ["No Days Off", "Concrete Crown", "Built From Static", "Overtime Gold"],
        "openers": [
            "Clocking hours while the city sleeps",
            "Every blueprint written in the dark",
            "Footsteps heavy on the concrete stairs",
            "Pressure turning gravel into steel",
            "Small room dreams with a rooftop view",
            "Checking numbers till the sun breaks through",
        ],
        "hooks": [
            "Started quiet now we own the",
            "Put the work into the vision",
            "Never folding when the odds get",
            "Building empires out of midnight",
        ],
        "rhyme_keys": ["aind", "eim", "ait", "un"],
    },
    SongTheme.HEARTBREAK: {
        "titles": ["Paper Promises", "Echo In The Hall", "Half A Melody", "Cold Coffee"],
        "openers": [
            "Two cups sitting on the kitchen shelf",
            "Voice note hanging on the final word",
            "Polaroid fading in a jacket pocket",
            "Empty passenger seat beside me now",
            "Hallway quiet where your laugh once stayed",
            "Keys still hanging by the painted door",
        ],
        "hooks": [
            "How did summer turn so cold",
            "Every corner brings your ghost",
            "Tore the pages out of our",
            "Still rehearsing what I should",
        ],
        "rhyme_keys": ["oun", "art", "aid", "ai"],
    },
    SongTheme.EUPHORIA: {
        "titles": ["Strobe & Sky", "Gravity Off", "Electric Pulse", "Summer Frequency"],
        "openers": [
            "Bassline rising through the wooden floor",
            "Hands up catching every laser beam",
            "Rooftop breeze on a Saturday high",
            "Speakers shaking off the heavy week",
            "Laughter spilling out into the street",
            "Heartbeat locked into the synthesizer",
        ],
        "hooks": [
            "Spin the dial till we touch the",
            "Lose the gravity and let it",
            "Nothing fading when we own the",
            "Feel the color rushing through the",
        ],
        "rhyme_keys": ["ai", "ou", "ait", "iin"],
    },
}

STRUCTURE_TEMPLATES: dict[StructureName, list[SongSectionSpec]] = {
    StructureName.POP_MODERN: [
        SongSectionSpec(
            name="Verse 1", bars=8, rhyme_scheme="ABAB", target_syllables=9, energy="medium"
        ),
        SongSectionSpec(
            name="Pre-Chorus", bars=4, rhyme_scheme="AABB", target_syllables=8, energy="rising"
        ),
        SongSectionSpec(
            name="Chorus / Hook", bars=8, rhyme_scheme="ABAB", target_syllables=7, energy="peak"
        ),
        SongSectionSpec(
            name="Verse 2", bars=8, rhyme_scheme="ABAB", target_syllables=9, energy="medium"
        ),
        SongSectionSpec(
            name="Bridge", bars=4, rhyme_scheme="ABCB", target_syllables=8, energy="contrast"
        ),
        SongSectionSpec(
            name="Final Chorus", bars=8, rhyme_scheme="ABAB", target_syllables=7, energy="peak"
        ),
    ],
    StructureName.CLASSIC_AABA: [
        SongSectionSpec(
            name="A1 (Main)", bars=8, rhyme_scheme="AABB", target_syllables=8, energy="steady"
        ),
        SongSectionSpec(
            name="A2 (Variation)",
            bars=8,
            rhyme_scheme="AABB",
            target_syllables=8,
            energy="steady",
        ),
        SongSectionSpec(
            name="B (Bridge)", bars=8, rhyme_scheme="ABCB", target_syllables=9, energy="lift"
        ),
        SongSectionSpec(
            name="A3 (Refrain)", bars=8, rhyme_scheme="AABB", target_syllables=8, energy="resolve"
        ),
    ],
    StructureName.TRAP_HOOK_FIRST: [
        SongSectionSpec(
            name="Intro", bars=4, rhyme_scheme="AABB", target_syllables=6, energy="sparse"
        ),
        SongSectionSpec(
            name="Hook", bars=8, rhyme_scheme="AABB", target_syllables=7, energy="peak"
        ),
        SongSectionSpec(
            name="Verse 1", bars=16, rhyme_scheme="ABAB", target_syllables=10, energy="driving"
        ),
        SongSectionSpec(
            name="Hook", bars=8, rhyme_scheme="AABB", target_syllables=7, energy="peak"
        ),
        SongSectionSpec(
            name="Outro", bars=4, rhyme_scheme="AABB", target_syllables=6, energy="fade"
        ),
    ],
}


def count_syllables(text: str) -> int:
    """Estimate English syllable count heuristically for lyrical meter checking."""
    words = re.findall(r"[a-zA-Z]+", text.lower())
    if not words:
        return 0
    total = 0
    for word in words:
        cleaned = re.sub(r"(?:es|ed|e)$", "", word) if len(word) > 3 else word
        groups = re.findall(r"[aeiouy]+", cleaned)
        total += max(1, len(groups))
    return total


def find_rhymes(word: str, limit: int = 8) -> list[RhymeMatch]:
    """Find exact family and phonetic tail matches for a prompt word."""
    target = re.sub(r"[^a-z]", "", word.lower())
    if not target:
        return []

    seen: set[str] = {target}
    matches: list[RhymeMatch] = []

    # First check curated rhyme families
    for group_words in RHYME_FAMILIES.values():
        if target in group_words or any(target.endswith(w[-3:]) for w in group_words if len(w) > 3):
            for candidate in group_words:
                if candidate not in seen:
                    seen.add(candidate)
                    rtype = "perfect" if candidate[-2:] == target[-2:] else "slant"
                    matches.append(
                        RhymeMatch(
                            word=candidate,
                            rhyme_type=rtype,
                            syllables=count_syllables(candidate),
                        )
                    )

    # Fallback suffix matching across vocabulary
    suffix = target[-2:] if len(target) >= 2 else target
    for group_words in RHYME_FAMILIES.values():
        for candidate in group_words:
            if candidate not in seen and candidate.endswith(suffix):
                seen.add(candidate)
                matches.append(
                    RhymeMatch(
                        word=candidate,
                        rhyme_type="suffix",
                        syllables=count_syllables(candidate),
                    )
                )
    return matches[:limit]


def generate_hook_concept(request: HookIdeaRequest) -> HookConcept:
    """Generate a rhymed hook, verse lines, and meter/catchiness score."""
    rng = random.Random(request.seed)
    theme_data = THEME_IMAGERY[request.theme]
    rhyme_keys = theme_data["rhyme_keys"]
    group_a_words = rng.sample(RHYME_FAMILIES[rhyme_keys[0]], k=4)
    group_b_words = rng.sample(RHYME_FAMILIES[rhyme_keys[1]], k=4)
    group_c_words = rng.sample(RHYME_FAMILIES[rhyme_keys[2]], k=2)

    scheme_chars = list(request.rhyme_scheme)

    def _pick_end(label: str, idx: int) -> str:
        if label == "A":
            return group_a_words[idx % len(group_a_words)]
        if label == "B":
            return group_b_words[idx % len(group_b_words)]
        return group_c_words[idx % len(group_c_words)]

    hook_prompts = rng.sample(theme_data["hooks"], k=len(scheme_chars))
    hook_lines: list[LyricLine] = []
    for i, label in enumerate(scheme_chars):
        end_w = _pick_end(label, i)
        line_text = f"{hook_prompts[i]} {end_w}"
        hook_lines.append(
            LyricLine(
                text=line_text,
                syllables=count_syllables(line_text),
                end_word=end_w,
                rhyme_group=label,
            )
        )

    verse_prompts = rng.sample(theme_data["openers"], k=4)
    verse_lines: list[LyricLine] = []
    for i, label in enumerate(scheme_chars):
        end_w = _pick_end(label, i + 2)
        line_text = f"{verse_prompts[i]}, chasing {end_w}"
        verse_lines.append(
            LyricLine(
                text=line_text,
                syllables=count_syllables(line_text),
                end_word=end_w,
                rhyme_group=label,
            )
        )

    # Catchiness heuristic rewards compact hook syllable variance & rhythmic tempo alignment
    hook_sylls = [ln.syllables for ln in hook_lines]
    spread = max(hook_sylls) - min(hook_sylls)
    ideal_len = 8 if request.bpm <= 115 else 7
    avg_diff = abs(sum(hook_sylls) / len(hook_sylls) - ideal_len)
    score = round(max(55.0, min(99.0, 96.0 - spread * 3.5 - avg_diff * 4.0)), 1)

    return HookConcept(
        theme=request.theme,
        structure=request.structure,
        title_idea=rng.choice(theme_data["titles"]),
        hook_lines=hook_lines,
        verse_lines=verse_lines,
        catchiness_score=score,
        blueprint=STRUCTURE_TEMPLATES[request.structure],
    )
