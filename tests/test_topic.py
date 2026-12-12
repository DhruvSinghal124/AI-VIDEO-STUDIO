import json
from pathlib import Path

import pytest

from studio.topic import _extract_json, _validate_plan, build_assets, package_delivery


def sample_plan():
    return {
        "title": "रात का रहस्य",
        "hook": "उस रात दरवाज़ा खुद खुला।",
        "segments": [{"speaker": "narrator", "emotion": "suspense", "text": "उस रात दरवाज़ा खुद खुला।"}],
        "scenes": [{"text": "रात के बारह बजे"}, {"text": "दरवाज़ा खुला"}, {"text": "लेकिन घर खाली था"}],
        "description": "एक छोटी मौलिक कहानी।",
        "hashtags": ["HindiStory", "#Mystery"],
        "thumbnail_text": "कौन था वहाँ?",
        "beats": ["शुरुआत", "रहस्य", "खुलासा"],
    }


def test_extract_json_from_fenced_response():
    assert _extract_json(' ```json\n{"title":"ok"}\n``` ') == {"title": "ok"}


def test_validate_rejects_unknown_emotion():
    plan = sample_plan()
    plan["segments"][0]["emotion"] = "magical"
    with pytest.raises(ValueError, match="emotion"):
        _validate_plan(plan)


def test_build_assets_writes_valid_storyboard_and_upload_pack(tmp_path):
    build_assets(sample_plan(), tmp_path / "demo")
    assert all((tmp_path / "demo" / name).is_file() for name in (
        "topic_plan.json", "upload_pack.json", "thumbnail_concept.jpg",
        "source/storyboard.json", "source/dialogue.json",
    ))
    storyboard = json.loads((tmp_path / "demo/source/storyboard.json").read_text(encoding="utf-8"))
    assert len(storyboard["scenes"]) == 3
    image_parts = [obj for obj in storyboard["scenes"][0]["objects"] if obj["type"] == "image"]
    assert len(image_parts) >= 6
    assert any(obj.get("parent") for obj in image_parts)
    assert any(obj.get("viseme_paths") for obj in image_parts)
    assert any(any("rotation" in frame for frame in obj.get("keyframes", [])) for obj in image_parts)
    assert all(Path(obj["path"]).is_file() for obj in image_parts)
    metadata = json.loads((tmp_path / "demo/upload_pack.json").read_text(encoding="utf-8"))
    assert metadata["hashtags"] == ["#HindiStory", "#Mystery"]


def test_build_assets_applies_selected_renderable_style(tmp_path):
    build_assets(sample_plan(), tmp_path / "paper", style="paper_atlas")
    storyboard = json.loads((tmp_path / "paper/source/storyboard.json").read_text(encoding="utf-8"))
    metadata = json.loads((tmp_path / "paper/upload_pack.json").read_text(encoding="utf-8"))
    assert storyboard["scenes"][0]["background"] == "#E8D9B5"
    assert storyboard["settings"]["caption_style"] == "minimal"
    assert metadata["visual_style_label"] == "Paper Atlas"



def test_package_delivery_creates_zip_and_sha256_manifest(tmp_path):
    project = tmp_path / "project"
    build_assets(sample_plan(), project, style="clean_tech")
    video = tmp_path / "final.mp4"
    video.write_bytes(b"test-video")
    (project / "story_qa.json").write_text('{"status":"REVIEW_REQUIRED"}', encoding="utf-8")
    result = package_delivery(project, video, {})
    assert Path(result["bundle"]).is_file()
    manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
    assert manifest["files"]
    assert any(item["path"] == "delivery/final_video.mp4" for item in manifest["files"])
    assert any(item["path"] == "delivery/story_qa.json" for item in manifest["files"])
    assert len(next(item for item in manifest["files"] if item["path"] == "delivery/final_video.mp4")["sha256"]) == 64



def test_validate_rejects_out_of_range_dialogue_pause():
    plan = sample_plan()
    plan["segments"][0]["pause_after_ms"] = 9000
    with pytest.raises(ValueError, match="pause_after_ms"):
        _validate_plan(plan)


def test_validate_rejects_invalid_scene_background():
    plan = sample_plan()
    plan["scenes"][0]["background"] = "not-a-color"
    with pytest.raises(ValueError, match="hex color"):
        _validate_plan(plan)



def test_topic_storyboard_contains_timed_sfx_events(tmp_path):
    plan = {
        "title": "Test story", "hook": "Listen.", "segments": [
            {"speaker": "narrator", "emotion": "neutral", "text": "Listen."},
            {"speaker": "character_male", "emotion": "suspense", "text": "What was that?"},
        ],
        "scenes": [{"text": "LISTEN"}, {"text": "WHAT WAS THAT"}, {"text": "THE REVEAL"}],
        "description": "A test.", "hashtags": ["Test"], "thumbnail_text": "LISTEN",
        "beats": ["Hook", "Reveal"],
    }
    assets = build_assets(plan, tmp_path / "sfx-project", style="suspense")
    storyboard = json.loads(Path(assets["storyboard"]).read_text(encoding="utf-8"))
    events = storyboard["settings"]["sfx_events"]
    assert any(event["type"] == "whoosh" for event in events)
    assert any(event["type"] == "impact" for event in events)
    assert any(event["type"] == "chime" for event in events)
    assert all(event["start"] >= 0 for event in events)


def test_build_assets_uses_dialogue_emotion_for_expression_and_gesture(tmp_path):
    excited = sample_plan()
    excited["segments"][0]["emotion"] = "excited"
    build_assets(excited, tmp_path / "excited")
    sad = sample_plan()
    sad["segments"][0]["emotion"] = "sad"
    build_assets(sad, tmp_path / "sad")
    excited_story = json.loads((tmp_path / "excited/source/storyboard.json").read_text(encoding="utf-8"))
    sad_story = json.loads((tmp_path / "sad/source/storyboard.json").read_text(encoding="utf-8"))
    excited_objects = excited_story["scenes"][0]["objects"]
    sad_objects = sad_story["scenes"][0]["objects"]
    excited_expression = next(obj for obj in excited_objects if obj.get("id") == "narrator_expression")
    sad_expression = next(obj for obj in sad_objects if obj.get("id") == "narrator_expression")
    assert "expression_excited.png" in excited_expression["path"]
    assert "expression_sad.png" in sad_expression["path"]
    excited_arm = next(obj for obj in excited_objects if obj.get("id") == "narrator_left_upper")
    sad_arm = next(obj for obj in sad_objects if obj.get("id") == "narrator_left_upper")
    assert excited_arm["keyframes"][0]["rotation"] != sad_arm["keyframes"][0]["rotation"]
