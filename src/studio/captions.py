"""SRT caption parsing and time-aware caption selection."""

from __future__ import annotations

import itertools
import re
from pathlib import Path
from typing import TypedDict


class Caption(TypedDict):
    start: float
    end: float
    text: str


_TIME = re.compile(r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})")


def _seconds(value: str) -> float:
    match = _TIME.fullmatch(value.strip())
    if not match:
        raise ValueError(f"Invalid SRT timestamp: {value!r}")
    hours, minutes, seconds, millis = map(int, match.groups())
    return hours * 3600 + minutes * 60 + seconds + millis / 1000


def load_srt(path: str | Path) -> list[Caption]:
    content = Path(path).read_text(encoding="utf-8-sig")
    blocks = re.split(r"\n\s*\n", content.strip())
    captions: list[Caption] = []
    for block in blocks:
        lines = [line.strip("\ufeff\r") for line in block.splitlines() if line.strip()]
        timing_index = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing_index is None:
            continue
        left, right = [part.strip().split()[0] for part in lines[timing_index].split("-->")]
        start, end = _seconds(left), _seconds(right)
        text = "\n".join(lines[timing_index + 1:])
        if end <= start or not text:
            raise ValueError(f"Invalid caption block: {block[:100]}")
        captions.append({"start": start, "end": end, "text": text})
    captions.sort(key=lambda item: item["start"])
    for previous, current in itertools.pairwise(captions):
        if current["start"] < previous["end"]:
            raise ValueError("SRT captions overlap; correct timings before rendering.")
    return captions


def caption_at(captions: list[Caption], timestamp: float) -> str | None:
    for caption in captions:
        if caption["start"] <= timestamp < caption["end"]:
            return caption["text"]
    return None


def _vtt_timestamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}.{millis:03d}"


def convert_srt_to_vtt(source: str | Path, output: str | Path) -> Path:
    """Convert validated SRT cues to WebVTT without changing their timing or text."""
    cues = load_srt(source)
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    blocks = ["WEBVTT", ""]
    for cue in cues:
        blocks.extend([
            f"{_vtt_timestamp(cue['start'])} --> {_vtt_timestamp(cue['end'])}",
            cue["text"],
            "",
        ])
    target.write_text("\n".join(blocks), encoding="utf-8")
    return target
