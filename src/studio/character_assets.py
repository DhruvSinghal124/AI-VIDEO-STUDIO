"""Procedural, reusable 2D character parts for the local short-video pipeline.

This lightweight fallback deliberately uses Pillow rather than diffusion models, so it
works on CPU and low-VRAM machines. It creates original geometric puppet assets that
can be animated by the existing storyboard renderer.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

PALETTES = {
    "narrator": {"skin": "#C9875B", "hair": "#30251F", "shirt": "#386FA4", "accent": "#F4B942"},
    "character_male": {"skin": "#A96F4E", "hair": "#201B1A", "shirt": "#2A8C82", "accent": "#E07A5F"},
    "character_female": {"skin": "#D69A76", "hair": "#3A2430", "shirt": "#9B6BB3", "accent": "#F2C14E"},
}


def _save_part(path: Path, size: tuple[int, int], draw_fn: Any) -> None:
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(image))
    image.save(path)


def create_character_assets(output_dir: str | Path, character: str = "narrator") -> dict[str, str]:
    """Create transparent reusable puppet parts and expression sprites."""
    if character not in PALETTES:
        raise ValueError(f"Unknown character role: {character}")
    root = Path(output_dir) / character
    root.mkdir(parents=True, exist_ok=True)
    p = PALETTES[character]
    paths: dict[str, str] = {}

    def body(d: ImageDraw.ImageDraw) -> None:
        d.rounded_rectangle((65, 185, 235, 420), radius=52, fill=p["shirt"], outline="#17202B", width=8)
        d.ellipse((75, 25, 225, 185), fill=p["skin"], outline="#17202B", width=7)
        d.pieslice((70, 12, 230, 160), 180, 360, fill=p["hair"], outline="#17202B", width=6)
        d.ellipse((115, 100, 128, 115), fill="#171717")
        d.ellipse((172, 100, 185, 115), fill="#171717")
        d.arc((125, 120, 178, 160), 10, 170, fill="#542B25", width=5)
        d.rounded_rectangle((82, 400, 145, 590), radius=25, fill="#27364A", outline="#17202B", width=7)
        d.rounded_rectangle((155, 400, 218, 590), radius=25, fill="#27364A", outline="#17202B", width=7)
        d.rounded_rectangle((68, 560, 150, 610), radius=18, fill="#20232B")
        d.rounded_rectangle((150, 560, 232, 610), radius=18, fill="#20232B")
    path = root / "body.png"
    _save_part(path, (300, 640), body)
    paths["body"] = str(path.resolve())

    for side, x0 in (("left_arm", 8), ("right_arm", 8)):
        arm_path = root / f"{side}.png"
        def arm(d: ImageDraw.ImageDraw) -> None:
            d.rounded_rectangle((25, 18, 78, 205), radius=26, fill=p["shirt"], outline="#17202B", width=7)
            d.ellipse((23, 180, 80, 238), fill=p["skin"], outline="#17202B", width=6)
        _save_part(arm_path, (105, 250), arm)
        paths[side] = str(arm_path.resolve())

    for expression, mouth_box in (("mouth_closed", (137, 143, 166, 151)), ("mouth_open", (132, 137, 172, 168))):
        mouth_path = root / f"{expression}.png"
        def mouth(d: ImageDraw.ImageDraw, box=mouth_box, opened=expression == "mouth_open") -> None:
            if opened:
                d.ellipse(box, fill="#5C2025", outline="#321619", width=3)
            else:
                d.line((box[0], box[1], box[2], box[3]), fill="#5C2025", width=5)
        _save_part(mouth_path, (300, 640), mouth)
        paths[expression] = str(mouth_path.resolve())
    paths["role"] = character
    return paths
