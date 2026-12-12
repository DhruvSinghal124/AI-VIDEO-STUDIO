"""Procedural, royalty-free sound-effect beds for generated short videos.

No downloaded samples or paid services are used. Events are synthesized as short
waveforms and mixed into a stereo WAV that FFmpeg can use as a third audio layer.
"""
from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path
from typing import Any

SFX_TYPES = {"whoosh", "impact", "riser", "chime", "heartbeat", "click"}


def _event_sample(kind: str, t: float, duration: float, rng: random.Random) -> float:
    progress = max(0.0, min(1.0, t / duration))
    fade = min(1.0, t / 0.025, (duration - t) / 0.06)
    if kind == "whoosh":
        noise = rng.uniform(-1.0, 1.0)
        envelope = math.sin(math.pi * progress) ** 1.5
        return noise * envelope * 0.32
    if kind == "impact":
        return math.sin(2 * math.pi * (72 - 35 * progress) * t) * math.exp(-8 * t) * 0.75
    if kind == "riser":
        frequency = 180 + 900 * progress * progress
        return math.sin(2 * math.pi * frequency * t) * progress * 0.22
    if kind == "chime":
        return (math.sin(2 * math.pi * 880 * t) * 0.35
                + math.sin(2 * math.pi * 1320 * t) * 0.18) * math.exp(-5 * t)
    if kind == "heartbeat":
        pulse = math.exp(-((progress - 0.22) / 0.08) ** 2) + 0.7 * math.exp(-((progress - 0.62) / 0.09) ** 2)
        return math.sin(2 * math.pi * 58 * t) * pulse * 0.55
    if kind == "click":
        return rng.uniform(-1.0, 1.0) * math.exp(-90 * t) * 0.25
    raise ValueError(f"Unsupported SFX type: {kind}")


def render_sfx_bed(
    events: list[dict[str, Any]], output_path: str | Path, duration: float,
    *, sample_rate: int = 22050, seed: int = 17, volume: float = 0.22,
) -> Path:
    """Render timestamped procedural SFX events to a stereo PCM WAV file."""
    if duration <= 0 or sample_rate < 8000 or not 0 <= volume <= 1:
        raise ValueError("Invalid duration, sample rate or volume.")
    total = round(duration * sample_rate)
    samples = [0.0] * total
    rng = random.Random(seed)
    for event in events:
        kind = str(event.get("type", ""))
        if kind not in SFX_TYPES:
            raise ValueError(f"Unknown SFX type {kind!r}; choose from {sorted(SFX_TYPES)}.")
        start = float(event.get("start", 0))
        length = float(event.get("duration", 0.7))
        if not math.isfinite(start) or not math.isfinite(length) or start < 0 or length <= 0:
            raise ValueError("SFX start must be non-negative and duration must be positive.")
        offset = round(start * sample_rate)
        count = min(round(length * sample_rate), total - offset)
        if count <= 0:
            continue
        for index in range(count):
            t = index / sample_rate
            value = _event_sample(kind, t, length, rng) * volume
            samples[offset + index] += value
    peak = max((abs(value) for value in samples), default=0.0)
    scale = min(1.0, 0.92 / peak) if peak else 1.0
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        frames = bytearray()
        for value in samples:
            pcm = max(-32767, min(32767, round(value * scale * 32767)))
            frames.extend(struct.pack("<hh", pcm, pcm))
        wav.writeframes(frames)
    return output
