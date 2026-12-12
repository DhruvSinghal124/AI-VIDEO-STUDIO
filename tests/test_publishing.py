import json

import pytest

from studio import publishing


def make_inputs(tmp_path):
    video = tmp_path / "final.mp4"
    video.write_bytes(b"fake-mp4")
    metadata = tmp_path / "upload_pack.json"
    metadata.write_text(json.dumps({
        "title_options": ["मज़ेदार कहानी", "Hook"],
        "description": "एक छोटी कहानी",
        "hashtags": ["#HindiShorts", "#Story"],
    }), encoding="utf-8")
    return video, metadata


def test_publish_is_dry_run_by_default_and_never_uploads(tmp_path, monkeypatch):
    video, metadata = make_inputs(tmp_path)

    def fail_if_called(*args, **kwargs):
        raise AssertionError("upload must not start without confirmation")

    monkeypatch.setattr(publishing, "_youtube_upload", fail_if_called)
    result = publishing.publish_video(video, metadata, platform="youtube")
    assert result["status"] == "DRY_RUN"
    assert result["confirmation_required"] is True
    assert result["title"] == "मज़ेदार कहानी"


def test_instagram_requires_public_https_video_url(tmp_path, monkeypatch):
    video, metadata = make_inputs(tmp_path)
    monkeypatch.setenv("META_ACCESS_TOKEN", "test-token")
    with pytest.raises(ValueError, match="HTTPS"):
        publishing.publish_video(
            video, metadata, platform="instagram", confirm_upload=True,
            public_video_url="http://example.com/video.mp4", ig_user_id="123",
        )


def test_instagram_requires_meta_access_token(tmp_path, monkeypatch):
    video, metadata = make_inputs(tmp_path)
    monkeypatch.delenv("META_ACCESS_TOKEN", raising=False)
    with pytest.raises(ValueError, match="access token"):
        publishing.publish_video(
            video, metadata, platform="instagram", confirm_upload=True,
            public_video_url="https://example.com/video.mp4", ig_user_id="123",
        )


def test_confirmed_youtube_upload_dispatches_to_adapter(tmp_path, monkeypatch):
    video, metadata = make_inputs(tmp_path)
    seen = {}

    def fake_upload(path, upload_metadata, **kwargs):
        seen.update(platform="youtube", privacy=kwargs["privacy"], title=upload_metadata["title"])
        return {"status": "UPLOADED", "platform": "youtube", "video_id": "abc"}

    monkeypatch.setattr(publishing, "_youtube_upload", fake_upload)
    result = publishing.publish_video(
        video, metadata, platform="youtube", confirm_upload=True, privacy="unlisted",
    )
    assert result["status"] == "UPLOADED"
    assert seen == {"platform": "youtube", "privacy": "unlisted", "title": "मज़ेदार कहानी"}


def test_confirmed_instagram_upload_dispatches_to_adapter(tmp_path, monkeypatch):
    video, metadata = make_inputs(tmp_path)
    monkeypatch.setenv("META_ACCESS_TOKEN", "test-token")
    seen = {}

    def fake_upload(upload_metadata, **kwargs):
        seen.update(platform="instagram", url=kwargs["public_video_url"], user=kwargs["ig_user_id"])
        return {"status": "PUBLISHED", "platform": "instagram", "media_id": "456"}

    monkeypatch.setattr(publishing, "_instagram_upload", fake_upload)
    result = publishing.publish_video(
        video, metadata, platform="instagram", confirm_upload=True,
        public_video_url="https://cdn.example.com/final.mp4", ig_user_id="ig-123",
    )
    assert result["status"] == "PUBLISHED"
    assert seen == {
        "platform": "instagram", "url": "https://cdn.example.com/final.mp4", "user": "ig-123",
    }


def test_publish_rejects_missing_video_and_unknown_platform(tmp_path):
    _, metadata = make_inputs(tmp_path)
    with pytest.raises(FileNotFoundError):
        publishing.publish_video(tmp_path / "missing.mp4", metadata, platform="youtube")
    video, _ = make_inputs(tmp_path)
    with pytest.raises(ValueError, match="Supported platforms"):
        publishing.publish_video(video, metadata, platform="tiktok")


def test_upload_metadata_requires_object(tmp_path):
    metadata = tmp_path / "bad.json"
    metadata.write_text("[]", encoding="utf-8")
    with pytest.raises(TypeError):
        publishing.load_upload_metadata(metadata)
