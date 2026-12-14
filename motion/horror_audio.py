"""Original synthesized horror bed: drone, wind, night insects and timed effects."""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

RATE = 48_000


def _t(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * RATE)) / RATE


def _noise(seconds: float, low: float, high: float, seed: int) -> np.ndarray:
    """Band-limited noise, peak-normalised."""
    n = int(seconds * RATE)
    spectrum = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
    freqs = np.fft.rfftfreq(n, 1 / RATE)
    spectrum[(freqs < low) | (freqs > high)] = 0
    out = np.fft.irfft(spectrum, n)
    return out / (np.abs(out).max() or 1)


def _env(x: np.ndarray, attack: float, release: float) -> np.ndarray:
    n = len(x)
    i = np.arange(n) / RATE
    return x * np.clip(i / attack, 0, 1) * np.clip((n / RATE - i) / release, 0, 1)


def _thump(freq: float, decay: float, seconds: float = 0.6) -> np.ndarray:
    t = _t(seconds)
    return np.sin(2 * np.pi * freq * t * np.exp(-t * 1.5)) * np.exp(-t * decay)


def cry(span: float) -> np.ndarray:
    """A far, wavering wail."""
    t = _t(span)
    pitch = 520 + 90 * np.sin(2 * np.pi * 0.45 * t) + 18 * np.sin(2 * np.pi * 5.5 * t)
    phase = 2 * np.pi * np.cumsum(pitch) / RATE
    voice = np.sin(phase) + 0.4 * np.sin(2 * phase) + 0.15 * np.sin(3 * phase)
    sobs = np.clip(np.sin(2 * np.pi * 0.9 * t), 0, 1) ** 0.6
    out = voice * sobs / 1.6
    delay = int(0.23 * RATE)
    out[delay:] += 0.45 * out[:-delay]
    return _env(out, 0.3, 0.4)


def fire(span: float) -> np.ndarray:
    out = _noise(span, 200, 1800, 3) * 0.25
    rng = np.random.default_rng(4)
    for start in rng.uniform(0, max(span - 0.05, 0.01), int(span * 16)):
        pop = _noise(0.02, 1500, 9000, int(start * 1000)) * np.exp(-_t(0.02) * 260)
        i = int(start * RATE)
        out[i : i + len(pop)] += pop[: len(out) - i] * rng.uniform(0.3, 1.0)
    return _env(out, 0.2, 0.3)


def steps(span: float, gap: float) -> np.ndarray:
    out = np.zeros(int(span * RATE))
    for k, start in enumerate(np.arange(0.05, span - 0.15, gap)):
        step = (_noise(0.12, 80, 1400, k + 20) * np.exp(-_t(0.12) * 38)
                + 0.5 * _thump(90, 30, 0.12))
        i = int(start * RATE)
        out[i : i + len(step)] += step[: len(out) - i]
    return out


def heart(span: float) -> np.ndarray:
    out = np.zeros(int(span * RATE))
    for start in np.arange(0.05, span, 0.72):
        for offset, level in ((0.0, 1.0), (0.2, 0.7)):
            beat = _thump(62, 16, 0.3) * level
            i = int((start + offset) * RATE)
            if i < len(out):
                out[i : i + len(beat)] += beat[: len(out) - i]
    return out


def ring(span: float) -> np.ndarray:
    t = _t(span)
    tone = np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 1108 * t)
    gate = ((t % 1.1) < 0.7) * (np.sin(2 * np.pi * 14 * t) > 0)
    buzz = np.sin(2 * np.pi * 155 * t) * ((t % 1.1) < 0.7)
    return _env(tone * gate * 0.4 + buzz * 0.35, 0.01, 0.1)


def stinger() -> np.ndarray:
    t = _t(1.6)
    cluster = sum(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 7 * t))
                  for f in (311, 466, 493, 698))
    out = (cluster / 4 + 0.5 * _noise(1.6, 900, 7000, 9)) * np.exp(-t * 2.6)
    out[: int(0.6 * RATE)] += _thump(58, 7, 0.6) * 1.2
    return out


def riser(span: float) -> np.ndarray:
    t = _t(span)
    phase = 2 * np.pi * np.cumsum(120 + 500 * (t / span) ** 2) / RATE
    return (np.sin(phase) * 0.6 + 0.4 * _noise(span, 300, 3000, 11)) * (t / span) ** 2


def write_bed(path: str | Path, lines: list[dict], duration: float) -> None:
    """Mix the ambience and each line's `sfx` cues into a mono WAV."""
    n = int(duration * RATE)
    t = np.arange(n) / RATE
    mix = 0.11 * np.sin(2 * np.pi * 46 * t) + 0.07 * np.sin(2 * np.pi * 46.7 * t)
    mix += 0.035 * np.sin(2 * np.pi * 98 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t))
    mix += _noise(duration, 120, 700, 1) * (0.10 + 0.07 * np.sin(2 * np.pi * 0.13 * t))
    chirp = (np.sin(2 * np.pi * 27 * t) > 0.55) & (np.sin(2 * np.pi * 1.7 * t) > 0)
    mix += 0.018 * np.sin(2 * np.pi * 4300 * t) * chirp

    def add(start: float, sound: np.ndarray, level: float) -> None:
        i = max(int(start * RATE), 0)
        if i < n:
            mix[i : i + len(sound)] += sound[: n - i] * level

    for line in lines:
        start, end = line["start"], line["end"]
        span = end - start
        add(start, _thump(70, 14, 0.35), 0.16)  # soft hit on every cut
        for cue in line.get("sfx", []):
            if cue == "cry":
                add(start, cry(span + 0.6), 0.22)
            elif cue == "fire":
                add(start, fire(span), 0.30)
            elif cue == "walk":
                add(start, steps(span, 0.55), 0.30)
            elif cue == "run":
                add(start, steps(span, 0.24), 0.55)
            elif cue == "heart":
                add(start, heart(span), 0.55)
            elif cue == "ring":
                add(start, ring(span), 0.22)
            elif cue == "stinger":
                add(start, stinger(), 0.55)
            elif cue == "riser":
                add(start, riser(span), 0.30)
            elif cue == "silence":
                i, j = int(start * RATE), min(int(end * RATE), n)
                mix[i:j] *= np.linspace(1.0, 0.0, j - i) ** 3

    mix *= np.minimum(1.0, np.minimum(t / 0.2, (duration - t) / 0.8))
    pcm = (np.tanh(mix) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(pcm.tobytes())
