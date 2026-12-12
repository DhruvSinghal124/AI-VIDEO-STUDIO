"""Optional CPU-first Hindi Pocket TTS backend using the community Hindi checkpoint.

The checkpoint is CC-BY-4.0 and is an early community model. A user-supplied voice
prompt must be theirs or used with explicit permission; the default is the model's
published Hindi reference voice.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

HINDI_CONFIG = (
    "hf://Thanushttk/pocket-tts-hindi/hindi.yaml@"
    "face3740c5a75b799ad91700b6a7202142c080f1"
)
DEFAULT_HINDI_VOICE = "hf://Thanushttk/pocket-tts-hindi/voices/hindi.wav"


def render_pocket_dialogue(
    script_path: str | Path,
    output_path: str | Path,
    profiles_path: str | Path = "config/voice_profiles.json",
    *,
    config_uri: str = HINDI_CONFIG,
    default_voice: str = DEFAULT_HINDI_VOICE,
    temperature: float = 0.7,
) -> Path:
    """Synthesize Hindi dialogue locally, reusing one loaded model and per-role voice states."""
    try:
        import numpy as np
        import scipy.io.wavfile
        from pocket_tts import TTSModel
    except ImportError as exc:
        raise RuntimeError(
            'Pocket Hindi TTS needs the optional extra: pip install -e ".[pocket]"'
        ) from exc

    from .pronunciation import apply_pronunciation_lexicon
    from .voice_script import load_voice_config, validate_dialogue

    script = json.loads(Path(script_path).read_text(encoding="utf-8"))
    config = load_voice_config(profiles_path)
    validate_dialogue(script, config)
    model = TTSModel.load_model(config=config_uri, temp=temperature)
    voices: dict[str, dict[str, Any]] = {}
    audio_parts = []
    timings = []
    cursor = 0.0
    for segment in script["segments"]:
        role = segment.get("speaker", "narrator")
        speaker = config["speakers"][role]
        voice_uri = speaker.get("pocket_voice", default_voice)
        if voice_uri not in voices:
            voices[voice_uri] = model.get_state_for_audio_prompt(voice_uri, truncate=True)
        spoken_text, _ = apply_pronunciation_lexicon(
            segment["text"], config.get("pronunciation", {})
        )
        audio = model.generate_audio(voices[voice_uri], spoken_text)
        samples = audio.detach().cpu().numpy().astype(np.float32)
        speech_duration = len(samples) / model.sample_rate
        timings.append({
            "speaker": role, "start": round(cursor, 4),\n            "end": round(cursor + speech_duration, 4), "text": segment["text"],
        })
        audio_parts.append(samples)
        cursor += speech_duration
        pause_ms = int(segment.get("pause_after_ms", 0))
        if pause_ms:
            audio_parts.append(np.zeros(round(model.sample_rate * pause_ms / 1000), dtype=np.float32))
            cursor += pause_ms / 1000
    if not audio_parts:
        raise ValueError("Dialogue script contains no speech segments.")
    joined = np.concatenate(audio_parts)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="aivs-pocket-") as temp:
        wav_path = Path(temp) / "dialogue.wav"
        samples = np.clip(joined, -1.0, 1.0)
        scipy.io.wavfile.write(wav_path, model.sample_rate, (samples * 32767).astype(np.int16))
        result = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav_path),
             "-codec:a", "libmp3lame", "-q:a", "2", str(output)],
            capture_output=True, text=True, check=False,
        )
        if result.returncode:
            raise RuntimeError(result.stderr.strip() or "Pocket TTS audio conversion failed.")
    output.with_suffix(".timings.json").write_text(
        json.dumps({"segments": timings}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return output



def render_pocket_audition_set(
    source_script: str | Path,
    output_dir: str | Path,
    profiles_path: str | Path = "config/voice_profiles.json",
    *,
    config_uri: str = HINDI_CONFIG,
    default_voice: str = DEFAULT_HINDI_VOICE,
) -> list[Path]:
    """Render one short sample per speaker while loading the Hindi model only once."""
    try:
        import numpy as np
        import scipy.io.wavfile
        from pocket_tts import TTSModel
    except ImportError as exc:
        raise RuntimeError('Install the optional extra: pip install -e ".[pocket]"') from exc
    from .voice_script import load_voice_config

    script = json.loads(Path(source_script).read_text(encoding="utf-8"))
    config = load_voice_config(profiles_path)
    first_text = next((item["text"] for item in script.get("segments", []) if item.get("text")), "")
    if not first_text:
        raise ValueError("Dialogue script contains no text for voice auditions.")
    model = TTSModel.load_model(config=config_uri, temp=0.7)
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    outputs = []
    for role, speaker in config["speakers"].items():
        voice_uri = speaker.get("pocket_voice", default_voice)
        voice_state = model.get_state_for_audio_prompt(voice_uri, truncate=True)
        audio = model.generate_audio(voice_state, first_text)
        samples = np.clip(audio.detach().cpu().numpy(), -1.0, 1.0)
        wav_path = root / f"pocket_audition_{role}.wav"
        scipy.io.wavfile.write(wav_path, model.sample_rate, (samples * 32767).astype(np.int16))
        mp3_path = root / f"pocket_audition_{role}.mp3"
        result = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav_path),
             "-codec:a", "libmp3lame", "-q:a", "3", str(mp3_path)],
            capture_output=True, text=True, check=False,
        )
        if result.returncode:
            raise RuntimeError(result.stderr.strip() or "Pocket voice audition conversion failed.")
        outputs.append(mp3_path)
    return outputs
