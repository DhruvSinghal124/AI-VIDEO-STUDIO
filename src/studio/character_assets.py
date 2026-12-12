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
        d.rounded_rectangle((82, 400, 145, 590), radius=25, fill="#27364A", outline="#17202B", width=7)
        d.rounded_rectangle((155, 400, 218, 590), radius=25, fill="#27364A", outline="#17202B", width=7)
        d.rounded_rectangle((68, 560, 150, 610), radius=18, fill="#20232B")
        d.rounded_rectangle((150, 560, 232, 610), radius=18, fill="#20232B")
    path = root / "body.png"
    _save_part(path, (300, 640), body)
    paths["body"] = str(path.resolve())

    for side in ("left", "right"):
        for segment in ("upper", "forearm"):
            key = f"{side}_{segment}"
            limb_path = root / f"{key}.png"
            def limb(d: ImageDraw.ImageDraw, segment_name=segment) -> None:
                d.rounded_rectangle((10, 4, 94, 24), radius=10, fill=p["shirt"],
                                    outline="#17202B", width=3)
                if segment_name == "forearm":
                    d.ellipse((82, 0, 108, 28), fill=p["skin"], outline="#17202B", width=3)
            _save_part(limb_path, (112, 32), limb)
            paths[key] = str(limb_path.resolve())

    viseme_shapes = {
        "X": ("line", (137, 148, 166, 148)),
        "A": ("line", (135, 148, 168, 148)),
        "B": ("ellipse", (137, 144, 166, 152)),
        "C": ("ellipse", (135, 140, 168, 160)),
        "D": ("ellipse", (136, 134, 167, 170)),
        "E": ("ellipse", (137, 141, 166, 158)),
        "F": ("ellipse", (143, 140, 160, 158)),
        "G": ("teeth", (136, 140, 168, 158)),
        "H": ("tongue", (136, 139, 168, 160)),
    }
    paths["visemes"] = {}
    for shape, (kind, box) in viseme_shapes.items():
        mouth_path = root / f"mouth_{shape}.png"
        def mouth(d: ImageDraw.ImageDraw, kind=kind, box=box) -> None:
            if kind == "line":
                d.line(box, fill="#54232A", width=5)
            elif kind == "teeth":
                d.ellipse(box, fill="#54232A", outline="#321619", width=3)
                d.rounded_rectangle((139, 141, 165, 147), radius=2, fill="#FFF4E8")
            elif kind == "tongue":
                d.ellipse(box, fill="#54232A", outline="#321619", width=3)
                d.arc((140, 147, 164, 165), 180, 350, fill="#F08A91", width=4)
            else:
                d.ellipse(box, fill="#54232A", outline="#321619", width=3)
        _save_part(mouth_path, (300, 640), mouth)
        paths["visemes"][shape] = str(mouth_path.resolve())
    expression_styles = ("neutral", "warm", "sad", "suspense", "excited", "angry", "comedic")
    paths["expressions"] = {}
    for expression_name in expression_styles:
        expression_path = root / f"expression_{expression_name}.png"

        def expression(d: ImageDraw.ImageDraw, style=expression_name) -> None:
            eye_fill = "#171717"
            if style == "comedic":
                d.arc((109, 99, 136, 119), 5, 175, fill="#30251F", width=6)
                d.ellipse((169, 98, 190, 120), fill="#FFFFFF", outline="#30251F", width=3)
                d.ellipse((176, 104, 184, 114), fill=eye_fill)
                d.line((110, 91, 132, 86), fill="#30251F", width=6)
                d.arc((166, 82, 194, 101), 190, 340, fill="#30251F", width=6)
                return
            if style == "warm":
                d.arc((108, 99, 136, 121), 5, 175, fill="#30251F", width=6)
                d.arc((164, 99, 192, 121), 5, 175, fill="#30251F", width=6)
                d.arc((108, 83, 137, 103), 195, 345, fill="#30251F", width=5)
                d.arc((163, 83, 192, 103), 195, 345, fill="#30251F", width=5)
                return
            d.ellipse((110, 98, 136, 122), fill="#FFFFFF", outline="#30251F", width=3)
            d.ellipse((166, 98, 192, 122), fill="#FFFFFF", outline="#30251F", width=3)
            pupil_y = 106 if style != "sad" else 110
            d.ellipse((118, pupil_y, 129, pupil_y + 12), fill=eye_fill)
            d.ellipse((174, pupil_y, 185, pupil_y + 12), fill=eye_fill)
            if style == "sad":
                d.line((109, 88, 135, 96), fill="#30251F", width=7)
                d.line((167, 96, 193, 88), fill="#30251F", width=7)
            elif style == "angry":
                d.line((108, 86, 137, 99), fill="#30251F", width=8)
                d.line((165, 99, 194, 86), fill="#30251F", width=8)
            elif style == "suspense":
                d.arc((106, 76, 140, 104), 190, 350, fill="#30251F", width=7)
                d.arc((162, 76, 196, 104), 190, 350, fill="#30251F", width=7)
            elif style == "excited":
                d.arc((106, 78, 140, 103), 190, 350, fill="#30251F", width=6)
                d.arc((162, 78, 196, 103), 190, 350, fill="#30251F", width=6)
            else:
                d.line((110, 89, 136, 89), fill="#30251F", width=6)
                d.line((166, 89, 192, 89), fill="#30251F", width=6)

        _save_part(expression_path, (300, 640), expression)
        paths["expressions"][expression_name] = str(expression_path.resolve())

    blink_path = root / "blink.png"
    def blink(d: ImageDraw.ImageDraw) -> None:
        d.arc((110, 96, 132, 119), 10, 170, fill="#30251F", width=6)
        d.arc((168, 96, 190, 119), 10, 170, fill="#30251F", width=6)
    _save_part(blink_path, (300, 640), blink)
    paths["blink"] = str(blink_path.resolve())
    paths["mouth_closed"] = paths["visemes"]["X"]
    paths["mouth_open"] = paths["visemes"]["D"]
    paths["role"] = character
    return paths
