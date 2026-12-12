import pytest

from studio.webui import _validate_dialogue, apply_editor_overrides, render_approved_short


def test_dialogue_editor_accepts_valid_hindi_dialogue():
    _validate_dialogue({
        "segments": [{
            "speaker": "narrator", "emotion": "suspense",
            "text": "दरवाज़े के पीछे कौन था?", "pause_after_ms": 250,
        }]
    })


@pytest.mark.parametrize("segment", [
    {"speaker": "alien", "emotion": "neutral", "text": "hello"},
    {"speaker": "narrator", "emotion": "magical", "text": "hello"},
    {"speaker": "narrator", "emotion": "neutral", "text": ""},
    {"speaker": "narrator", "emotion": "neutral", "text": "hello", "pause_after_ms": 9000},
])
def test_dialogue_editor_rejects_invalid_segments(segment):
    with pytest.raises(ValueError):
        _validate_dialogue({"segments": [segment]})


def test_editor_overrides_reject_invalid_json_before_render(tmp_path):
    state = {"storyboard": str(tmp_path / "storyboard.json"), "dialogue": str(tmp_path / "dialogue.json")}
    with pytest.raises(ValueError):
        apply_editor_overrides(state, "{not-json", None)


def test_render_requires_explicit_voice_approval():
    with pytest.raises(ValueError, match="approval"):
        render_approved_short({"output": "unused.mp4"}, False)
