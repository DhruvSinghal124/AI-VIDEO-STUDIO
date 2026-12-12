"""Reference-aware automatic visual style routing.

The router selects a reference-derived art direction from the 24 documented profiles,
then maps it to a currently executable renderer preset. It deliberately distinguishes
an art-direction match from a fully implemented rendering backend.
"""
from __future__ import annotations

import re
from typing import Any

# profile_id, display name, topic cues, executable fallback
PROFILES: tuple[tuple[str, str, tuple[str, ...], str], ...] = (
    ("STYLE-01", "Lamp-lit Diary", ("romance", "memory", "friendship", "diary", "love", "nostalgia"), "storybook"),
    ("STYLE-02", "Folk Puppet Epic", ("mythology", "folk tale", "devotional", "legend", "epic"), "cutout_puppet"),
    ("STYLE-03", "3D Brand Story", ("product", "startup", "brand", "family", "advertisement", "ad"), "chibi"),
    ("STYLE-04", "Paper Mohalla", ("city", "mohalla", "shayari", "poetry", "urban", "neighborhood"), "paper_atlas"),
    ("STYLE-05", "Kinetic Poetry Night", ("motivation", "moral", "poem", "poetry", "inspiration"), "suspense"),
    ("STYLE-06", "Toy-board Nostalgia", ("childhood", "toy", "game", "school days", "memory"), "storybook"),
    ("STYLE-07", "Explainer Mascot", ("science", "psychology", "explain", "how does", "facts", "education"), "clean_tech"),
    ("STYLE-08", "Vaidya's Clinic", ("wellness", "health", "clinic", "doctor", "ayurveda"), "storybook"),
    ("STYLE-09", "Shopkeeper Explainer", ("shop", "business", "qr", "payment", "retail", "local business"), "clean_tech"),
    ("STYLE-10", "Surya Rath Katha", ("festival", "calendar", "sun", "surya", "mythological"), "cel_epic"),
    ("STYLE-11", "Jaipur Hotel SaaS Story", ("hotel", "hospitality", "saas", "founder", "booking"), "chibi"),
    ("STYLE-12", "Night Drive Family Mystery", ("mystery", "suspense", "thriller", "secret", "family mystery", "night"), "suspense"),
    ("STYLE-13", "Expressive Cutout Puppets", ("court", "dialogue", "debate", "conversation", "gesture"), "cutout_puppet"),
    ("STYLE-14", "Luminous 2.5D Temple Diorama", ("temple", "devotion", "divine", "spiritual", "mythology"), "cel_epic"),
    ("STYLE-15", "Painterly Illustrated Storybook", ("emotional", "reflective", "life lesson", "relationship"), "storybook"),
    ("STYLE-16", "Cinematic Cel-Shaded 2D Epic", ("hero", "battle", "action", "warrior", "adventure"), "cel_epic"),
    ("STYLE-17", "Minimal Chibi Cartoon", ("family", "kids", "children", "funny", "comedy"), "chibi"),
    ("STYLE-18", "16-Bit Pixel-Art Mythology", ("retro", "pixel", "gaming", "video game"), "pixel_art"),
    ("STYLE-19", "Deep Dive 3D Explainer", ("human body", "brain", "space", "biology", "anatomy", "macro"), "clean_tech"),
    ("STYLE-20", "Night File 3D Mystery", ("investigation", "crime", "evidence", "documented", "true story"), "suspense"),
    ("STYLE-21", "Inside Out Flat 2D", ("inside the body", "process", "mechanism", "simple science"), "clean_tech"),
    ("STYLE-22", "Stick Story Survival", ("survival", "safety", "emergency", "tips", "how to"), "cutout_puppet"),
    ("STYLE-23", "Paper Atlas History", ("history", "historical", "timeline", "map", "disaster"), "paper_atlas"),
    ("STYLE-24", "Tall Tale Hybrid", ("funny true story", "humorous", "weird", "unexpected incident"), "storybook"),
)


def select_reference_style(topic: str, plan: dict[str, Any] | None = None) -> dict[str, Any]:
    """Choose the strongest reference profile using topic/story semantic cue matching.

    The returned renderer preset is executable today; the reference profile is
    art direction only. Ties are stable by catalogue order for reproducibility.
    """
    text = " ".join([
        topic,
        str((plan or {}).get("title", "")),
        str((plan or {}).get("hook", "")),
        str((plan or {}).get("description", "")),
        " ".join(str(x) for x in (plan or {}).get("beats", [])),
    ]).casefold()
    tokens = set(re.findall(r"[a-z0-9]+", text))
    scored: list[tuple[int, int, tuple[str, str, tuple[str, ...], str]]] = []
    for index, profile in enumerate(PROFILES):
        score = 0
        for cue in profile[2]:
            cue_tokens = cue.casefold().split()
            if len(cue_tokens) == 1 and cue_tokens[0] in tokens:
                score += 2
            elif len(cue_tokens) > 1 and cue.casefold() in text:
                score += 3
        scored.append((score, -index, profile))
    score, _, chosen = max(scored, key=lambda item: (item[0], item[1]))
    if score == 0:
        chosen = PROFILES[11]  # suspense is the conservative short-story default
    return {
        "profile_id": chosen[0],
        "profile_name": chosen[1],
        "renderer_style": chosen[3],
        "match_score": score,
        "selection_method": "keyword_story_router_v1",
        "rendering_limit": (
            "The reference profile guides art direction. The selected renderer preset "
            "is a procedural 2D treatment; it does not reproduce reference-grade 3D "
            "or diffusion artwork unless a compatible image-generation backend is configured."
        ),
    }
