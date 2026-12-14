"""Offline Hindi narration with Kokoro (Apache-2.0 weights) through kokoro-onnx.

Download once, into one folder:
https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile
from kokoro_onnx import Kokoro


def _phone(speech: np.ndarray, rate: int) -> np.ndarray:
    """Make a line sound like it comes from a phone speaker."""
    spectrum = np.fft.rfft(speech)
    freqs = np.fft.rfftfreq(len(speech), 1 / rate)
    spectrum[(freqs < 350) | (freqs > 3000)] = 0
    out = np.tanh(np.fft.irfft(spectrum, len(speech)) * 3) * 0.55
    return out.astype(np.float32)


def narrate(texts: list[str], model_dir: str, voice: str, out: str | Path, speed: float = 0.92,
            pause: float = 0.55, tail: float = 2.0,
            options: list[dict] | None = None) -> list[list[float]]:
    """Speak each line separately and return exact [start, end] seconds for every line."""
    root = Path(model_dir)
    engine = Kokoro(str(root / "kokoro-v1.0.onnx"), str(root / "voices-v1.0.bin"))
    chunks, timings, clock = [], [], 0.0
    for i, text in enumerate(texts):
        extra = options[i] if options else {}
        if text:
            speech, rate = engine.create(extra.get("say", text), voice=extra.get("voice", voice), speed=speed,
                                         lang="hi")
            if not len(speech):
                raise RuntimeError(f"No speech generated for: {text}")
            loud = np.flatnonzero(np.abs(speech) > 0.012)
            if len(loud):  # the model pads each clip with silence; trim it
                speech = speech[max(loud[0] - rate // 25, 0) : loud[-1] + rate // 10]
            if extra.get("fx") == "phone":
                speech = _phone(speech, rate)
            gap = tail if i == len(texts) - 1 else extra.get("pause", pause)
        else:  # a silent beat, e.g. an end card
            rate = 24_000
            speech, gap = np.zeros(0, dtype=np.float32), extra.get("dur", tail)
        chunks += [speech, np.zeros(int(gap * rate), dtype=np.float32)]
        length = (len(speech) + len(chunks[-1])) / rate
        timings.append([round(clock, 3), round(clock + length, 3)])
        clock += length
    soundfile.write(out, np.concatenate(chunks), rate)
    return timings
