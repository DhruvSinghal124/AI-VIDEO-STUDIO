"""Media inspection and contact-sheet helpers using FFmpeg/FFprobe."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


class MediaToolError(RuntimeError):
    """Raised when FFmpeg/FFprobe is missing or a media operation fails."""


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise MediaToolError(
            f"{name} was not found on PATH. Install FFmpeg and ensure its bin folder is on PATH."
        )
    return path


def probe_media(path: str | Path) -> dict[str, Any]:
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    ffprobe = require_tool("ffprobe")
    command = [
        ffprobe, "-v", "error", "-show_format", "-show_streams",
        "-of", "json", str(source),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise MediaToolError(result.stderr.strip() or "ffprobe failed")
    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    duration = float(data.get("format", {}).get("duration", 0) or 0)
    return {
        "path": str(source.resolve()),
        "filename": source.name,
        "size_bytes": source.stat().st_size,
        "duration_seconds": duration,
        "format_name": data.get("format", {}).get("format_name"),
        "video": {
            "codec": video.get("codec_name"),
            "width": video.get("width"),
            "height": video.get("height"),
            "fps": video.get("avg_frame_rate") or video.get("r_frame_rate"),
            "pixel_format": video.get("pix_fmt"),
        } if video else None,
        "audio": [
            {
                "codec": stream.get("codec_name"),
                "sample_rate": stream.get("sample_rate"),
                "channels": stream.get("channels"),
                "language": stream.get("tags", {}).get("language"),
            }
            for stream in audio
        ],
        "has_audio": bool(audio),
    }


def make_contact_sheet(
    path: str | Path, output: str | Path, count: int = 12, tile_width: int = 240
) -> Path:
    """Extract evenly spaced frames and assemble a labeled contact sheet."""
    from PIL import Image, ImageDraw

    info = probe_media(path)
    duration = max(info["duration_seconds"], 0.1)
    source = Path(path)
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = require_tool("ffmpeg")
    frames: list[Image.Image] = []
    for index in range(max(1, count)):
        timestamp = duration * (index + 0.5) / max(1, count)
        command = [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-ss", f"{timestamp:.3f}",
            "-i", str(source), "-frames:v", "1", "-vf", f"scale={tile_width}:-1",
            "-f", "image2pipe", "-vcodec", "png", "-",
        ]
        result = subprocess.run(command, capture_output=True, check=False)
        if result.returncode == 0 and result.stdout:
            import io
            frames.append(Image.open(io.BytesIO(result.stdout)).convert("RGB"))
    if not frames:
        raise MediaToolError("No frames could be extracted from the video.")
    cell_w = tile_width
    cell_h = max(frame.height for frame in frames) + 34
    columns = min(4, len(frames))
    rows = (len(frames) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * cell_w, rows * cell_h), "#171923")
    draw = ImageDraw.Draw(sheet)
    for index, frame in enumerate(frames):
        x = (index % columns) * cell_w
        y = (index // columns) * cell_h
        sheet.paste(frame, (x, y))
        draw.text((x + 8, y + cell_h - 26), f"{(index + .5) * duration / len(frames):.1f}s", fill="white")
    sheet.save(output_path)
    return output_path
