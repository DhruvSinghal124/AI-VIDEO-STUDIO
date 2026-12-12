from pathlib import Path

import pytest

from studio.project import create_project, slugify


def test_slugify():
    assert slugify("My First Video!") == "my-first-video"


def test_create_project(tmp_path: Path):
    project = create_project("A story about courage", tmp_path / "courage")
    assert (project / "project.json").is_file()
    assert (project / "source" / "storyboard.json").is_file()
    assert (project / "captions" / "narration.srt").is_file()


def test_create_project_refuses_overwrite(tmp_path: Path):
    target = tmp_path / "existing"
    target.mkdir()
    with pytest.raises(FileExistsError):
        create_project("topic", target)
