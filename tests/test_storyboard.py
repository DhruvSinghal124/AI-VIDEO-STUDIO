import math

import pytest

from studio.storyboard import StoryboardError, validate_storyboard


def valid_story():
    return {
        "title": "test",
        "settings": {"width": 720, "height": 1280, "fps": 24},
        "scenes": [
            {"start": 0, "end": 2, "background": "#000000", "objects": [
                {"type": "text", "x": 10, "y": 10, "text": "hello"}
            ]},
        ],
    }


def test_valid_storyboard_passes():
    validate_storyboard(valid_story())


def test_missing_title_fails():
    story = valid_story()
    story["title"] = ""
    with pytest.raises(StoryboardError):
        validate_storyboard(story)


def test_overlapping_scenes_fail():
    story = valid_story()
    story["scenes"].append({"start": 1, "end": 3, "objects": []})
    with pytest.raises(StoryboardError):
        validate_storyboard(story)


def test_timeline_gap_fails():
    story = valid_story()
    story["scenes"].append({"start": 3, "end": 4, "objects": []})
    with pytest.raises(StoryboardError):
        validate_storyboard(story)


def test_unsupported_object_fails():
    story = valid_story()
    story["scenes"][0]["objects"][0]["type"] = "video_magic"
    with pytest.raises(StoryboardError):
        validate_storyboard(story)


def test_image_requires_path():
    story = valid_story()
    story["scenes"][0]["objects"][0] = {"type": "image"}
    with pytest.raises(StoryboardError):
        validate_storyboard(story)


@pytest.mark.parametrize("settings", [None, [], "bad"])
def test_malformed_settings_are_rejected(settings):
    story = valid_story()
    story["settings"] = settings
    with pytest.raises(StoryboardError, match="settings"):
        validate_storyboard(story)


@pytest.mark.parametrize("time_value", [math.nan, math.inf, -math.inf, "zero", True])
def test_non_finite_or_non_numeric_scene_times_are_rejected(time_value):
    story = valid_story()
    story["scenes"][0]["start"] = time_value
    with pytest.raises(StoryboardError):
        validate_storyboard(story)


@pytest.mark.parametrize("bad_object", [None, [], "text"])
def test_non_object_layers_are_rejected(bad_object):
    story = valid_story()
    story["scenes"][0]["objects"][0] = bad_object
    with pytest.raises(StoryboardError, match="must be an object"):
        validate_storyboard(story)


@pytest.mark.parametrize(
    "frames",
    [
        [None],
        [{"t": math.nan}],
        [{"t": 0.5}, {"t": 0.5}],
        [{"t": 0.8}, {"t": 0.2}],
        [{"t": 0.2, "ease": "bounce"}],
    ],
)
def test_malformed_keyframes_are_rejected(frames):
    story = valid_story()
    story["scenes"][0]["objects"][0]["keyframes"] = frames
    with pytest.raises(StoryboardError):
        validate_storyboard(story)


def test_invalid_caption_size_is_rejected():
    story = valid_story()
    story["settings"]["caption_font_size"] = 4
    with pytest.raises(StoryboardError, match="caption_font_size"):
        validate_storyboard(story)


def test_puppet_image_pivot_is_validated():
    story = valid_story()
    story["scenes"][0]["objects"][0] = {
        "type": "image", "path": "arm.png", "pivot": [10, 30],
        "keyframes": [{"t": 0, "rotation": 0}, {"t": 1, "rotation": 80}],
    }
    validate_storyboard(story)


@pytest.mark.parametrize("pivot", [[10], [1, 2, 3], ["x", 10], [math.nan, 5]])
def test_invalid_puppet_pivots_are_rejected(pivot):
    story = valid_story()
    story["scenes"][0]["objects"][0] = {
        "type": "image", "path": "arm.png", "pivot": pivot,
    }
    with pytest.raises(StoryboardError, match="pivot"):
        validate_storyboard(story)


@pytest.mark.parametrize(
    "key,value",
    [("music_volume", 1.5), ("voice_target_lufs", -40), ("music_volume", math.inf)],
)
def test_invalid_audio_mix_settings_are_rejected(key, value):
    story = valid_story()
    story["settings"][key] = value
    with pytest.raises(StoryboardError, match="Render setting"):
        validate_storyboard(story)


@pytest.mark.parametrize(
    "style",
    ["unknown", "", None],
)
def test_invalid_caption_styles_are_rejected(style):
    story = valid_story()
    story["settings"]["caption_style"] = style
    with pytest.raises(StoryboardError, match="caption_style"):
        validate_storyboard(story)


@pytest.mark.parametrize("position", ["left", "bottom-left", ""])
def test_invalid_caption_positions_are_rejected(position):
    story = valid_story()
    story["settings"]["caption_position"] = position
    with pytest.raises(StoryboardError, match="caption_position"):
        validate_storyboard(story)


def test_rig_parent_must_exist():
    story = valid_story()
    story["scenes"][0]["objects"] = [
        {"type": "image", "id": "arm", "parent": "missing", "path": "arm.png"}
    ]
    with pytest.raises(StoryboardError, match="does not exist"):
        validate_storyboard(story)


def test_rig_parent_cycle_is_rejected():
    story = valid_story()
    story["scenes"][0]["objects"] = [
        {"type": "image", "id": "arm", "parent": "hand", "path": "arm.png"},
        {"type": "image", "id": "hand", "parent": "arm", "path": "hand.png"},
    ]
    with pytest.raises(StoryboardError, match="cycle"):
        validate_storyboard(story)


def test_rig_ids_must_be_unique():
    story = valid_story()
    story["scenes"][0]["objects"] = [
        {"type": "image", "id": "arm", "path": "arm.png"},
        {"type": "image", "id": "arm", "path": "arm-copy.png"},
    ]
    with pytest.raises(StoryboardError, match="duplicate"):
        validate_storyboard(story)
