from studio.story_qa import deterministic_story_checks, evaluate_story_plan, write_story_report


def sample_plan():
    return {
        "title": "रात का रहस्य",
        "hook": "दरवाज़े के पीछे कौन था?",
        "duration_target_seconds": 30,
        "segments": [
            {"speaker": "narrator", "emotion": "suspense", "text": "रात को दरवाज़ा खुला।"},
            {"speaker": "character_male", "emotion": "surprised", "text": "यहाँ कौन है?"},
            {"speaker": "narrator", "emotion": "warm", "text": "सुबह सच सामने आया।"},
        ],
        "scenes": [{"text": "रात का कमरा"}, {"text": "दरवाज़ा खुला"}, {"text": "सुबह का खुलासा"}],
        "beats": ["Hook", "Mystery", "Reveal"],
    }


def test_deterministic_story_checks_report_structure_and_pacing():
    report = deterministic_story_checks(sample_plan())
    names = {item["name"] for item in report["checks"]}
    assert {"hook_present", "dialogue_present", "scene_coverage", "story_beats_present"} <= names
    assert report["metrics"]["scene_count"] == 3
    assert report["metrics"]["speaker_count"] == 2
    assert report["metrics"]["emotion_count"] == 2


def test_deterministic_story_checks_detect_repeated_dialogue():
    plan = sample_plan()
    plan["segments"][1]["text"] = plan["segments"][0]["text"]
    report = deterministic_story_checks(plan)
    repeated = next(item for item in report["checks"] if item["name"] == "dialogue_repetition")
    assert repeated["passed"] is False


def test_evaluate_story_plan_can_run_without_local_model():
    report = evaluate_story_plan(sample_plan(), use_llm=False)
    assert report["status"] == "REVIEW_REQUIRED"
    assert report["model_review"]["status"] == "SKIPPED"
    assert report["human_review_required"] is True


def test_write_story_report_creates_json(tmp_path):
    report = evaluate_story_plan(sample_plan(), use_llm=False)
    path = write_story_report(report, tmp_path / "story_qa.json")
    assert path.is_file()
    assert '"deterministic_review"' in path.read_text(encoding="utf-8")
