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


def narrate(texts: list[str], model_dir: str, voice: str, out: str | Path, speed: float = 0.92,
            pause: float = 0.55, tail: float = 2.0) -> list[list[float]]:
    """Speak each line separately and return exact [start, end] seconds for every line."""
    root = Path(model_dir)
    engine = Kokoro(str(root / "kokoro-v1.0.onnx"), str(root / "voices-v1.0.bin"))
    chunks, timings, clock = [], [], 0.0
    for i, text in enumerate(texts):
        speech, rate = engine.create(text, voice=voice, speed=speed, lang="hi")
        if not len(speech):
            raise RuntimeError(f"No speech generated for: {text}")
        gap = tail if i == len(texts) - 1 else pause
        chunks += [speech, np.zeros(int(gap * rate), dtype=np.float32)]
        length = (len(speech) + len(chunks[-1])) / rate
        timings.append([round(clock, 3), round(clock + length, 3)])
        clock += length
    soundfile.write(out, np.concatenate(chunks), rate)
    return timings
