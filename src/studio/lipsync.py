"""Audio-driven mouth cue extraction and application to storyboard viseme sprites.

Rhubarb's phonetic recognizer is language-independent (including Hindi audio), though
its phonetic estimates are less precise than its English PocketSphinx recognizer.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

VISEME_MAP = {key: key for key in "ABCDEFGHX"}


def generate_viseme_cues(
    audio_path: str | Path,
    dialogue_text: str,
    output_path: str | Path,
    *,
    executable: str | None = None,
) -> dict[str, Any] | None:
    """Run Rhubarb Lip Sync phonetic analysis and save timestamped mouth cues."""
    binary = executable or shutil.which("rhubarb")
    if not binary:
        return None
    audio = Path(audio_path)
    if not audio.is_file():
        raise FileNotFoundError(audio)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    dialog_file = output.with_suffix(".dialog.txt")
    dialog_file.write_text(dialogue_text.strip() + "\n", encoding="utf-8")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is required to prepare audio for Rhubarb Lip Sync.")
    with tempfile.TemporaryDirectory(prefix="aivs-rhubarb-") as temp:
        wav_path = Path(temp) / "dialogue.wav"
        converted = subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(audio),
             "-ac", "1", "-ar", "22050", "-sample_fmt", "s16", str(wav_path)],
            capture_output=True, text=True, check=False, timeout=300,
        )
        if converted.returncode:
            raise RuntimeError(converted.stderr.strip() or "Could not prepare audio for lip-sync.")
        command = [
            binary, "-r", "phonetic", "-f", "json", "-o", str(output),
            "-d", str(dialog_file), str(wav_path),
        ]
        result = subprocess.run(command, capture_output=True, text=True, check=False, timeout=300)
        if result.returncode:
            raise RuntimeError(result.stderr.strip() or "Rhubarb phonetic lip-sync failed.")
    payload = json.loads(output.read_text(encoding="utf-8"))
    cues = payload.get("mouthCues")
    if not isinstance(cues, list):
        raise ValueError("Rhubarb output does not contain mouthCues.")
    normalized = []
    for cue in cues:
        start, end = float(cue["start"]), float(cue["end"])
        value = str(cue["value"]).upper()
        if end <= start or value not in VISEME_MAP:
            continue
        normalized.append({"start": start, "end": end, "value": VISEME_MAP[value]})
    normalized.sort(key=lambda cue: cue["start"])
    payload["mouthCues"] = normalized
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def apply_viseme_cues(\n    storyboard: dict[str, Any], payload: dict[str, Any],\n    speaker_timings: list[dict[str, Any]] | None = None,\n) -> int:
    """Turn absolute Rhubarb cue times into scene-local mouth sprite keyframes."""
    cues = payload.get("mouthCues", [])
    applied = 0
    for scene in storyboard.get("scenes", []):
        scene_start = float(scene["start"])
        scene_end = float(scene["end"])
        duration = scene_end - scene_start
        for obj in scene.get("objects", []):
            paths = obj.get("viseme_paths")
            if obj.get("type") != "image" or not isinstance(paths, dict):
                continue
            active = next(
                (cue for cue in cues if float(cue["start"]) <= scene_start < float(cue["end"])),
                None,
            )
            first_value = active["value"] if active else "X"
            keyframes = [{"t": 0.0, "path": paths.get(first_value, paths["X"])}]
            for cue in cues:
                start = max(scene_start, float(cue["start"]))
                end = min(scene_end, float(cue["end"]))
                if end <= start or start <= scene_start:
                    continue
                value = cue["value"]
                keyframes.append({
                    "t": min(1.0, max(0.0, (start - scene_start) / duration)),
                    "path": paths.get(value, paths["X"]),
                })
                applied += 1
            keyframes.append({"t": 1.0, "path": paths["X"]})
            obj["keyframes"] = keyframes
    return applied
