import json

from studio import hardware


def test_hardware_report_contains_privacy_safe_diagnostics(monkeypatch):
    monkeypatch.setattr(hardware, "_memory_info", lambda: {"total_gb": 16, "available_gb": 8})
    monkeypatch.setattr(
        hardware, "_command_version",
        lambda command, args=None, timeout=8: {
            "available": command in {"ffmpeg", "ffprobe"},
            "path": command if command in {"ffmpeg", "ffprobe"} else None,
            "version": "test",
        },
    )
    monkeypatch.setattr(hardware, "_nvidia_info", lambda: {"available": False})
    monkeypatch.setattr(
        hardware, "_service_health",
        lambda url, endpoint: {"available": False, "error": "not running"},
    )
    report = hardware.collect_hardware_report()
    assert report["status"] in {"READY_FOR_SMOKE_TEST", "SETUP_REQUIRED"}
    assert "logical_cpu_count" in report["system"]
    assert "disk_free_gb" in report["system"]
    assert report["required_checks"]["ffmpeg"] is True
    assert report["required_checks"]["ffprobe"] is True
    assert "privacy_note" in report
    assert "META_ACCESS_TOKEN" not in json.dumps(report)


def test_write_hardware_report_creates_json(tmp_path):
    path = hardware.write_hardware_report({"status": "READY"}, tmp_path / "hardware.json")
    assert path.is_file()
    assert json.loads(path.read_text(encoding="utf-8"))["status"] == "READY"
