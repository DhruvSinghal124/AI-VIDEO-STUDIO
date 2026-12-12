"""Storyboard loading and structural validation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class StoryboardError(ValueError):
    """Raised for invalid storyboard documents."""


def load_storyboard(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    validate_storyboard(data)
    return data


def validate_storyboard(data: dict[str, Any]) -> None:
    if not isinstance(data, dict):
        raise StoryboardError("Storyboard root must be a JSON object.")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise StoryboardError("Storyboard requires a non-empty title.")
    settings = data.get("settings", {})
    width = int(settings.get("width", 1080))
    height = int(settings.get("height", 1920))
    fps = int(settings.get("fps", 30))
    if width < 256 or height < 256 or fps < 1 or fps > 120:
        raise StoryboardError("Invalid render settings: width/height >=256 and fps 1..120 required.")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise StoryboardError("Storyboard must contain at least one scene.")
    previous_end = 0.0
    for number, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise StoryboardError(f"Scene {number} must be an object.")
        start = float(scene.get("start", -1))
        end = float(scene.get("end", -1))
        if start < 0 or end <= start:
            raise StoryboardError(f"Scene {number} has invalid start/end times.")
        if start < previous_end - 1e-6:
            raise StoryboardError(f"Scene {number} overlaps the previous scene.")
        if start > previous_end + 1e-6:
            raise StoryboardError(f"Scene {number} leaves a timeline gap after the previous scene.")
        previous_end = end
        if not isinstance(scene.get("objects", []), list):
            raise StoryboardError(f"Scene {number} objects must be a list.")
        for obj in scene.get("objects", []):
            if obj.get("type") not in {"text", "rect", "ellipse", "line", "image"}:
                raise StoryboardError(
                    f"Scene {number} has unsupported object type: {obj.get('type')!r}"
                )
            if "keyframes" in obj and not isinstance(obj["keyframes"], list):
                raise StoryboardError(f"Scene {number} keyframes must be a list.")
