"""Storyboard loading and structural validation."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


class StoryboardError(ValueError):
    """Raised for invalid storyboard documents."""


def load_storyboard(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    validate_storyboard(data)
    return data


def _finite_number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise StoryboardError(f"{label} must be a number.")
    number = float(value)
    if not math.isfinite(number):
        raise StoryboardError(f"{label} must be finite.")
    return number


def validate_storyboard(data: dict[str, Any]) -> None:
    if not isinstance(data, dict):
        raise StoryboardError("Storyboard root must be a JSON object.")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise StoryboardError("Storyboard requires a non-empty title.")

    settings = data.get("settings", {})
    if not isinstance(settings, dict):
        raise StoryboardError("Storyboard settings must be an object.")
    dimensions = {}
    for key, default in (("width", 1080), ("height", 1920), ("fps", 30)):
        value = settings.get(key, default)
        if isinstance(value, bool) or not isinstance(value, int):
            raise StoryboardError(f"Render setting {key!r} must be an integer.")
        dimensions[key] = value
    width, height, fps = dimensions["width"], dimensions["height"], dimensions["fps"]
    if width < 256 or height < 256 or not 1 <= fps <= 120:
        raise StoryboardError("Invalid render settings: width/height >=256 and fps 1..120 required.")
    if "crf" in settings and (
        isinstance(settings["crf"], bool)
        or not isinstance(settings["crf"], int)
        or not 0 <= settings["crf"] <= 51
    ):
        raise StoryboardError("Render setting 'crf' must be an integer between 0 and 51.")
    for key, minimum, maximum in (("music_volume", 0.0, 1.0), ("voice_target_lufs", -23.0, -12.0)):
        if key in settings:
            value = _finite_number(settings[key], f"Render setting {key!r}")
            if not minimum <= value <= maximum:
                raise StoryboardError(f"Render setting {key!r} must be between {minimum} and {maximum}.")
    if "caption_font_size" in settings and (
        isinstance(settings["caption_font_size"], bool)
        or not isinstance(settings["caption_font_size"], int)
        or settings["caption_font_size"] < 12
    ):
        raise StoryboardError("caption_font_size must be an integer of at least 12.")

    caption_styles = {"classic_box", "clean", "punch", "word_pop", "neon", "comic", "minimal", "terminal"}
    if settings.get("caption_style", "classic_box") not in caption_styles:
        raise StoryboardError(f"caption_style must be one of {sorted(caption_styles)}.")
    if settings.get("caption_position", "bottom") not in {"top", "center", "bottom"}:
        raise StoryboardError("caption_position must be top, center, or bottom.")
    for key in ("caption_safe_margin", "caption_max_lines"):
        if key in settings and (
            isinstance(settings[key], bool) or not isinstance(settings[key], int) or settings[key] < 1
        ):
            raise StoryboardError(f"{key} must be a positive integer.")

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise StoryboardError("Storyboard must contain at least one scene.")
    previous_end = 0.0
    allowed_types = {"text", "rect", "ellipse", "line", "image"}
    allowed_easing = {"linear", "ease_in", "ease_out", "ease_in_out"}

    for number, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise StoryboardError(f"Scene {number} must be an object.")
        start = _finite_number(scene.get("start", -1), f"Scene {number} start")
        end = _finite_number(scene.get("end", -1), f"Scene {number} end")
        if start < 0 or end <= start:
            raise StoryboardError(f"Scene {number} has invalid start/end times.")
        if start < previous_end - 1e-6:
            raise StoryboardError(f"Scene {number} overlaps the previous scene.")
        if start > previous_end + 1e-6:
            raise StoryboardError(f"Scene {number} leaves a timeline gap after the previous scene.")
        previous_end = end

        objects = scene.get("objects", [])
        if not isinstance(objects, list):
            raise StoryboardError(f"Scene {number} objects must be a list.")
        object_ids: set[str] = set()
        for obj in objects:
            if not isinstance(obj, dict):
                continue
            object_id = obj.get("id")
            if object_id is not None:
                if not isinstance(object_id, str) or not object_id.strip():
                    raise StoryboardError(f"Scene {number} object id must be a non-empty string.")
                if object_id in object_ids:
                    raise StoryboardError(f"Scene {number} has duplicate object id {object_id!r}.")
                object_ids.add(object_id)
        parent_map: dict[str, str] = {}
        for obj in objects:
            if not isinstance(obj, dict):
                continue
            parent_id = obj.get("parent")
            if parent_id is not None:
                if obj.get("type") != "image" or not isinstance(parent_id, str):
                    raise StoryboardError(f"Scene {number} rig parts must be image layers with a parent id.")
                if not isinstance(obj.get("id"), str):
                    raise StoryboardError(f"Scene {number} rig part with a parent must have an id.")
                if parent_id not in object_ids:
                    raise StoryboardError(f"Scene {number} rig parent {parent_id!r} does not exist.")
                parent_obj = next(item for item in objects if item.get("id") == parent_id)
                if parent_obj.get("type") != "image":
                    raise StoryboardError(f"Scene {number} rig parent {parent_id!r} must be an image layer.")
                parent_map[obj["id"]] = parent_id
        for object_id in parent_map:
            visited: set[str] = set()
            current = object_id
            while current in parent_map:
                if current in visited:
                    raise StoryboardError(f"Scene {number} character rig contains a parent cycle.")
                visited.add(current)
                current = parent_map[current]

        for object_number, obj in enumerate(objects, start=1):
            label = f"Scene {number} object {object_number}"
            if not isinstance(obj, dict):
                raise StoryboardError(f"{label} must be an object.")
            kind = obj.get("type")
            if kind not in allowed_types:
                raise StoryboardError(f"{label} has unsupported object type: {kind!r}")
            if kind == "image":
                if not isinstance(obj.get("path"), str) or not obj["path"].strip():
                    raise StoryboardError(f"{label} image objects require a non-empty path.")
                if obj.get("fit", "cover") not in {"cover", "contain", "stretch"}:
                    raise StoryboardError(f"{label} image fit must be cover, contain, or stretch.")
            if "pivot" in obj:
                pivot = obj["pivot"]
                if (
                    not isinstance(pivot, list)
                    or len(pivot) != 2
                    or any(
                        isinstance(value, bool)
                        or not isinstance(value, (int, float))
                        or not math.isfinite(float(value))
                        for value in pivot
                    )
                ):
                    raise StoryboardError(f"{label} pivot must be two finite numbers.")
            if kind == "text" and not isinstance(obj.get("text", ""), str):
                raise StoryboardError(f"{label} text property must be a string.")

            keyframes = obj.get("keyframes", [])
            if not isinstance(keyframes, list):
                raise StoryboardError(f"{label} keyframes must be a list.")
            previous_key_time = -1.0
            for frame_number, keyframe in enumerate(keyframes, start=1):
                frame_label = f"{label} keyframe {frame_number}"
                if not isinstance(keyframe, dict):
                    raise StoryboardError(f"{frame_label} must be an object.")
                key_time = _finite_number(keyframe.get("t", -1), f"{frame_label} t")
                if not 0 <= key_time <= 1:
                    raise StoryboardError(f"{frame_label} t must be between 0 and 1.")
                if key_time <= previous_key_time:
                    raise StoryboardError(f"{label} keyframe t values must be strictly increasing.")
                previous_key_time = key_time
                easing = keyframe.get("ease", "linear")
                if easing not in allowed_easing:
                    raise StoryboardError(
                        f"{frame_label} ease must be one of {sorted(allowed_easing)}."
                    )
