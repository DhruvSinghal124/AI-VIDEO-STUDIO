import json

import pytest

from studio.voice_script import load_voice_config, validate_dialogue


def test_dialogue_example_validates():
    config = load_voice_config("config/voice_profiles.json")
    from pathlib import Path\n    script = json.loads(Path("examples/dialogue_script.json").read_text(encoding="utf-8"))
    validate_dialogue(script, config)


def test_unknown_speaker_is_rejected():
    config = load_voice_config("config/voice_profiles.json")
    with pytest.raises(ValueError, match="unknown speaker"):
        validate_dialogue({"segments": [{"speaker": "ghost", "text": "नमस्ते"}]}, config)


def test_empty_script_is_rejected():
    config = load_voice_config("config/voice_profiles.json")
    with pytest.raises(ValueError, match="non-empty"):
        validate_dialogue({"segments": []}, config)


def test_invalid_pause_is_rejected():
    config = load_voice_config("config/voice_profiles.json")
    with pytest.raises(ValueError, match="pause_after_ms"):
        validate_dialogue(
            {"segments": [{"speaker": "narrator", "emotion": "neutral", "text": "नमस्ते", "pause_after_ms": 6000}]},
            config,
        )
