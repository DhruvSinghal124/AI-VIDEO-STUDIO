"""Heuristic QA for Hindi speech, Rhubarb viseme timing and speaker turns."""

from __future__ import annotations

import json
import itertools
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any


def _normalise_text(value: str) -> str:
    return " ".join(re.findall(r"[\w]+", value.casefold(), flags=re.UNICODE))


def _overlap(start: float, end: float, intervals: list[dict[str, Any]]) -> float:
    return sum(
        max(0.0, min(end, float(item["end"])) - max(start, float(item["start"])))
        for item in intervals
    )


def evaluate_lipsync(
    word_timings: list[dict[str, Any]],
    viseme_payload: dict[str, Any] | None,
    expected_dialogue: str,
    *,
    speaker_timings: list[dict[str, Any]] | None = None,
    silence_gap_seconds: float = 0.45,
) -> dict[str, Any]:
    """Compare ASR word timings with mouth cues and the intended Hindi/Hinglish script.

    This is a diagnostic proxy, not a visual ground-truth lip-sync measurement.
    """
    cues = (viseme_payload or {}).get("mouthCues", [])
    if not word_timings or not cues:
        return {
            "status": "UNAVAILABLE",
            "alignment_health_score": None,
            "reason": "ASR word timings or Rhubarb mouth cues are unavailable.",
            "human_review_required": True,
        }

    ordered_cues = sorted(
        [
            {
                "start": float(cue["start"]),
                "end": float(cue["end"]),
                "value": str(cue.get("value", "X")).upper(),
            }
            for cue in cues
            if float(cue.get("end", 0)) > float(cue.get("start", 0))
        ],
        key=lambda cue: cue["start"],
    )
    active_cues = [cue for cue in ordered_cues if cue["value"] != "X"]
    valid_words = [
        {"word": str(item["word"]), "start": float(item["start"]), "end": float(item["end"])}
        for item in word_timings
        if str(item.get("word", "")).strip() and float(item["end"]) > float(item["start"])
    ]
    if not valid_words or not ordered_cues:
        return {
            "status": "UNAVAILABLE",
            "alignment_health_score": None,
            "reason": "No valid timed words or mouth cues were available.",
            "human_review_required": True,
        }

    total_word_duration = sum(item["end"] - item["start"] for item in valid_words)
    covered_word_duration = sum(
        min(
            item["end"] - item["start"],
            _overlap(item["start"], item["end"], ordered_cues),
        )
        for item in valid_words
    )
    speech_coverage = covered_word_duration / total_word_duration if total_word_duration else 0.0

    gaps = []
    for previous, current in itertools.pairwise(valid_words):
        gap_start, gap_end = previous["end"], current["start"]
        if gap_end - gap_start >= silence_gap_seconds:
            gaps.append({"start": gap_start, "end": gap_end})
    total_gap_duration = sum(item["end"] - item["start"] for item in gaps)
    open_during_gaps = sum(_overlap(item["start"], item["end"], active_cues) for item in gaps)
    silence_control = (
        1.0 - min(1.0, open_during_gaps / total_gap_duration)
        if total_gap_duration else 1.0
    )

    transcript = " ".join(item["word"] for item in valid_words)
    expected = _normalise_text(expected_dialogue)
    observed = _normalise_text(transcript)
    script_similarity = (
        SequenceMatcher(None, expected, observed).ratio() if expected and observed else 0.0
    )

    cue_overlaps = sum(
        current["start"] < previous["end"] - 0.01
        for previous, current in itertools.pairwise(ordered_cues)
    )
    timeline_integrity = 1.0 - min(1.0, cue_overlaps / max(1, len(ordered_cues) - 1))

    speaker_coverage = None
    if speaker_timings:
        matched = 0
        for word in valid_words:
            midpoint = (word["start"] + word["end"]) / 2
            if any(
                float(turn["start"]) <= midpoint <= float(turn["end"])
                for turn in speaker_timings
                if "start" in turn and "end" in turn
            ):
                matched += 1
        speaker_coverage = matched / len(valid_words)

    score = (
        0.45 * speech_coverage
        + 0.25 * script_similarity
        + 0.20 * timeline_integrity
        + 0.10 * silence_control
    ) * 100
    warnings = []
    if speech_coverage < 0.90:
        warnings.append("Some spoken-word intervals are not covered by Rhubarb mouth cues.")
    if script_similarity < 0.75:
        warnings.append("Recognized Hindi/Hinglish speech differs from the intended dialogue; proofread transcript and pronunciation.")
    if silence_control < 0.90:
        warnings.append("Open-mouth cues occur during long inter-word pauses.")
    if cue_overlaps:
        warnings.append("Overlapping viseme cue intervals were detected.")
    if speaker_coverage is not None and speaker_coverage < 0.95:
        warnings.append("Some recognized words fall outside recorded speaker-turn timings.")

    return {
        "status": "HEURISTIC_REVIEW",
        "alignment_health_score": round(score, 1),
        "metrics": {
            "speech_timeline_coverage": round(speech_coverage, 4),
            "script_transcript_similarity": round(script_similarity, 4),
            "viseme_timeline_integrity": round(timeline_integrity, 4),
            "silence_mouth_control": round(silence_control, 4),
            "speaker_turn_coverage": round(speaker_coverage, 4) if speaker_coverage is not None else None,
            "word_count": len(valid_words),
            "viseme_cue_count": len(ordered_cues),
            "long_speech_gaps_checked": len(gaps),
            "overlapping_viseme_cues": cue_overlaps,
        },
        "recognized_transcript": transcript,
        "expected_dialogue": expected_dialogue,
        "warnings": warnings,
        "human_review_required": True,
        "limitations": [
            "Whisper word boundaries are decoder estimates, not forced alignment.",
            "Rhubarb phonetic recognition is not a Hindi-specific ground-truth phoneme recognizer.",
            "This report does not inspect rendered mouth pixels; watch the final video with audio.",
        ],
    }


def write_lipsync_report(report: dict[str, Any], output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output
