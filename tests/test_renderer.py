from pathlib import Path

import pytest
from PIL import Image

from studio.renderer import _audio_filter_complex, _draw_image_layer, _state


def test_keyframe_interpolation():
    obj = {
        "type": "rect",
        "x": 0,
        "y": 10,
        "keyframes": [
            {"t": 0, "x": 0},
            {"t": 1, "x": 100, "ease": "linear"},
        ],
    }
    state = _state(obj, local_time=5, scene_duration=10)
    assert state["x"] == 50


def test_image_layer_draws_local_asset(tmp_path: Path):
    asset = tmp_path / "square.png"
    Image.new("RGBA", (20, 20), (255, 0, 0, 255)).save(asset)
    canvas = Image.new("RGBA", (100, 100), (0, 0, 0, 255))
    state = {"path": str(asset), "x": 10, "y": 10, "w": 40, "h": 40, "fit": "cover"}
    _draw_image_layer(canvas, {"type": "image"}, state, {})
    assert canvas.getpixel((20, 20)) == (255, 0, 0, 255)
    assert canvas.getpixel((80, 80)) == (0, 0, 0, 255)


def test_image_layer_rotates_cutout_around_local_pivot(tmp_path: Path):
    asset = tmp_path / "limb.png"
    Image.new("RGBA", (10, 30), (255, 255, 255, 255)).save(asset)
    canvas = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    state = {
        "path": str(asset), "x": 30, "y": 25, "w": 10, "h": 30,
        "fit": "stretch", "rotation": 90, "pivot": [5, 5],
    }
    _draw_image_layer(canvas, {"type": "image"}, state, {})
    assert canvas.getpixel((50, 30))[3] > 0
    assert canvas.getpixel((35, 55))[3] == 0
    assert sum(1 for pixel in canvas.getdata() if pixel[3] > 0) > 200


def test_audio_mix_ducks_music_under_normalized_voice():
    graph = _audio_filter_complex(True, True, {"music_volume": 0.2})
    assert "loudnorm=I=-16" in graph
    assert "sidechaincompress" in graph
    assert "alimiter=limit=0.95" in graph


def test_audio_filter_handles_voice_only_and_music_only():
    voice_graph = _audio_filter_complex(True, False, {})
    music_graph = _audio_filter_complex(False, True, {})
    assert "loudnorm=I=-16" in voice_graph
    assert "sidechaincompress" not in voice_graph
    assert "loudnorm=I=-20" in music_graph


def test_audio_filter_rejects_invalid_mix_settings():
    with pytest.raises(ValueError, match="music_volume"):
        _audio_filter_complex(True, True, {"music_volume": 1.5})


@pytest.mark.parametrize(
    "style",
    ["classic_box", "clean", "punch", "word_pop", "neon", "comic", "minimal", "terminal"],
)
def test_caption_styles_draw_visible_text(style):
    from studio.caption_styles import draw_caption

    canvas = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
    draw_caption(canvas, "नमस्ते दोस्तों, कैसे हो?", {"caption_style": style})
    assert canvas.getbbox() is not None


def test_caption_style_wraps_long_cue_and_supports_safe_position():
    from studio.caption_styles import draw_caption

    canvas = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
    draw_caption(
        canvas,
        "यह एक लंबा हिंदी वाक्य है जिसे स्क्रीन की सुरक्षित चौड़ाई के अंदर कई पंक्तियों में आना चाहिए",
        {"caption_style": "clean", "caption_position": "top", "caption_safe_margin": 48},
    )
    assert canvas.getbbox() is not None


def test_hierarchical_rig_child_follows_parent_rotation():
    from studio.rig import resolve_rig_states

    objects = [
        {"type": "image", "id": "torso", "x": 100, "y": 100,
         "pivot": [20, 20], "rotation": 90},
        {"type": "image", "id": "arm", "parent": "torso",
         "x": 60, "y": 20, "pivot": [5, 5], "rotation": 0},
    ]
    resolved = resolve_rig_states(objects, 0, 1, lambda obj, _t, _d: dict(obj))
    child = resolved[1][1]
    assert child["x"] == pytest.approx(120)
    assert child["y"] == pytest.approx(140)
    assert child["rotation"] == 90


def test_hierarchical_rig_resolves_nested_transforms():
    from studio.rig import resolve_rig_states

    objects = [
        {"type": "image", "id": "body", "x": 10, "y": 10, "pivot": [0, 0]},
        {"type": "image", "id": "arm", "parent": "body", "x": 20, "y": 0, "pivot": [0, 0]},
        {"type": "image", "id": "hand", "parent": "arm", "x": 5, "y": 0},
    ]
    resolved = resolve_rig_states(objects, 0, 1, lambda obj, _t, _d: dict(obj))
    assert resolved[2][1]["x"] == 35
    assert resolved[2][1]["y"] == 10
