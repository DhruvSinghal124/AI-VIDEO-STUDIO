import json
from pathlib import Path

from studio.lipsync import apply_viseme_cues, generate_viseme_cues


def test_apply_viseme_cues_maps_absolute_timing_to_scene_local_keyframes():
    storyboard = {"scenes": [{
        "start": 1.0, "end": 3.0,
        "objects": [{
            "type": "image", "viseme_paths": {shape: f"{shape}.png" for shape in "ABCDEFGHX"},
            "keyframes": [],
        }],
    }]}
    payload = {"mouthCues": [
        {"start": 0.0, "end": 1.5, "value": "X"},
        {"start": 1.5, "end": 2.0, "value": "D"},
        {"start": 2.0, "end": 2.5, "value": "F"},
    ]}
    count = apply_viseme_cues(storyboard, payload)
    frames = storyboard["scenes"][0]["objects"][0]["keyframes"]
    assert count == 2
    assert frames[0] == {"t": 0.0, "path": "X.png"}
    assert frames[1] == {"t": 0.25, "path": "D.png"}
    assert frames[2] == {"t": 0.5, "path": "F.png"}
    assert frames[-1] == {"t": 1.0, "path": "X.png"}


def test_rhubarb_output_is_normalized(monkeypatch, tmp_path):
    import studio.lipsync as lipsync

    audio = tmp_path / "voice.wav"
    audio.write_bytes(b"wav")
    output = tmp_path / "voice.lipsync.json"

    def fake_run(command, **kwargs):
        class Result:
            returncode = 0
            stderr = ""
        if command[0] == "ffmpeg":
            Path(command[-1]).write_bytes(b"wav")
            return Result()
        output.write_text(json.dumps({"mouthCues": [
            {"start": 0, "end": 0.1, "value": "a"},
            {"start": 0.1, "end": 0.2, "value": "D"},
        ]}), encoding="utf-8")
        assert "-r" in command and "phonetic" in command
        assert "-f" in command and "json" in command
        assert str(command[-1]).endswith("dialogue.wav")
        return Result()

    monkeypatch.setattr(lipsync.shutil, "which", lambda name: "ffmpeg" if name == "ffmpeg" else "rhubarb")
    monkeypatch.setattr(lipsync.subprocess, "run", fake_run)
    result = generate_viseme_cues(audio, "नमस्ते", output)
    assert [cue["value"] for cue in result["mouthCues"]] == ["A", "D"]



def test_visemes_are_limited_to_the_character_speaking_turn():
    storyboard = {"scenes": [
        {"start": 0.0, "end": 2.0, "objects": [{
            "type": "image", "speaker": "narrator",
            "viseme_paths": {shape: f"{shape}.png" for shape in "ABCDEFGHX"},
        }]},
        {"start": 2.0, "end": 4.0, "objects": [{
            "type": "image", "speaker": "character_male",
            "viseme_paths": {shape: f"{shape}.png" for shape in "ABCDEFGHX"},
        }]},
    ]}
    payload = {"mouthCues": [
        {"start": 0.0, "end": 0.5, "value": "X"},
        {"start": 0.5, "end": 1.5, "value": "D"},
        {"start": 2.0, "end": 3.5, "value": "F"},
    ]}
    timings = [
        {"speaker": "narrator", "start": 0.0, "end": 1.5},
        {"speaker": "character_male", "start": 2.0, "end": 3.5},
    ]
    apply_viseme_cues(storyboard, payload, timings)
    narrator = storyboard["scenes"][0]["objects"][0]["keyframes"]
    male = storyboard["scenes"][1]["objects"][0]["keyframes"]
    assert any(frame["path"] == "D.png" for frame in narrator)
    assert all(frame["path"] != "F.png" for frame in narrator)
    assert male[0]["path"] == "F.png"
    assert all(frame["path"] != "D.png" for frame in male)
