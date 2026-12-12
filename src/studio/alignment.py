"""Word-timestamp caption generation from approved narration audio.

The optional faster-whisper backend estimates word boundaries while transcribing.
This is not forced alignment; review timing and transcript text before publication.
"""
from __future__ import annotations

import json
import math
from collections.abc import Iterable
from pathlib import Path
from typing import Any


def _format_srt_time(seconds: float) -> str:
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError("Caption timestamp must be a finite non-negative number.")
    millis = round(seconds * 1000)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    whole_seconds, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{millis:03}"


def group_word_timestamps(
    words: Iterable[Any],
    *,
    max_words: int = 5,
    max_chars: int = 32,
    max_gap_seconds: float = 0.55,
) -> list[dict[str, float | str]]:
    """Group decoder word timestamps into readable, short subtitle cues."""
    if max_words < 1 or max_chars < 1:
        raise ValueError("max_words and max_chars must be positive.")
    if not math.isfinite(max_gap_seconds) or max_gap_seconds < 0:
        raise ValueError("max_gap_seconds must be finite and non-negative.")

    cues: list[dict[str, float | str]] = []
    current: list[tuple[float, float, str]] = []

    def flush() -> None:
        if not current:
            return
        cues.append({
            "start": current[0][0],
            "end": current[-1][1],
            "text": " ".join(item[2] for item in current),
        })
        current.clear()

    for word in words:
        text = str(getattr(word, "word", "")).strip()
        if not text:
            continue
        try:
            start = float(word.start)
            end = float(word.end)
        except (AttributeError, TypeError, ValueError) as exc:
            raise ValueError("Each word needs numeric start and end timestamps.") from exc
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end <= start:
            raise ValueError(f"Invalid word timing for {text!r}: {start}–{end}.")
        if current:
            previous_end = current[-1][1]
            candidate_text = " ".join([item[2] for item in current] + [text])
            punctuation_ended = current[-1][2].endswith((".", "!", "?", "।", "…"))
            if (
                len(current) >= max_words
                or len(candidate_text) > max_chars
                or start - previous_end > max_gap_seconds
                or punctuation_ended
            ):
                flush()
        current.append((start, end, text))
    flush()
    return cues


def write_srt(cues: list[dict[str, float | str]], output_path: str | Path) -> Path:
    """Write validated caption cues to UTF-8 SRT."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    blocks: list[str] = []
    previous_end = -1.0
    for index, cue in enumerate(cues, start=1):
        start = float(cue["start"])
        end = float(cue["end"])
        text = str(cue["text"]).strip()
        if not text or not math.isfinite(start) or not math.isfinite(end):
            raise ValueError(f"Caption {index} has invalid time or empty text.")
        if start < 0 or end <= start or start < previous_end:
            raise ValueError(f"Caption {index} overlaps or has invalid timing.")
        previous_end = end
        blocks.append(
            f"{index}\n{_format_srt_time(start)} --> {_format_srt_time(end)}\n{text}"
        )
    output.write_text("\n\n".join(blocks) + ("\n" if blocks else ""), encoding="utf-8")
    return output


def transcribe_audio_to_srt(
    audio_path: str | Path,
    output_path: str | Path,
    *,
    model_size: str = "small",
    language: str | None = "hi",
    device: str = "cpu",
    compute_type: str | None = None,
    max_words: int = 5,
    max_chars: int = 32,
) -> dict[str, Any]:
    """Transcribe approved audio with decoder word timestamps and export SRT + metadata."""
    source = Path(audio_path)
    if not source.is_file():
        raise FileNotFoundError(source)
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError('Install the optional backend with: pip install -e ".[audio]"') from exc

    selected_compute = compute_type or ("int8" if device == "cpu" else "float16")
    model = WhisperModel(model_size, device=device, compute_type=selected_compute)
    segments, info = model.transcribe(
        str(source),
        language=None if language in (None, "", "auto") else language,
        vad_filter=True,
        word_timestamps=True,
        beam_size=5,
    )
    segment_list = list(segments)
    words = [
        word
        for segment in segment_list
        for word in (getattr(segment, "words", None) or [])
    ]
    if not words:
        raise RuntimeError(
            "The transcription backend returned no word timestamps; no SRT was created."
        )
    cues = group_word_timestamps(words, max_words=max_words, max_chars=max_chars)
    srt_path = write_srt(cues, output_path)
    word_timings = [
        {"word": str(word.word).strip(), "start": float(word.start), "end": float(word.end)}
        for word in words
        if str(getattr(word, "word", "")).strip()
    ]
    metadata = {
        "source_audio": str(source.resolve()),
        "output_srt": str(srt_path.resolve()),
        "model": model_size,
        "device": device,
        "compute_type": selected_compute,
        "detected_language": getattr(info, "language", None),
        "language_probability": getattr(info, "language_probability", None),
        "segment_count": len(segment_list),
        "word_count": len(words),
        "word_timings": word_timings,
        "transcript": " ".join(item["word"] for item in word_timings),
        "caption_count": len(cues),
        "timing_method": "faster-whisper decoder word timestamps; not forced alignment",
        "human_review_required": True,
    }
    metadata_path = srt_path.with_suffix(".alignment.json")
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    metadata["metadata_json"] = str(metadata_path.resolve())
    return metadata
