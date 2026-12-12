"""Deterministic pronunciation substitutions for Hindi/Hinglish TTS scripts."""

from __future__ import annotations

import re
from collections.abc import Mapping


def validate_pronunciation_lexicon(lexicon: object) -> dict[str, str]:
    """Validate a mapping of written forms to spoken forms."""
    if not isinstance(lexicon, dict):
        raise ValueError("Pronunciation lexicon must be a JSON object.")
    cleaned: dict[str, str] = {}
    for written, spoken in lexicon.items():
        if not isinstance(written, str) or not written.strip():
            raise ValueError("Pronunciation entries need non-empty written forms.")
        if not isinstance(spoken, str) or not spoken.strip():
            raise ValueError(f"Pronunciation for {written!r} must be a non-empty string.")
        cleaned[written.strip()] = spoken.strip()
    return cleaned


def apply_pronunciation_lexicon(
    text: str, lexicon: Mapping[str, str]
) -> tuple[str, dict[str, int]]:
    """Apply longest-first, case-insensitive substitutions without partial Latin-word matches.

    Returns the TTS-ready text and counts keyed by the configured written form.
    Devanagari entries are matched literally; Latin terms are protected by
    ASCII alphanumeric boundaries (so 'AI' will not alter 'paid').
    """
    if not isinstance(text, str):
        raise TypeError("Pronunciation input must be text.")
    entries = validate_pronunciation_lexicon(dict(lexicon))
    if not entries or not text:
        return text, {}

    ordered = sorted(entries, key=len, reverse=True)
    alternatives = "|".join(re.escape(key) for key in ordered)
    pattern = re.compile(
        rf"(?<![A-Za-z0-9])(?:{alternatives})(?![A-Za-z0-9])",
        re.IGNORECASE,
    )
    canonical = {key.casefold(): key for key in entries}
    counts: dict[str, int] = {}

    def replace(match: re.Match[str]) -> str:
        key = canonical[match.group(0).casefold()]
        counts[key] = counts.get(key, 0) + 1
        return entries[key]

    return pattern.sub(replace, text), counts
