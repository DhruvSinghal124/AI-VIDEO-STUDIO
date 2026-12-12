"""Local vision-model critique for rendered short videos using the Ollama API."""

from __future__ import annotations

import base64
import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from .media import MediaToolError, probe_media, require_tool


def sample_timestamps(duration_seconds: float, count: int) -> list[float]:
    """Return evenly spaced frame-center timestamps, avoiding exact clip boundaries."""
    if duration_seconds <= 0:
        raise ValueError("Video duration must be positive.")
    if count < 1 or count > 60:
        raise ValueError("Sample count must be between 1 and 60.")
    return [
        duration_seconds * (index + 0.5) / count
        for index in range(count)
    ]


def parse_vision_response(payload: dict[str, Any]) -> dict[str, Any]:
    """Decode Ollama's JSON response and validate the top-level critique structure."""
    response = payload.get("response", payload)
    if isinstance(response, str):
        try:
            critique = json.loads(response)
        except json.JSONDecodeError as exc:
            raise ValueError("Vision model did not return valid JSON. Try a different vision model.") from exc
    elif isinstance(response, dict):
        critique = response
    else:
        raise ValueError("Vision model response must be a JSON object.")
    score = critique.get("overall_score")
    if not isinstance(score, (int, float)) or not 0 <= score <= 10:
        raise ValueError("Vision critique is missing a valid overall_score from 0 to 10.")
    if not isinstance(critique.get("issues", []), list):
        raise ValueError("Vision critique issues must be a list.")
    if not isinstance(critique.get("frame_scores", []), list):
        raise ValueError("Vision critique frame_scores must be a list.")
    return critique


def _extract_frame(source: Path, timestamp: float, destination: Path) -> None:
    ffmpeg = require_tool("ffmpeg")
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{timestamp:.3f}",
         "-i", str(source), "-frames:v", "1", "-vf", "scale=768:-2", "-q:v", "3",
         str(destination)],
        capture_output=True, text=True, check=False, timeout=180,
    )
    if result.returncode or not destination.is_file():
        raise MediaToolError(result.stderr.strip() or f"Could not extract frame at {timestamp:.2f}s")


def _vision_prompt(frame_times: list[float]) -> str:
    timeline = ", ".join(f"frame {i + 1} at {t:.2f}s" for i, t in enumerate(frame_times))
    return (
        "You are a strict visual quality reviewer for an original vertical short video. "
        "The attached images are sampled in chronological order: " + timeline + ". "
        "Review only visible evidence. Do not invent motion between sparse frames or infer "
        "audio, story facts, creator identity, or production tools. Assess subject clarity, "
        "composition, contrast, lighting/color consistency, background clutter, text/caption "
        "legibility and safe margins, anatomy/illustration artifacts, and consistency of "
        "characters and scene design across the samples. Distinguish definite defects from "
        "uncertain observations. Return JSON only with this schema: "
        '{"overall_score":0,"summary":"...","strengths":["..."],'
        '"frame_scores":[{"frame_index":1,"timestamp_seconds":0.0,"score":0,'
        '"subject_clarity":0,"composition":0,"text_readability":0,'
        '"lighting_color":0,"notes":"..."}],'
        '"issues":[{"frame_index":1,"timestamp_seconds":0.0,"category":"...","severity":"low|medium|high",'
        '"observation":"visible evidence","recommendation":"actionable improvement"}],'
        '"consistency_review":{"character_consistency":"...","palette_consistency":"...",'
        '"layout_consistency":"..."},"human_review_items":["..."]}. '
        "All scores must be numeric 0-10. If a property is not visible, say not assessable rather "
        "than guessing. The score is a model estimate, not an objective truth."
    )


def _call_ollama(
    images: list[Path], prompt: str, *, model: str, base_url: str, timeout: int
) -> dict[str, Any]:
    encoded = [base64.b64encode(path.read_bytes()).decode("ascii") for path in images]
    body = json.dumps({
        "model": model,
        "prompt": prompt,
        "images": encoded,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.1},
    }).encode("utf-8")
    request = urllib.request.Request(
        base_url.rstrip("/") + "/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Could not reach Ollama at {base_url}. Start Ollama and pull a vision model "
            f"(for example: ollama pull qwen2.5vl:3b). Details: {exc}"
        ) from exc
    return parse_vision_response(payload)


def _markdown(critique: dict[str, Any], model: str, video: Path) -> str:
    lines = [
        "# Automatic visual critique",
        "",
        f"- Video: {video}",
        f"- Vision model: {model}",
        f"- Overall model score: {critique['overall_score']}/10",
        "",
        "## Summary",
        "",
        str(critique.get("summary", "No summary returned.")),
        "",
        "## Strengths",
        "",
    ]
    lines.extend(f"- {item}" for item in critique.get("strengths", []))
    lines.extend(["", "## Issues", ""])
    issues = critique.get("issues", [])
    if not issues:
        lines.append("No issues were returned by the model.")
    for issue in issues:
        lines.append(
            f"- **{issue.get('severity', 'unknown').upper()}** at "
            f"{issue.get('timestamp_seconds', '?')}s — {issue.get('category', 'visual')}: "
            f"{issue.get('observation', '')} Recommendation: {issue.get('recommendation', '')}"
        )
    lines.extend(["", "## Consistency review", ""])
    consistency = critique.get("consistency_review", {})
    for key, value in consistency.items():
        lines.append(f"- {key.replace('_', ' ').title()}: {value}")
    lines.extend([
        "",
        "## Evidence limits",
        "",
        "- This is a sampled-frame model critique, not frame-by-frame video understanding.",
        "- Sparse images cannot verify motion smoothness, lip-sync, audio, narrative accuracy or transitions.",
        "- Review every flagged timestamp and watch the full video before publishing.",
        "",
    ])
    return "\n".join(lines)


def critique_video(
    video_path: str | Path,
    output_dir: str | Path = "work/visual_critique",
    *,
    model: str = "qwen2.5vl:3b",
    base_url: str = "http://127.0.0.1:11434",
    samples: int = 12,
    timeout: int = 600,
) -> dict[str, Any]:
    """Sample a video, ask a local Ollama vision model for critique, and save evidence."""
    source = Path(video_path)
    metadata = probe_media(source)
    if not metadata.get("video"):
        raise MediaToolError("Input file does not contain a video stream.")
    timestamps = sample_timestamps(metadata["duration_seconds"], samples)
    target = Path(output_dir)
    frame_dir = target / "frames"
    frame_dir.mkdir(parents=True, exist_ok=True)
    frames: list[Path] = []
    for index, timestamp in enumerate(timestamps, start=1):
        frame = frame_dir / f"frame_{index:03d}.jpg"
        _extract_frame(source, timestamp, frame)
        frames.append(frame)

    critique = _call_ollama(
        frames, _vision_prompt(timestamps), model=model, base_url=base_url, timeout=timeout
    )
    report = {
        "video": str(source.resolve()),
        "metadata": metadata,
        "model": model,
        "sample_count": len(frames),
        "sampled_frames": [
            {"index": index, "timestamp_seconds": timestamp, "path": str(frame)}
            for index, (timestamp, frame) in enumerate(zip(timestamps, frames), start=1)
        ],
        "critique": critique,
        "review_status": "MODEL_REVIEW_COMPLETE_HUMAN_REVIEW_REQUIRED",
    }
    target.mkdir(parents=True, exist_ok=True)
    (target / "visual_critique.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (target / "visual_critique.md").write_text(
        _markdown(critique, model, source), encoding="utf-8"
    )
    return report
