"""Reference-audio profiling: acoustic measurements, listenable extracts and optional Hindi ASR."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

from .media import MediaToolError, probe_media, require_tool


def parse_audio_diagnostics(log: str, duration_seconds: float) -> dict[str, Any]:
    """Parse FFmpeg ebur128/astats/silencedetect output without guessing subjective traits."""
    def metric(pattern: str) -> float | None:
        match = re.search(pattern, log, flags=re.IGNORECASE | re.MULTILINE)
        return float(match.group(1)) if match else None

    silence_events: list[tuple[str, float]] = []
    for match in re.finditer(r"silence_start:\s*([0-9.]+)", log):
        silence_events.append(("start", float(match.group(1))))
    for match in re.finditer(r"silence_end:\s*([0-9.]+)", log):
        silence_events.append(("end", float(match.group(1))))
    silence_events.sort(key=lambda item: item[1])

    silence_intervals: list[dict[str, float]] = []
    opened: float | None = None
    for event, timestamp in silence_events:
        if event == "start":
            opened = timestamp
        elif opened is not None and timestamp >= opened:
            silence_intervals.append({
                "start": opened, "end": timestamp, "duration": timestamp - opened,
            })
            opened = None
    if opened is not None and duration_seconds >= opened:
        silence_intervals.append({
            "start": opened, "end": duration_seconds,
            "duration": duration_seconds - opened,
        })

    integrated = metric(r"\bI:\s*(-?[0-9.]+)\s*LUFS")
    loudness_range = metric(r"\bLRA:\s*([0-9.]+)\s*LU")
    true_peak = metric(r"\bPeak:\s*(-?[0-9.]+)\s*dBFS")
    rms = metric(r"RMS level dB:\s*(-?[0-9.]+)")
    sample_peak = metric(r"Peak level dB:\s*(-?[0-9.]+)")
    silence_seconds = sum(item["duration"] for item in silence_intervals)
    return {
        "integrated_loudness_lufs": integrated,
        "loudness_range_lu": loudness_range,
        "true_peak_dbfs": true_peak,
        "rms_level_db": rms,
        "sample_peak_db": sample_peak,
        "silence_intervals": silence_intervals,
        "silence_seconds": round(silence_seconds, 3),
        "silence_ratio": round(silence_seconds / duration_seconds, 4) if duration_seconds > 0 else None,
    }


def speech_metrics(segments: list[dict[str, Any]], duration_seconds: float) -> dict[str, Any]:
    """Summarize ASR word timings; these are estimates and need Hindi proofreading."""
    words: list[dict[str, Any]] = []
    text_parts: list[str] = []
    for segment in segments:
        text = str(segment.get("text", "")).strip()
        if text:
            text_parts.append(text)
        for word in segment.get("words") or []:
            token = str(word.get("word", "")).strip()
            if token:
                words.append({
                    "word": token,
                    "start": float(word.get("start", 0.0)),
                    "end": float(word.get("end", 0.0)),
                })
    speech_duration = (
        max((word["end"] for word in words), default=0.0)
        - min((word["start"] for word in words), default=0.0)
    )
    count = len(words) if words else sum(len(part.split()) for part in text_parts)
    return {
        "transcript": " ".join(text_parts),
        "word_count_estimate": count,
        "timed_word_count": len(words),
        "speech_duration_seconds": round(max(0.0, speech_duration), 3),
        "words_per_minute_estimate": (
            round(count * 60 / speech_duration, 1) if speech_duration > 0 else None
        ),
        "words": words,
        "transcription_note": "Automatic speech recognition; manually correct Hindi matras, names, code-switching and punctuation.",
    }


def _extract_audio(source: Path, destination: Path) -> None:
    ffmpeg = require_tool("ffmpeg")
    destination.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
         "-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
         str(destination)],
        capture_output=True, text=True, check=False, timeout=900,
    )
    if result.returncode:
        raise MediaToolError(result.stderr.strip() or f"Could not extract audio from {source.name}")


def _measure_audio(wav_path: Path, duration_seconds: float) -> dict[str, Any]:
    ffmpeg = require_tool("ffmpeg")
    filters = "silencedetect=noise=-42dB:d=0.25,ebur128=framelog=verbose,astats=metadata=0:reset=0"
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-nostats", "-i", str(wav_path),
         "-af", filters, "-f", "null", "-"],
        capture_output=True, text=True, check=False, timeout=900,
    )
    if result.returncode:
        raise MediaToolError(result.stderr.strip() or f"Audio analysis failed for {wav_path.name}")
    return parse_audio_diagnostics((result.stderr or "") + (result.stdout or ""), duration_seconds)


def _transcribe(wav_path: Path, model: Any, language: str) -> tuple[dict[str, Any], dict[str, Any]]:
    selected_language = None if language.lower() == "auto" else language
    segments_iter, info = model.transcribe(
        str(wav_path), language=selected_language, vad_filter=True, beam_size=5,
        word_timestamps=True,
    )
    segments = []
    for segment in segments_iter:
        segments.append({
            "start": float(segment.start),
            "end": float(segment.end),
            "text": segment.text,
            "words": [
                {"word": word.word, "start": float(word.start), "end": float(word.end)}
                for word in (segment.words or [])
            ],
        })
    return speech_metrics(segments, 0.0), {
        "detected_language": info.language,
        "language_probability": round(float(info.language_probability), 4),
    }


def _markdown_report(records: list[dict[str, Any]]) -> str:
    lines = [
        "# Reference audio analysis",
        "",
        "Acoustic measurements and optional ASR. Subjective voice, emotion, music and SFX descriptions require listening.",
        "",
        "| Video | Status | Language | Integrated LUFS | LRA | Silence | Words/min | Listen file |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    for item in records:
        metrics = item.get("acoustics", {})
        speech = item.get("speech", {})
        language = item.get("language", {}).get("detected_language", "—")
        listen = item.get("listen_wav", "—")
        lines.append(
            f"| {item['filename']} | {item['status']} | {language} | "
            f"{metrics.get('integrated_loudness_lufs', '—')} | "
            f"{metrics.get('loudness_range_lu', '—')} | "
            f"{metrics.get('silence_seconds', '—')} s | "
            f"{speech.get('words_per_minute_estimate', '—')} | {listen} |"
        )
    lines.extend([
        "",
        "## Listening review still required",
        "",
        "- Voice timbre, delivery, emotion, music genre, ambience and SFX need human listening.",
        "- Verify ASR transcripts, especially Hindi matras, names and Hinglish code-switching.",
        "- Use the WAV extracts to listen to each full reference without the video track.",
        "",
    ])
    return "\n".join(lines)


def analyze_reference_audio(
    input_dir: str | Path = "references",
    output_dir: str | Path = "work/reference_audio",
    *,
    model_size: str = "small",
    language: str = "hi",
    transcribe: bool = True,
    expected_count: int = 12,
    device: str = "cpu",
) -> dict[str, Any]:
    """Analyze every VIDEO_NN.mp4; keep raw source videos out of the repository."""
    source_dir, target_dir = Path(input_dir), Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    model = None
    if transcribe:
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:
            raise RuntimeError('Install transcription support with: pip install -e ".[audio]"') from exc
        compute_type = "int8" if device == "cpu" else "float16"
        model = WhisperModel(model_size, device=device, compute_type=compute_type)

    records: list[dict[str, Any]] = []
    for index in range(1, expected_count + 1):
        filename = f"VIDEO_{index:02d}.mp4"
        source = source_dir / filename
        if not source.is_file():
            records.append({"id": index, "filename": filename, "status": "MISSING"})
            continue
        stem = f"VIDEO_{index:02d}"
        wav = target_dir / f"{stem}.listen.wav"
        record: dict[str, Any] = {
            "id": index, "filename": filename, "status": "ERROR",
            "human_listening_review": "PENDING",
            "subjective_voice_profile": "NOT_INFERRED",
            "music_sfx_profile": "PENDING HUMAN LISTENING",
        }
        try:
            metadata = probe_media(source)
            if not metadata["has_audio"]:
                raise MediaToolError("No audio stream found.")
            _extract_audio(source, wav)
            record["metadata"] = metadata
            record["listen_wav"] = str(wav)
            record["acoustics"] = _measure_audio(wav, metadata["duration_seconds"])
            if model is not None:
                speech, language_info = _transcribe(wav, model, language)
                record["speech"] = speech
                record["language"] = language_info
                transcript_path = target_dir / f"{stem}.transcript.txt"
                transcript_path.write_text(speech["transcript"] + "\n", encoding="utf-8")
                record["transcript_file"] = str(transcript_path)
            else:
                record["speech"] = {"status": "NOT_RUN"}
            record["status"] = "ANALYZED"
        except (MediaToolError, FileNotFoundError, OSError, ValueError, subprocess.SubprocessError) as exc:
            record["error"] = str(exc)
        records.append(record)
        print(f"[{record['status']}] {filename}")

    report = {
        "source_directory": str(source_dir.resolve()),
        "output_directory": str(target_dir.resolve()),
        "reference_count": expected_count,
        "analyzed_count": sum(item["status"] == "ANALYZED" for item in records),
        "missing_count": sum(item["status"] == "MISSING" for item in records),
        "error_count": sum(item["status"] == "ERROR" for item in records),
        "transcription_enabled": transcribe,
        "records": records,
        "evidence_limits": [
            "ASR is not a verified transcript.",
            "Acoustic measurements do not identify voice identity, emotion or music genre.",
            "A human must listen to each WAV and complete the subjective review.",
        ],
    }
    (target_dir / "audio_profile_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (target_dir / "audio_profile_report.md").write_text(
        _markdown_report(records), encoding="utf-8"
    )
    return report
