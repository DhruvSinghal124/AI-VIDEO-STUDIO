"""Technical and optional deep quality checks for rendered video files."""

from __future__ import annotations

import re
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Any

from .media import MediaToolError, probe_media


def _intervals(log: str, kind: str) -> list[dict[str, float]]:
    """Parse FFmpeg start/end diagnostics into time intervals."""
    if kind == "freeze":
        start_pattern = r"(?:lavfi\\.freezedetect\\.)?freeze_start:\\s*([0-9.]+)"
        end_pattern = r"(?:lavfi\\.freezedetect\\.)?freeze_end:\\s*([0-9.]+)"
    else:
        start_pattern = rf"{kind}_start:\\s*([0-9.]+)"
        end_pattern = rf"{kind}_end:\\s*([0-9.]+)"
    events = []
    for match in re.finditer(
        rf"(?P<event>{start_pattern}|{end_pattern})", log, flags=re.IGNORECASE
    ):
        value = float(match.group(0).rsplit(":", 1)[1].strip())
        events.append(("start" if "start" in match.group(0).lower() else "end", value))
    spans: list[dict[str, float]] = []
    opened: float | None = None
    for event, value in events:
        if event == "start":
            opened = value
        elif opened is not None and value >= opened:
            spans.append({"start": opened, "end": value, "duration": value - opened})
            opened = None
    return spans


def _run_ffmpeg(path: Path, stream: str, filters: str) -> subprocess.CompletedProcess[str]:
    binary = shutil.which("ffmpeg")
    if not binary:
        raise MediaToolError("ffmpeg was not found on PATH; install FFmpeg for deep QC.")
    selector = "0:v:0" if stream == "video" else "0:a:0"
    command = [
        binary, "-hide_banner", "-nostats", "-i", str(path), "-map", selector,
        "-vf" if stream == "video" else "-af", filters,
        "-an" if stream == "video" else "-vn", "-f", "null", "-",
    ]
    return subprocess.run(command, capture_output=True, text=True, check=False, timeout=900)


def _deep_diagnostics(path: Path, has_audio: bool) -> dict[str, Any]:
    video = _run_ffmpeg(
        path, "video", "blackdetect=d=0.5:pix_th=0.10,freezedetect=n=-60dB:d=1.5"
    )
    video_log = (video.stderr or "") + (video.stdout or "")
    audio_log = ""
    audio_returncode = 0
    if has_audio:
        audio = _run_ffmpeg(
            path, "audio",
            "silencedetect=noise=-50dB:d=2.0,volumedetect,astats=metadata=1:reset=0",
        )
        audio_log = (audio.stderr or "") + (audio.stdout or "")
        audio_returncode = audio.returncode

    def volume_value(label: str) -> float | None:
        match = re.search(rf"{label}:\\s*(-?[0-9.]+)\\s*dB", audio_log, re.IGNORECASE)
        return float(match.group(1)) if match else None

    clipped = re.findall(r"Number of clipped samples:\\s*(\\d+)", audio_log, re.IGNORECASE)
    return {
        "decode_returncode": video.returncode,
        "decode_error": (video.stderr or "").strip()[-2000:] if video.returncode else None,
        "black_segments": _intervals(video_log, "black"),
        "frozen_segments": _intervals(video_log, "freeze"),
        "silence_segments": _intervals(audio_log, "silence") if has_audio else [],
        "audio_returncode": audio_returncode,
        "mean_volume_db": volume_value("mean_volume"),
        "max_volume_db": volume_value("max_volume"),
        "clipped_samples": max((int(value) for value in clipped), default=0),
    }


def quality_report(
    path: str | Path,
    expected_width: int | None = None,
    expected_height: int | None = None,
    expected_fps: int | None = None,
    require_audio: bool = False,
    *,
    deep: bool = False,
) -> dict[str, Any]:
    """Check container metadata; optionally decode and inspect video/audio signals."""
    source = Path(path)
    info = probe_media(source)
    video = info.get("video") or {}
    actual_fps = None
    if video.get("fps"):
        try:
            actual_fps = float(Fraction(video["fps"]))
        except (ValueError, ZeroDivisionError):
            actual_fps = None

    width, height = video.get("width"), video.get("height")
    aspect_matches = bool(width and height) and abs((width / height) - (9 / 16)) <= 0.035
    checks = {
        "file_exists": source.is_file(),
        "file_nonempty": info["size_bytes"] > 0,
        "video_stream_present": bool(video),
        "resolution_matches": (
            (expected_width is None or width == expected_width)
            and (expected_height is None or height == expected_height)
        ),
        "audio_present_if_required": info["has_audio"] or not require_audio,
        "frame_rate_matches": (
            expected_fps is None
            or (actual_fps is not None and abs(actual_fps - expected_fps) < 0.1)
        ),
        "duration_positive": info["duration_seconds"] > 0,
        "portrait_9_16": aspect_matches,
    }
    report: dict[str, Any] = {
        "file": str(source.resolve()),
        "metadata": info,
        "checks": checks,
        "technical_pass": all(checks.values()),
        "warnings": [],
        "note": (
            "Technical checks only; visual storytelling, voice naturalness, factual accuracy "
            "and caption correctness still require human review."
        ),
    }

    if deep:
        diagnostics = _deep_diagnostics(source, info["has_audio"])
        checks["decode_integrity"] = diagnostics["decode_returncode"] == 0
        if info["has_audio"]:
            checks["audio_decode_integrity"] = diagnostics["audio_returncode"] == 0
            mean_volume = diagnostics["mean_volume_db"]
            if require_audio:
                checks["audio_signal_present"] = mean_volume is not None and mean_volume > -60
        warnings: list[str] = []
        if diagnostics["black_segments"]:
            warnings.append("Black-frame intervals detected; review whether they are intentional.")
        if diagnostics["frozen_segments"]:
            warnings.append("Long frozen-frame intervals detected; review motion continuity.")
        if diagnostics["silence_segments"]:
            warnings.append("Long silence intervals detected; review narration and audio mix.")
        if diagnostics["clipped_samples"]:
            warnings.append("Audio clipping samples detected; reduce gain or limiter threshold.")
        report["deep_diagnostics"] = diagnostics
        report["warnings"] = warnings
        report["technical_pass"] = all(checks.values())

    return report
