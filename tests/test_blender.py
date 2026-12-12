from pathlib import Path
import subprocess

import pytest

from studio import blender


def test_blender_info_accepts_supported_version(monkeypatch):
    monkeypatch.setattr(blender, "find_blender", lambda _path=None: "blender-test")
    monkeypatch.setattr(
        blender.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args[0], 0, stdout="Blender 4.4.3\n", stderr=""
        ),
    )
    info = blender.blender_info()
    assert info["version"] == "4.4.3"
    assert info["supported"] is True


def test_blender_info_rejects_old_version(monkeypatch):
    monkeypatch.setattr(blender, "find_blender", lambda _path=None: "blender-test")
    monkeypatch.setattr(
        blender.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args[0], 0, stdout="Blender 4.3.2\n", stderr=""
        ),
    )
    with pytest.raises(blender.BlenderBackendError, match="4.4"):
        blender.blender_info()


def test_blender_info_reports_missing_executable(monkeypatch):
    monkeypatch.setattr(blender.shutil, "which", lambda _name: None)
    monkeypatch.delenv("BLENDER_EXECUTABLE", raising=False)
    with pytest.raises(blender.BlenderBackendError, match="not found"):
        blender.find_blender()


def test_blender_render_runs_headless_and_writes_log(tmp_path: Path, monkeypatch):
    source = tmp_path / "scene.blend"
    source.write_bytes(b"fake blend")
    output = tmp_path / "renders" / "scene.mp4"
    monkeypatch.setattr(
        blender, "blender_info",
        lambda _path=None: {"executable": "blender-test", "version": "5.2.0", "supported": True},
    )

    def fake_run(command, **kwargs):
        assert "--background" in command
        assert "--python" in command
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(b"fake mp4")
        return subprocess.CompletedProcess(command, 0, stdout="rendered", stderr="")

    monkeypatch.setattr(blender.subprocess, "run", fake_run)
    result = blender.render_blend_file(source, output, width=720, height=1280, fps=24)
    assert Path(result["video"]).is_file()
    assert Path(result["log"]).read_text(encoding="utf-8") == "rendered\n"
    assert result["blender_version"] == "5.2.0"


def test_blender_render_rejects_invalid_arguments(tmp_path: Path):
    source = tmp_path / "scene.blend"
    source.write_bytes(b"fake blend")
    with pytest.raises(ValueError, match=r"\.mp4"):
        blender.render_blend_file(source, tmp_path / "scene.mov")
    with pytest.raises(ValueError, match="FPS"):
        blender.render_blend_file(source, tmp_path / "scene.mp4", fps=0)
