"""A simple deterministic 2D motion-graphics renderer (Pillow + FFmpeg)."""

from __future__ import annotations

import itertools
import math
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from .caption_styles import draw_caption
from .captions import caption_at, load_srt
from .media import MediaToolError, require_tool
from .rig import resolve_rig_states
from .storyboard import validate_storyboard


def _font(size: int, font_path: str | None = None) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [font_path] if font_path else []
    candidates += [
        "C:/Windows/Fonts/Nirmala.ttf",
        "C:/Windows/Fonts/mangal.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _ease(value: float, mode: str) -> float:
    value = max(0.0, min(1.0, value))
    if mode == "ease_in_out":
        return value * value * (3 - 2 * value)
    if mode == "ease_out":
        return 1 - (1 - value) ** 3
    if mode == "ease_in":
        return value ** 3
    return value


def _state(obj: dict[str, Any], local_time: float, scene_duration: float) -> dict[str, Any]:
    base = {k: v for k, v in obj.items() if k not in {"keyframes", "type"}}
    frames = sorted(obj.get("keyframes", []), key=lambda item: float(item["t"]))
    if not frames:
        return base
    t = max(0.0, min(1.0, local_time / max(scene_duration, 1e-6)))
    if t <= float(frames[0]["t"]):
        return {**base, **{k: v for k, v in frames[0].items() if k != "t"}}
    if t >= float(frames[-1]["t"]):
        return {**base, **{k: v for k, v in frames[-1].items() if k != "t"}}
    for left, right in itertools.pairwise(frames):
        lt, rt = float(left["t"]), float(right["t"])
        if lt <= t <= rt:
            progress = _ease((t - lt) / max(rt - lt, 1e-6), right.get("ease", "linear"))
            result = dict(base)
            for key in set(left) | set(right):
                if key in {"t", "ease"}:
                    continue
                a, b = left.get(key, right.get(key)), right.get(key, left.get(key))
                if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                    result[key] = a + (b - a) * progress
                else:
                    result[key] = a if progress < 1 else b
            return result
    return base


def _draw_object(draw: ImageDraw.ImageDraw, obj: dict[str, Any], state: dict[str, Any], font_path: str | None) -> None:
    kind = obj["type"]
    x, y = float(state.get("x", 0)), float(state.get("y", 0))
    opacity = max(0, min(255, int(state.get("opacity", 255))))
    fill = state.get("fill", "#ffffff")
    if isinstance(fill, str) and fill.startswith("#") and len(fill) == 7 and opacity < 255:
        fill = tuple(bytes.fromhex(fill[1:])) + (opacity,)
    if kind == "rect":
        w, h = float(state.get("w", 100)), float(state.get("h", 100))
        radius = int(state.get("radius", 0))
        box = (x, y, x + w, y + h)
        if radius:
            draw.rounded_rectangle(box, radius=radius, fill=fill, outline=state.get("outline"))
        else:
            draw.rectangle(box, fill=fill, outline=state.get("outline"))
    elif kind == "ellipse":
        w, h = float(state.get("w", 100)), float(state.get("h", 100))
        draw.ellipse((x, y, x + w, y + h), fill=fill, outline=state.get("outline"))
    elif kind == "line":
        x2, y2 = float(state.get("x2", x + 100)), float(state.get("y2", y))
        draw.line((x, y, x2, y2), fill=fill, width=int(state.get("width", 4)))
    elif kind == "text":
        text = str(state.get("text", ""))
        size = int(state.get("font_size", 56))
        font = _font(size, font_path)
        anchor = state.get("anchor", "mm")
        draw.text((x, y), text, fill=fill, font=font, anchor=anchor, stroke_width=int(state.get("stroke_width", 0)), stroke_fill=state.get("stroke_fill"))


def _draw_image_layer(canvas: Image.Image, obj: dict[str, Any], state: dict[str, Any], cache: dict[str, Image.Image]) -> None:
    source_path = str(state.get("path", ""))
    if not source_path:
        raise ValueError("Image objects require a 'path' property.")
    if source_path not in cache:
        path = Path(source_path)
        if not path.is_file():
            raise FileNotFoundError(f"Storyboard image asset not found: {path}")
        cache[source_path] = Image.open(path).convert("RGBA")
    source = cache[source_path]
    x, y = int(state.get("x", 0)), int(state.get("y", 0))
    width = max(1, int(state.get("w", source.width)))
    height = max(1, int(state.get("h", source.height)))
    fit = state.get("fit", "cover")
    ratio = (max(width / source.width, height / source.height)
             if fit == "cover" else min(width / source.width, height / source.height))
    resized = source.resize((max(1, int(source.width * ratio)), max(1, int(source.height * ratio))), Image.Resampling.LANCZOS)
    if fit == "cover":
        left = (resized.width - width) // 2
        top = (resized.height - height) // 2
        resized = resized.crop((left, top, left + width, top + height))
    elif fit == "stretch":
        resized = source.resize((width, height), Image.Resampling.LANCZOS)
    else:
        layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        layer.alpha_composite(resized, ((width - resized.width) // 2, (height - resized.height) // 2))
        resized = layer
    opacity = max(0, min(255, int(state.get("opacity", 255))))
    if opacity < 255:
        alpha = resized.getchannel("A").point(lambda value: int(value * opacity / 255))
        resized.putalpha(alpha)
    rotation = float(state.get("rotation", 0))
    pivot = state.get("pivot")
    if rotation and pivot is not None:
        # Rotate this cut-out around a local joint pivot without clipping the limb.
        pivot_x, pivot_y = float(pivot[0]), float(pivot[1])
        radius = math.ceil(math.hypot(max(pivot_x, width - pivot_x), max(pivot_y, height - pivot_y))) + 2
        side = radius * 2 + 2
        part_layer = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        part_layer.alpha_composite(resized, (radius - round(pivot_x), radius - round(pivot_y)))
        part_layer = part_layer.rotate(
            rotation,
            resample=Image.Resampling.BICUBIC,
            center=(radius, radius),
            expand=False,
        )
        x = round(x + pivot_x - radius)
        y = round(y + pivot_y - radius)
        resized = part_layer
    elif rotation:
        resized = resized.rotate(rotation, resample=Image.Resampling.BICUBIC, expand=True)
        x -= (resized.width - width) // 2
        y -= (resized.height - height) // 2
    canvas.alpha_composite(resized, (x, y))


def _audio_filter_complex(
    has_narration: bool,
    has_music: bool,
    settings: dict[str, Any],
    has_sfx: bool = False,
) -> str:
    """Build a voice-forward mix with music ducking and optional procedural effects."""
    music_volume = float(settings.get("music_volume", 0.16))
    sfx_volume = float(settings.get("sfx_volume", 0.65))
    voice_target = float(settings.get("voice_target_lufs", -16))
    if not math.isfinite(music_volume) or not 0 <= music_volume <= 1:
        raise ValueError("music_volume must be between 0 and 1.")
    if not math.isfinite(sfx_volume) or not 0 <= sfx_volume <= 1:
        raise ValueError("sfx_volume must be between 0 and 1.")
    if not math.isfinite(voice_target) or not -23 <= voice_target <= -12:
        raise ValueError("voice_target_lufs must be between -23 and -12 LUFS.")

    if has_narration and has_music and has_sfx:
        return (
            f"[1:a]loudnorm=I={voice_target}:TP=-1.5:LRA=11,asplit=2[voice][voice_sc];"
            f"[2:a]volume={music_volume}[music];"
            "[music][voice_sc]sidechaincompress=threshold=0.025:ratio=8:attack=20:release=350[ducked];"
            f"[3:a]volume={sfx_volume}[sfx];"
            "[voice][ducked][sfx]amix=inputs=3:duration=first:dropout_transition=2,alimiter=limit=0.95[aout]"
        )
    if has_narration and has_sfx:
        return (
            f"[1:a]loudnorm=I={voice_target}:TP=-1.5:LRA=11[voice];"
            f"[2:a]volume={sfx_volume}[sfx];"
            "[voice][sfx]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[aout]"
        )
    if has_narration and has_music:
        return (
            f"[1:a]loudnorm=I={voice_target}:TP=-1.5:LRA=11,asplit=2[voice][voice_sc];"
            f"[2:a]volume={music_volume}[music];"
            "[music][voice_sc]sidechaincompress=threshold=0.025:ratio=8:"
            "attack=20:release=350[ducked];"
            "[voice][ducked]amix=inputs=2:duration=first:dropout_transition=2,"
            "alimiter=limit=0.95[aout]"
        )
    if has_narration:
        return f"[1:a]loudnorm=I={voice_target}:TP=-1.5:LRA=11,alimiter=limit=0.95[aout]"
    if has_music and has_sfx:
        return (
            f"[1:a]volume={music_volume}[music];"
            f"[2:a]volume={sfx_volume}[sfx];"
            "[music][sfx]amix=inputs=2:duration=longest,alimiter=limit=0.95[aout]"
        )
    if has_music:
        return f"[1:a]volume={music_volume},loudnorm=I=-20:TP=-1.5:LRA=11,alimiter=limit=0.95[aout]"
    if has_sfx:
        return f"[1:a]volume={sfx_volume},alimiter=limit=0.95[aout]"
    raise ValueError("At least one audio input is required.")


def render_storyboard(
    storyboard: dict[str, Any],
    output: str | Path,
    narration: str | Path | None = None,
    font_path: str | None = None,
    captions_path: str | Path | None = None,
    music_path: str | Path | None = None,
    sfx_path: str | Path | None = None,
) -> Path:
    validate_storyboard(storyboard)
    settings = storyboard.get("settings", {})
    width, height = int(settings.get("width", 1080)), int(settings.get("height", 1920))
    fps = int(settings.get("fps", 30))
    duration = max(float(scene["end"]) for scene in storyboard["scenes"])
    captions = load_srt(captions_path) if captions_path else []
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = require_tool("ffmpeg")
    with tempfile.TemporaryDirectory(prefix="aivs-frames-") as temp:
        frame_dir = Path(temp)
        total_frames = math.ceil(duration * fps)
        image_cache: dict[str, Image.Image] = {}
        for frame_no in range(total_frames):
            timestamp = frame_no / fps
            scene = next(
                (s for s in storyboard["scenes"] if float(s["start"]) <= timestamp < float(s["end"])),
                storyboard["scenes"][-1],
            )
            background = scene.get("background", "#111827")
            image = Image.new("RGBA", (width, height), background)
            draw = ImageDraw.Draw(image, "RGBA")
            local = timestamp - float(scene["start"])
            scene_duration = float(scene["end"]) - float(scene["start"])
            rigged_states = resolve_rig_states(
                scene.get("objects", []), local, scene_duration, _state
            )
            for obj, state in rigged_states:
                if obj["type"] == "image":
                    _draw_image_layer(image, obj, state, image_cache)
                else:
                    _draw_object(draw, obj, state, font_path)
            active_caption = caption_at(captions, timestamp) if captions else None
            if active_caption:
                draw_caption(image, active_caption, settings, font_path)
            image.convert("RGB").save(frame_dir / f"frame_{frame_no:06d}.jpg", quality=92)
        command = [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-framerate", str(fps), "-i", str(frame_dir / "frame_%06d.jpg"),
        ]
        audio_inputs = 0
        if narration:
            audio_path = Path(narration)
            if not audio_path.is_file():
                raise FileNotFoundError(audio_path)
            command += ["-i", str(audio_path)]
            audio_inputs += 1
        if music_path:
            music_file = Path(music_path)
            if not music_file.is_file():
                raise FileNotFoundError(music_file)
            command += ["-stream_loop", "-1", "-i", str(music_file)]
            audio_inputs += 1
        if sfx_path:
            sfx_file = Path(sfx_path)
            if not sfx_file.is_file():
                raise FileNotFoundError(sfx_file)
            command += ["-i", str(sfx_file)]
            audio_inputs += 1
        if audio_inputs:
            command += [
                "-map", "0:v:0",
                "-filter_complex",
                _audio_filter_complex(bool(narration), bool(music_path), settings, has_sfx=bool(sfx_path)),
                "-map", "[aout]", "-shortest",
            ]
        command += [
            "-c:v", settings.get("video_codec", "libx264"),
            "-preset", settings.get("preset", "medium"),
            "-crf", str(settings.get("crf", 18)),
            "-pix_fmt", "yuv420p",
        ]
        if audio_inputs:
            command += ["-c:a", "aac", "-b:a", settings.get("audio_bitrate", "192k")]
        else:
            command += ["-an"]
        command += ["-movflags", "+faststart", str(output_path)]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode:
            raise MediaToolError(result.stderr.strip() or "FFmpeg render failed")
    return output_path
