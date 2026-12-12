from studio.qc import _intervals, quality_report


def test_parse_black_intervals():
    log = "black_start:0.500 black_end:1.250 black_duration:0.750"
    assert _intervals(log, "black") == [
        {"start": 0.5, "end": 1.25, "duration": 0.75}
    ]


def test_parse_freeze_intervals():
    log = (
        "[Parsed_freezedetect] lavfi.freezedetect.freeze_start: 2.000\\n"
        "[Parsed_freezedetect] lavfi.freezedetect.freeze_end: 4.500"
    )
    assert _intervals(log, "freeze") == [
        {"start": 2.0, "end": 4.5, "duration": 2.5}
    ]


def test_unclosed_interval_is_ignored():
    assert _intervals("silence_start:1.0", "silence") == []


def test_quality_report_checks_true_portrait_ratio(monkeypatch, tmp_path):
    import studio.qc as qc

    media = {
        "video": {"width": 720, "height": 1280, "fps": "24/1"},
        "has_audio": True,
        "duration_seconds": 10.0,
        "size_bytes": 1000,
    }
    monkeypatch.setattr(qc, "probe_media", lambda path: media)
    (tmp_path / "clip.mp4").touch()
    report = quality_report(tmp_path / "clip.mp4", expected_fps=24)
    assert report["checks"]["portrait_9_16"] is True
    assert report["technical_pass"] is True


def test_quality_report_rejects_wrong_portrait_ratio(monkeypatch, tmp_path):
    import studio.qc as qc

    media = {
        "video": {"width": 720, "height": 1000, "fps": "24/1"},
        "has_audio": True,
        "duration_seconds": 10.0,
        "size_bytes": 1000,
    }
    monkeypatch.setattr(qc, "probe_media", lambda path: media)
    (tmp_path / "clip.mp4").touch()
    report = quality_report(tmp_path / "clip.mp4")
    assert report["checks"]["portrait_9_16"] is False
    assert report["technical_pass"] is False
