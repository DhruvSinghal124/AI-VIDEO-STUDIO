"""Optional headless Blender rendering adapter (Blender 4.4+)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any


class BlenderBackendError(RuntimeError):
    """Raised when Blender cannot be located or a render fails."""


def find_blender(executable: str | None = None) -> str:
    candidate = executable or os.environ.get("BLENDER_EXECUTABLE") or shutil.which("blender")
    if not candidate:
        raise BlenderBackendError(
            "Blender executable not found. Install Blender 4.4+ or set BLENDER_EXECUTABLE."
        )
    return str(candidate)


def blender_info(executable: str | None = None) -> dict[str, Any]:
    binary = find_blender(executable)
    try:
        result = subprocess.run(
            [binary, "--version"], capture_output=True, text=True, check=False, timeout=20
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise BlenderBackendError(f"Could not query Blender version: {exc}") from exc
    if result.returncode:
        raise BlenderBackendError(result.stderr.strip() or "Blender version check failed.")
    match = re.search(r"Blender\s+(\d+)\.(\d+)(?:\.(\d+))?", result.stdout)
    if not match:
        raise BlenderBackendError("Could not parse Blender version output.")
    version = tuple(int(part or 0) for part in match.groups())
    if version < (4, 4, 0):
        raise BlenderBackendError(f"Blender 4.4+ is required; found {version!r}.")
    return {"executable": binary, "version": ".".join(map(str, version)), "supported": True}


def render_blend_file(
    blend_file: str | Path,
    output_file: str | Path,
    *,
    executable: str | None = None,
    width: int = 720,
    height: int = 1280,
    fps: int = 24,
    engine: str = "BLENDER_EEVEE_NEXT",
    timeout_seconds: int = 900,
) -> dict[str, str]:
    source = Path(blend_file)
    output = Path(output_file)
    if not source.is_file():
        raise FileNotFoundError(source)
    if output.suffix.lower() != ".mp4":
        raise ValueError("Blender video output must use the .mp4 extension.")
    if width < 256 or height < 256 or not 1 <= fps <= 120:
        raise ValueError("Render dimensions must be >=256 and FPS must be 1..120.")
    if engine not in {"BLENDER_EEVEE_NEXT", "CYCLES"}:
        raise ValueError("Engine must be BLENDER_EEVEE_NEXT or CYCLES.")
    if timeout_seconds < 1:
        raise ValueError("timeout_seconds must be positive.")

    info = blender_info(executable)
    output.parent.mkdir(parents=True, exist_ok=True)
    log_path = output.with_suffix(".blender.log")
    config = {
        "output": str(output.resolve()),
        "width": width,
        "height": height,
        "fps": fps,
        "engine": engine,
    }
    script = """
import bpy, json, sys
config = json.loads(%s)
scene = bpy.context.scene
scene.render.engine = config["engine"]
scene.render.resolution_x = config["width"]
scene.render.resolution_y = config["height"]
scene.render.resolution_percentage = 100
scene.render.fps = config["fps"]
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.audio_codec = "AAC"
scene.render.filepath = config["output"]
if config["engine"] == "CYCLES":
    scene.cycles.device = "CPU"
bpy.ops.render.render(animation=True)
""".format(json.dumps(json.dumps(config)))
    with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8", delete=False) as handle:
        handle.write(script)
        script_path = Path(handle.name)
    try:
        command = [
            info["executable"], "--background", str(source.resolve()), "--python", str(script_path)
        ]
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, check=False, timeout=timeout_seconds
            )
        except subprocess.TimeoutExpired as exc:
            combined = (exc.stdout or "") + "\n" + (exc.stderr or "")
            log_path.write_text(str(combined), encoding="utf-8")
            raise BlenderBackendError(
                f"Blender render exceeded {timeout_seconds}s. Log: {log_path}"
            ) from exc
        except OSError as exc:
            raise BlenderBackendError(f"Could not launch Blender: {exc}") from exc
        log_path.write_text(
            (result.stdout or "") + "\n" + (result.stderr or ""), encoding="utf-8"
        )
        if result.returncode:
            raise BlenderBackendError(
                f"Blender render failed (exit {result.returncode}). Log: {log_path}"
            )
        if not output.is_file():
            raise BlenderBackendError(
                f"Blender exited successfully but MP4 was not created. Log: {log_path}"
            )
    finally:
        script_path.unlink(missing_ok=True)
    return {"video": str(output), "log": str(log_path), "blender_version": info["version"]}
