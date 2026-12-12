"""Technical quality checks for rendered video files."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .media import probe_media


def quality_report(path: str | Path, expected_width: int | None = None, expected_height: int | None = None,
                   expected_fps: int | None = None, require_audio: bool = False) -> dict[str, Any]:
    info = probe_media(path)
    video = info.get("video") or {}
    checks = {
        "file_exists": Path(path).is_file(),
        "video_stream_present": bool(video),
        "resolution_matches": (
            (expected_width is None or video.get("width") == expected_width)
            and (expected_height is None or video.get("height") == expected_height)
        ),
        "audio_present_if_required": (info["has_audio"] or not require_audio),
        "duration_positive": info["duration_seconds"] > 0,
        "portrait_9_16": (
            not video or (video.get("height", 0) > video.get("width", 0))
        ),
    }
    return {"file": str(Path(path).resolve()), "metadata": info, "checks": checks,
            "technical_pass": all(checks.values()),
            "note": "Technical checks only; visual motion, voice naturalness, caption sync and story still require human review."}
