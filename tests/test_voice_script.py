import json
from pathlib import Path

import pytest

from studio.voice_script import (
    create_audition_scripts,
    load_voice_config,
    validate_dialogue,
)


def test_dialogue_example_validates():
    config = load_voice_config("config/voice_profiles.json")
    script = json.loads(Path("examples/dialogue_script.json").read_text(encoding="utf-8"))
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
            {"segments": [{"speaker": "narrator", "emotion": "neutral",
                           "text": "नमस्ते", "pause_after_ms": 6000}]},
            config,
        )


def test_boolean_pause_is_rejected():
    config = load_voice_config("config/voice_profiles.json")
    with pytest.raises(ValueError, match="pause_after_ms"):
        validate_dialogue(
            {"segments": [{"speaker": "narrator", "text": "नमस्ते",
                           "pause_after_ms": True}]},
            config,
        )


def test_audition_scripts_cover_speakers_and_emotions(tmp_path):
    paths = create_audition_scripts(
        "examples/dialogue_script.json", tmp_path, "config/voice_profiles.json"
    )
    config = load_voice_config("config/voice_profiles.json")
    assert len(paths) == len(config["speakers"]) * len(config["emotions"])
    payloads = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    assert {item["segments"][0]["speaker"] for item in payloads} == set(config["speakers"])
    assert {item["segments"][0]["emotion"] for item in payloads} == set(config["emotions"])
