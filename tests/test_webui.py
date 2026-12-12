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


def test_editor_overrides_validate_both_files_before_writing(tmp_path):
    from pathlib import Path

    storyboard_path = tmp_path / "storyboard.json"
    dialogue_path = tmp_path / "dialogue.json"
    storyboard_path.write_text('{"original":true}', encoding="utf-8")
    dialogue_path.write_text('{"original":true}', encoding="utf-8")
    example_storyboard = Path("examples/storyboard_demo.json").read_text(encoding="utf-8")
    invalid_dialogue = '{"segments":[{"speaker":"alien","emotion":"neutral","text":"hi"}]}'
    state = {"storyboard": str(storyboard_path), "dialogue": str(dialogue_path)}
    with pytest.raises(ValueError, match="speaker"):
        apply_editor_overrides(state, example_storyboard, invalid_dialogue)
    assert storyboard_path.read_text(encoding="utf-8") == '{"original":true}'
    assert dialogue_path.read_text(encoding="utf-8") == '{"original":true}'
