"""Original synthesized background bed: soft drone, plucked pentatonic notes, chimes."""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

RATE = 48_000
SCALE = [293.66, 329.63, 369.99, 440.00, 493.88, 587.33]  # D major pentatonic


def _pluck(freq: float, seconds: float, decay: float) -> np.ndarray:
    t = np.arange(int(seconds * RATE)) / RATE
    tone = sum(np.sin(2 * np.pi * freq * n * t) / n**2 for n in (1, 2, 3, 4))
    return tone * np.exp(-t * decay) * np.minimum(1.0, t / 0.008)


def write_music(path: str | Path, duration: float, cues: list[float]) -> None:
    n = int(duration * RATE)
    t = np.arange(n) / RATE
    mix = sum(
        level * np.sin(2 * np.pi * f * t) * (0.75 + 0.25 * np.sin(2 * np.pi * rate * t))
        for f, level, rate in ((73.42, 0.10, 0.11), (146.83, 0.07, 0.07), (220.0, 0.035, 0.09))
    )

    def add(start: float, sound: np.ndarray, level: float) -> None:
        i = int(start * RATE)
        if i < n:
            mix[i : i + len(sound)] += sound[: n - i] * level

    melody = [0, 2, 3, 1, 4, 3, 2, 0, 3, 5, 4, 2]
    for k, start in enumerate(np.arange(0.4, duration - 1.5, 0.85)):
        if k % 8 != 7:
            add(float(start), _pluck(SCALE[melody[k % len(melody)]], 2.2, 2.4), 0.11)
    for cue in cues[1:]:
        add(cue, _pluck(1174.66, 1.6, 3.2), 0.05)

    fade = np.minimum(1.0, np.minimum(t / 1.0, (duration - t) / 1.8))
    pcm = (np.clip(mix * fade, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(pcm.tobytes())
