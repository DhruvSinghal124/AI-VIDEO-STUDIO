"""Voice-first dialogue rendering with per-speaker and per-line prosody presets.

This initial adapter uses Edge TTS (network required). Emotion presets adjust rate/pitch;
they do not guarantee expressive acting. Human audition remains mandatory.
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from .media import require_tool


def load_voice_config(path: str | Path) -> dict[str, Any]:
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(config.get("speakers"), dict) or not config["speakers"]:
        raise ValueError("Voice config must define a non-empty 'speakers' object.")
    if not isinstance(config.get("emotions"), dict) or not config["emotions"]:
        raise ValueError("Voice config must define a non-empty 'emotions' object.")
    return config


def validate_dialogue(data: dict[str, Any], config: dict[str, Any]) -> None:
    segments = data.get("segments")
    if not isinstance(segments, list) or not segments:
        raise ValueError("Dialogue script must contain a non-empty 'segments' list.")
    for index, segment in enumerate(segments, start=1):
        if not isinstance(segment, dict):
            raise TypeError(f"Segment {index} must be an object.")
        if not str(segment.get("text", "")).strip():
            raise ValueError(f"Segment {index} has empty text.")
        speaker = segment.get("speaker", "narrator")
        emotion = segment.get("emotion", "neutral")
        if speaker not in config["speakers"]:
            raise ValueError(f"Segment {index} uses unknown speaker: {speaker}")
        if emotion not in config["emotions"]:
            raise ValueError(f"Segment {index} uses unknown emotion: {emotion}")
        pause = segment.get("pause_after_ms", 0)
        if not isinstance(pause, int) or pause < 0 or pause > 5000:
            raise ValueError(f"Segment {index} pause_after_ms must be 0–5000.")


async def _synthesize_segment(text: str, voice: str, rate: str, pitch: str, path: Path) -> None:
    try:
        import edge_tts
    except ImportError as exc:
        raise RuntimeError("Install with: pip install -e '.[voice]'") from exc
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(path))


def render_dialogue(
    script_path: str | Path,
    output_path: str | Path,
    config_path: str | Path = "config/voice_profiles.json",
) -> Path:
    """Render a JSON dialogue script to one MP3 with speaker changes and intentional pauses."""
    script = json.loads(Path(script_path).read_text(encoding="utf-8"))
    config = load_voice_config(config_path)
    validate_dialogue(script, config)
    ffmpeg = require_tool("ffmpeg")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    async def generate(parts_dir: Path) -> list[Path]:
        rendered: list[Path] = []
        for index, segment in enumerate(script["segments"], start=1):
            speaker = config["speakers"][segment.get("speaker", "narrator")]
            emotion = config["emotions"][segment.get("emotion", "neutral")]
            part = parts_dir / f"speech_{index:03d}.mp3"
            await _synthesize_segment(
                segment["text"],
                speaker["voice"],
                emotion["rate"],
                emotion["pitch"],
                part,
            )
            rendered.append(part)
            pause_ms = segment.get("pause_after_ms", 0)
            if pause_ms:
                silence = parts_dir / f"pause_{index:03d}.mp3"
                command = [
                    ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                    "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                    "-t", f"{pause_ms / 1000:.3f}", "-codec:a", "libmp3lame",
                    "-q:a", "7", str(silence),
                ]
                process = await asyncio.create_subprocess_exec(\n                    *command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE\n                )\n                _, stderr = await process.communicate()\n                if process.returncode:\n                    raise RuntimeError(stderr.decode("utf-8", errors="replace"))
                rendered.append(silence)
        return rendered

    with tempfile.TemporaryDirectory(prefix="aivs-voice-") as temp:
        work = Path(temp)
        parts = asyncio.run(generate(work))
        concat = work / "concat.txt"
        concat.write_text(
            "".join(f"file '{part.as_posix()}'\n" for part in parts),
            encoding="utf-8",
        )
        command = [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat),
            "-codec:a", "libmp3lame", "-q:a", "2", str(output),
        ]
        subprocess.run(command, check=True, capture_output=True)
    return output


def create_audition_scripts(
    source_script: str | Path,
    output_dir: str | Path,
    config_path: str | Path = "config/voice_profiles.json",
) -> list[Path]:
    """Create one-line-per-emotion audition scripts for listening comparisons."""
    source = json.loads(Path(source_script).read_text(encoding="utf-8"))
    config = load_voice_config(config_path)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    first = source["segments"][0]
    speaker = first.get("speaker", "narrator")
    paths = []
    for emotion in config["emotions"]:
        candidate = {
            "title": f"Audition — {emotion}",
            "language": source.get("language", "hi-IN"),
            "segments": [{
                "speaker": speaker,
                "emotion": emotion,
                "text": first["text"],
                "pause_after_ms": 0,
            }],
        }
        path = output / f"audition_{emotion}.json"
        path.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        paths.append(path)
    return paths
