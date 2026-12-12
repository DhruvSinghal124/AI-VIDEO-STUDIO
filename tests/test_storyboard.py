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
