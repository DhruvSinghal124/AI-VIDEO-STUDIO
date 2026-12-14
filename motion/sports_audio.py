"""Original synthesized sports-story bed: driving pulse, crowd noise and timed hits."""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np
from horror_audio import RATE, _env, _noise, _thump, heart, riser


def write_bed(path: str | Path, lines: list[dict], duration: float) -> None:
    n = int(duration * RATE)
    t = np.arange(n) / RATE
    mix = np.zeros(n)

    def add(start: float, sound: np.ndarray, level: float) -> None:
        i = max(int(start * RATE), 0)
        if i < n:
            mix[i : i + len(sound)] += sound[: n - i] * level

    beat = 60 / 108
    hat = _noise(0.05, 6000, 12000, 2) * np.exp(-np.arange(int(0.05 * RATE)) / RATE * 90)
    for k, start in enumerate(np.arange(0, duration, beat / 2)):
        rise = 0.6 + 0.4 * start / duration  # the pulse builds towards the end
        add(float(start), hat, 0.05 * rise)
        if k % 2 == 0:
            add(float(start), _thump(55, 12, 0.3), 0.22 * rise)
    for k, start in enumerate(np.arange(0, duration, beat * 8)):
        root = (73.42, 58.27, 87.31, 65.41)[k % 4]
        x = np.arange(int(beat * 8 * RATE)) / RATE
        chord = sum(np.sin(2 * np.pi * root * m * x) / m for m in (1, 2, 3, 4.0))
        add(float(start), _env(chord, 0.6, 0.6), 0.05)
    mix += _noise(duration, 250, 2200, 5) * (0.025 + 0.01 * np.sin(2 * np.pi * 0.2 * t))

    for line in lines:
        start, span = line["start"], line["end"] - line["start"]
        for cue in line.get("sfx", []):
            if cue == "boom":
                add(start, _thump(48, 5, 0.9), 0.55)
                add(start, _noise(0.5, 800, 7000, 8) * np.exp(-np.arange(RATE // 2) / RATE * 9), 0.12)
            elif cue == "riser":
                add(start, riser(span), 0.16)
            elif cue == "crowd":
                add(start, _env(_noise(span, 300, 3200, 6), min(0.7, span / 2), 0.5), 0.20)
            elif cue == "heart":
                add(start, heart(span), 0.45)

    mix *= np.minimum(1.0, np.minimum(t / 0.05, (duration - t) / 0.6))
    pcm = (np.tanh(mix) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(pcm.tobytes())
