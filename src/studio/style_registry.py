"""Executable visual presets for the deterministic Pillow renderer.

Only styles with a concrete renderer mapping are marked renderable. Other reference
profiles remain art-direction notes until they have their own tested scene backend.
"""
from __future__ import annotations

STYLES = {
    "suspense": {"label": "Night File", "backgrounds": ["#101827", "#17233B", "#241B35"], "accent": "#F4B942", "caption_style": "punch"},
    "storybook": {"label": "Painterly Storybook", "backgrounds": ["#342A27", "#5B4438", "#87684C"], "accent": "#F2D2A2", "caption_style": "clean"},
    "paper_atlas": {"label": "Paper Atlas", "backgrounds": ["#E8D9B5", "#D9C69A", "#C7B17F"], "accent": "#8B3F2F", "caption_style": "minimal"},
    "cutout_puppet": {"label": "Cutout Puppet", "backgrounds": ["#E7D6B8", "#D9C2A0", "#B9A17D"], "accent": "#8B3F2F", "caption_style": "comic"},
    "cel_epic": {"label": "Cel-Shaded Epic", "backgrounds": ["#17233B", "#263B55", "#3C2B46"], "accent": "#F4B942", "caption_style": "neon"},
    "chibi": {"label": "Chibi Cartoon", "backgrounds": ["#F5E6E8", "#E7E8F5", "#DDF0E8"], "accent": "#B14E75", "caption_style": "comic"},
    "pixel_art": {"label": "Pixel Art", "backgrounds": ["#171B35", "#252B4B", "#30395B"], "accent": "#E6D36B", "caption_style": "terminal"},
    "clean_tech": {"label": "Clean Tech", "backgrounds": ["#101F2D", "#183449", "#24495C"], "accent": "#55D6BE", "caption_style": "clean"},
}


def get_style(name: str) -> dict:
    """Return a copy of a concrete style preset or raise with available choices."""
    try:
        preset = STYLES[name]
    except KeyError as exc:
        choices = ", ".join(sorted(STYLES))
        raise ValueError(f"Unknown renderable style {name!r}. Choose one of: {choices}") from exc
    return {**preset, "backgrounds": list(preset["backgrounds"])}
