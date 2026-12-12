"""Optional free-tier Microsoft Edge TTS adapter (requires network and edge-tts)."""

from __future__ import annotations

import asyncio
from pathlib import Path


def generate_voice(text: str, output: str | Path, voice: str = "hi-IN-SwaraNeural", rate: str = "+0%", pitch: str = "+0Hz") -> Path:
    if not text.strip():
        raise ValueError("Narration text cannot be empty.")
    try:
        import edge_tts
    except ImportError as exc:
        raise RuntimeError("Install the optional voice dependency with: pip install -e '.[voice]'") from exc

    async def _run() -> None:
        communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await communicate.save(str(output))

    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(_run())
    return path
