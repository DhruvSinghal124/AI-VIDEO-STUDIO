"""Voice-first dialogue rendering with per-speaker and per-line prosody presets.

The current adapter uses network-connected Edge TTS. Emotion labels select rate/pitch
presets; they are not true emotion-conditioned acting. Human audition remains required.
"""
from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from .media import require_tool
from .pronunciation import (
    apply_pronunciation_lexicon,
    validate_pronunciation_lexicon,
)


def load_voice_config(path: str | Path) -> dict[str, Any]:
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(config.get("speakers"), dict) or not config["speakers"]:
        raise ValueError("Voice config must define a non-empty 'speakers' object.")
    if not isinstance(config.get("emotions"), dict) or not config["emotions"]:
        raise ValueError("Voice config must define a non-empty 'emotions' object.")
    for name, speaker in config["speakers"].items():
        if not isinstance(speaker, dict) or not str(speaker.get("voice", "")).strip():
            raise ValueError(f"Speaker {name!r} must define a non-empty voice.")
    for name, emotion in config["emotions"].items():
        if not isinstance(emotion, dict) or "rate" not in emotion or "pitch" not in emotion:
            raise ValueError(f"Emotion {name!r} must define rate and pitch.")
    config["pronunciation"] = validate_pronunciation_lexicon(
        config.get("pronunciation", {})
    )
    return config


def validate_dialogue(data: dict[str, Any], config: dict[str, Any]) -> None:
    if not isinstance(data, dict):
        raise TypeError("Dialogue script root must be an object.")
    segments = data.get("segments")
    if not isinstance(segments, list) or not segments:
        raise ValueError("Dialogue script must contain a non-empty 'segments' list.")
    for index, segment in enumerate(segments, start=1):
        if not isinstance(segment, dict):
            raise TypeError(f"Segment {index} must be an object.")
        if not isinstance(segment.get("text"), str) or not segment["text"].strip():
            raise ValueError(f"Segment {index} has empty or invalid text.")
        speaker = segment.get("speaker", "narrator")
        emotion = segment.get("emotion", "neutral")
        if speaker not in config["speakers"]:
            raise ValueError(f"Segment {index} uses unknown speaker: {speaker}")
        if emotion not in config["emotions"]:
            raise ValueError(f"Segment {index} uses unknown emotion: {emotion}")
        pause = segment.get("pause_after_ms", 0)
        if isinstance(pause, bool) or not isinstance(pause, int) or not 0 <= pause <= 5000:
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
    ffprobe = require_tool("ffprobe")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    async def generate(parts_dir: Path) -> tuple[list[Path], list[dict[str, Any]]]:
        rendered: list[Path] = []
        timings: list[dict[str, Any]] = []
        cursor = 0.0
        for index, segment in enumerate(script["segments"], start=1):
            speaker = config["speakers"][segment.get("speaker", "narrator")]
            emotion = config["emotions"][segment.get("emotion", "neutral")]
            part = parts_dir / f"speech_{index:03d}.mp3"
            spoken_text, _ = apply_pronunciation_lexicon(
                segment["text"], config.get("pronunciation", {})
            )
            await _synthesize_segment(
                spoken_text, speaker["voice"], emotion["rate"], emotion["pitch"], part
            )
            rendered.append(part)
            probe = await asyncio.create_subprocess_exec(
                ffprobe, "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(part),
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            )
            probe_stdout, probe_stderr = await probe.communicate()
            if probe.returncode:
                raise RuntimeError(probe_stderr.decode("utf-8", errors="replace")
                                   or "Could not inspect generated speech duration.")
            speech_duration = float(probe_stdout.decode("utf-8").strip())
            timings.append({
                "speaker": segment.get("speaker", "narrator"),
                "start": round(cursor, 4), "end": round(cursor + speech_duration, 4),
                "text": segment["text"],
            })
            cursor += speech_duration
            pause_ms = segment.get("pause_after_ms", 0)
            if pause_ms:
                silence = parts_dir / f"pause_{index:03d}.mp3"
                command = [
                    ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                    "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                    "-t", f"{pause_ms / 1000:.3f}", "-codec:a", "libmp3lame",
                    "-q:a", "7", str(silence),
                ]
                process = await asyncio.create_subprocess_exec(
                    *command,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                _, stderr = await process.communicate()
                if process.returncode:
                    raise RuntimeError(stderr.decode("utf-8", errors="replace"))
                rendered.append(silence)
                cursor += pause_ms / 1000
        return rendered, timings

    with tempfile.TemporaryDirectory(prefix="aivs-voice-") as temp:
        work = Path(temp)
        parts, timings = asyncio.run(generate(work))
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
        result = subprocess.run(command, check=False, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr.strip() or "FFmpeg dialogue concatenation failed")
        output.with_suffix(".timings.json").write_text(
            json.dumps({"segments": timings}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return output


def create_audition_scripts(
    source_script: str | Path,
    output_dir: str | Path,
    config_path: str | Path = "config/voice_profiles.json",
) -> list[Path]:
    """Create one-line-per-emotion audition scripts for every configured speaker."""
    source = json.loads(Path(source_script).read_text(encoding="utf-8"))
    config = load_voice_config(config_path)
    validate_dialogue(source, config)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    first = source["segments"][0]
    paths: list[Path] = []
    for speaker_name in config["speakers"]:
        for emotion in config["emotions"]:
            candidate = {
                "title": f"Audition — {speaker_name} — {emotion}",
                "language": source.get("language", config.get("language", "hi-IN")),
                "segments": [{
                    "speaker": speaker_name,
                    "emotion": emotion,
                    "text": first["text"],
                    "pause_after_ms": 0,
                }],
            }
            path = output / f"audition_{speaker_name}_{emotion}.json"
            path.write_text(
                json.dumps(candidate, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            paths.append(path)
    return paths

def render_audition_set(
    source_script: str | Path,
    output_dir: str | Path,
    config_path: str | Path = "config/voice_profiles.json",
) -> list[Path]:
    """Generate one MP3 per configured speaker/emotion candidate."""
    scripts = create_audition_scripts(source_script, output_dir, config_path)
    outputs: list[Path] = []
    for script_path in scripts:
        output_path = Path(output_dir) / f"{script_path.stem}.mp3"
        outputs.append(render_dialogue(script_path, output_path, config_path))
    return outputs
