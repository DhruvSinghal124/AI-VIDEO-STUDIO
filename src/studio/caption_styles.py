"""Caption visual themes for the Pillow renderer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

CAPTION_STYLES = {
    "classic_box": "Readable white subtitle in a dark rounded box.",
    "clean": "White subtitle with a subtle dark outline and no box.",
    "punch": "Large, bold-feeling central emphasis caption.",
    "word_pop": "Accent-colour pill for word-by-word SRT cues.",
    "neon": "Bright cyan subtitle with a dark outer stroke.",
    "comic": "Speech-bubble style light panel with dark text.",
    "minimal": "Minimal white text with a strong shadow.",
    "terminal": "Green-on-dark technical subtitle panel.",
}
CAPTION_POSITIONS = {"top", "center", "bottom"}


def _font(size: int, font_path: str | None = None) -> ImageFont.ImageFont:
    candidates = [font_path] if font_path else []
    candidates.extend([
        "C:/Windows/Fonts/Nirmala.ttf",
        "C:/Windows/Fonts/mangal.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ])
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont,
          max_width: int, max_lines: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.splitlines() or [text]:
        current = ""
        for word in paragraph.split():
            candidate = f"{current} {word}".strip()
            if current and draw.textbbox((0, 0), candidate, font=font)[2] > max_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and draw.textbbox((0, 0), last + "…", font=font)[2] > max_width:
            last = last[:-1]
        lines[-1] = last.rstrip() + "…"
    return lines or [""]


def draw_caption(
    canvas: Image.Image,
    text: str,
    settings: dict[str, Any],
    font_path: str | None = None,
) -> None:
    """Draw one active SRT cue using the selected caption theme and safe position."""
    style = settings.get("caption_style", "classic_box")
    position = settings.get("caption_position", "bottom")
    if style not in CAPTION_STYLES:
        raise ValueError(f"Unknown caption style {style!r}.")
    if position not in CAPTION_POSITIONS:
        raise ValueError(f"Unknown caption position {position!r}.")

    width, height = canvas.size
    base_size = int(settings.get("caption_font_size", 44))
    if style == "punch":
        base_size = int(base_size * 1.28)
    if style == "word_pop":
        base_size = int(base_size * 1.12)
    font = _font(base_size, font_path)
    draw = ImageDraw.Draw(canvas, "RGBA")
    if settings.get("platform_safe_zone", False):
        margin_x = int(settings.get("caption_safe_margin_x", width * 0.06))
        margin_y = int(settings.get(
            "caption_safe_margin_y",
            height * (0.14 if position == "top" else 0.35 if position == "bottom" else 0.06),
        ))
    else:
        margin_x = int(settings.get("caption_safe_margin", max(36, width * 0.07)))
        margin_y = int(settings.get("caption_safe_margin", max(36, width * 0.07)))
    max_width = max(80, width - margin_x * 2 - 36)
    lines = _wrap(draw, text, font, max_width, int(settings.get("caption_max_lines", 2)))
    line_gap = max(5, base_size // 7)
    boxes = [draw.textbbox((0, 0), line, font=font, stroke_width=1) for line in lines]
    line_heights = [max(1, box[3] - box[1]) for box in boxes]
    text_width = max(max(1, box[2] - box[0]) for box in boxes)
    text_height = sum(line_heights) + line_gap * (len(lines) - 1)
    pad_x = max(14, base_size // 2)
    pad_y = max(10, base_size // 3)
    panel_w = min(width - 2 * margin_x, text_width + 2 * pad_x)
    panel_h = text_height + 2 * pad_y

    if position == "top":
        panel_y = margin_y
    elif position == "center":
        panel_y = (height - panel_h) // 2
    else:
        panel_y = height - margin_y - panel_h
    panel_x = max(margin_x, (width - panel_w) // 2)
    text_color = settings.get("caption_color", "#ffffff")
    accent = settings.get("caption_accent", "#ffd43b")
    stroke_color = "#101010"
    stroke_width = 2

    if style == "classic_box":
        draw.rounded_rectangle((panel_x, panel_y, panel_x + panel_w, panel_y + panel_h),
                               radius=16, fill=(0, 0, 0, 205))
    elif style == "punch":
        draw.rounded_rectangle((panel_x, panel_y, panel_x + panel_w, panel_y + panel_h),
                               radius=10, fill=(8, 8, 8, 175))
        text_color = accent
        stroke_width = 3
    elif style == "word_pop":
        draw.rounded_rectangle((panel_x, panel_y, panel_x + panel_w, panel_y + panel_h),
                               radius=18, fill=accent)
        text_color = settings.get("caption_word_color", "#111111")
        stroke_width = 0
    elif style == "neon":
        text_color = settings.get("caption_neon_color", "#72f1ff")
        stroke_color = "#10152b"
        stroke_width = 4
    elif style == "comic":
        draw.rounded_rectangle((panel_x, panel_y, panel_x + panel_w, panel_y + panel_h),
                               radius=22, fill=(255, 250, 230, 245),
                               outline=(30, 30, 30, 255), width=3)
        text_color = "#171717"
        stroke_width = 0
    elif style == "terminal":
        draw.rounded_rectangle((panel_x, panel_y, panel_x + panel_w, panel_y + panel_h),
                               radius=5, fill=(4, 18, 16, 235),
                               outline=(60, 220, 150, 255), width=2)
        text_color = "#79f2b2"
        stroke_width = 0
    elif style == "minimal":
        text_color = "#ffffff"
        stroke_color = "#000000"
        stroke_width = 4
    cursor_y = panel_y + pad_y
    for line, line_height in zip(lines, line_heights):
        draw.text((width // 2, cursor_y), line, font=font, fill=text_color,
                  anchor="ma", stroke_width=stroke_width, stroke_fill=stroke_color)
        cursor_y += line_height + line_gap
