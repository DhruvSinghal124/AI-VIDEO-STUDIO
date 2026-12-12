"""Project scaffolding helpers."""

from __future__ import annotations

import json
import re
from pathlib import Path


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or "new-short"


def create_project(topic: str, destination: str | Path) -> Path:
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")
    root = Path(destination)
    root.mkdir(parents=True, exist_ok=False)
    for folder in ("assets", "audio", "captions", "renders", "source", "qc"):
        (root / folder).mkdir()
    metadata = {
        "project": root.name,
        "topic": topic,
        "language": "hi-IN",
        "platform": "Instagram Reels / YouTube Shorts",
        "aspect_ratio": "9:16",
        "resolution": [1080, 1920],
        "fps": 30,
        "style_id": None,
        "status": "brief-needed",
    }
    (root / "project.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    storyboard = {
        "title": topic,
        "settings": {"width": 1080, "height": 1920, "fps": 30, "crf": 18},
        "scenes": [
            {
                "start": 0,
                "end": 5,
                "background": "#17233b",
                "objects": [
                    {
                        "type": "text",
                        "x": 540,
                        "y": 900,
                        "text": "Replace with your opening hook",
                        "font_size": 58,
                        "fill": "#ffffff",
                        "anchor": "mm",
                    }
                ],
            }
        ],
    }
    (root / "source" / "storyboard.json").write_text(
        json.dumps(storyboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (root / "source" / "script.md").write_text(
        f"# Original script\n\n**Topic:** {topic}\n\n"
        "## Hook\n\n[Write a short, compelling Hindi hook]\n\n"
        "## Narration\n\n[Write natural spoken Hindi narration]\n\n"
        "## Story beats\n\n1. Setup\n2. Development\n3. Payoff\n",
        encoding="utf-8",
    )
    (root / "captions" / "narration.srt").write_text("", encoding="utf-8")
    (root / "qc" / "QC_REPORT.md").write_text(
        "# Quality report\n\nStatus: NOT RUN\n\n"
        "Do not mark upload-ready until the final MP4 has passed technical and human review.\n",
        encoding="utf-8",
    )
    return root
