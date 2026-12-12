from pathlib import Path

from PIL import Image

from studio.renderer import _draw_image_layer, _state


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
    obj = {"type": "image"}
    state = {"path": str(asset), "x": 10, "y": 10, "w": 40, "h": 40, "fit": "cover"}
    _draw_image_layer(canvas, obj, state, {})
    assert canvas.getpixel((20, 20)) == (255, 0, 0, 255)
    assert canvas.getpixel((80, 80)) == (0, 0, 0, 255)
