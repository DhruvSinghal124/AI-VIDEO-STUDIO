from studio.lipsync import apply_viseme_cues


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
