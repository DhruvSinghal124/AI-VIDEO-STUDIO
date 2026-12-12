from studio.lipsync_qa import evaluate_lipsync


def test_evaluate_lipsync_reports_healthy_timeline_and_script():
    words = [
        {"word": "नमस्ते", "start": 0.0, "end": 0.5},
        {"word": "दोस्तों", "start": 0.55, "end": 1.0},
    ]
    cues = {"mouthCues": [
        {"start": 0.0, "end": 0.3, "value": "D"},
        {"start": 0.3, "end": 0.55, "value": "X"},
        {"start": 0.55, "end": 0.85, "value": "C"},
        {"start": 0.85, "end": 1.0, "value": "X"},
    ]}
    report = evaluate_lipsync(words, cues, "नमस्ते दोस्तों")
    assert report["status"] == "HEURISTIC_REVIEW"
    assert report["alignment_health_score"] > 90
    assert report["metrics"]["speech_timeline_coverage"] == 1.0
    assert report["metrics"]["script_transcript_similarity"] == 1.0


def test_evaluate_lipsync_flags_open_mouth_during_pause():
    words = [
        {"word": "पहला", "start": 0.0, "end": 0.3},
        {"word": "दूसरा", "start": 1.0, "end": 1.3},
    ]
    cues = {"mouthCues": [
        {"start": 0.0, "end": 0.3, "value": "D"},
        {"start": 0.3, "end": 1.0, "value": "C"},
        {"start": 1.0, "end": 1.3, "value": "D"},
    ]}
    report = evaluate_lipsync(words, cues, "पहला दूसरा")
    assert report["metrics"]["silence_mouth_control"] == 0.0
    assert any("pauses" in warning for warning in report["warnings"])


def test_evaluate_lipsync_reports_unavailable_when_rhubarb_missing():
    report = evaluate_lipsync([], None, "नमस्ते")
    assert report["status"] == "UNAVAILABLE"
    assert report["alignment_health_score"] is None
