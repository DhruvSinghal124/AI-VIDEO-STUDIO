from pathlib import Path

import pytest

from studio import pipeline


def test_produce_video_runs_voice_alignment_render_and_qc(tmp_path: Path, monkeypatch):
    storyboard = tmp_path / "storyboard.json"
    storyboard.write_text(
        '{"title":"demo","settings":{"width":720,"height":1280,"fps":24,"sfx_events":[{"type":"whoosh","start":0.1}]},'
        '"scenes":[{"start":0,"end":2,"objects":[]}]}',
        encoding="utf-8",
    )
    dialogue = tmp_path / "dialogue.json"
    dialogue.write_text('{"segments":[{"text":"नमस्ते"}]}', encoding="utf-8")
    calls = []
    sfx_events = []

    def fake_sfx(events, output, duration):
        sfx_events.append((events, duration))
        Path(output).write_bytes(b"sfx")
        return Path(output)

    def fake_voice(script, output, profiles):
        Path(output).write_bytes(b"voice")
        calls.append("voice")
        return Path(output)

    alignment_options = []

    def fake_alignment(audio, output, **kwargs):
        alignment_options.append(kwargs)
        Path(output).write_text("1\n00:00:00,000 --> 00:00:01,000\nनमस्ते\n", encoding="utf-8")
        calls.append("alignment")
        return {"word_count": 1, "timing_method": "mock"}

    def fake_render(story, output, **kwargs):
        Path(output).write_bytes(b"mp4")
        assert Path(kwargs["sfx_path"]).is_file()
        calls.append(("render", story["settings"].get("caption_style")) )
        return Path(output)

    def fake_qc(path, **kwargs):
        calls.append("qc")
        return {"technical_pass": True, "checks": {"file_exists": True}}

    monkeypatch.setattr(pipeline, "render_dialogue", fake_voice)
    monkeypatch.setattr("studio.lipsync.generate_viseme_cues", lambda *args, **kwargs: None)
    monkeypatch.setattr("studio.sfx.render_sfx_bed", fake_sfx)
    monkeypatch.setattr(pipeline, "transcribe_audio_to_srt", fake_alignment)
    monkeypatch.setattr(pipeline, "render_storyboard", fake_render)
    monkeypatch.setattr(pipeline, "quality_report", fake_qc)

    result = pipeline.produce_video(
        storyboard, dialogue, tmp_path / "final.mp4", caption_style="word_pop"
    )

    assert calls == ["voice", "alignment", ("render", "word_pop"), "qc"]
    assert alignment_options[0]["max_words"] == 1
    assert result["technical_pass"] is True
    assert result["lip_sync_qa"]["status"] == "UNAVAILABLE"
    assert Path(result["lip_sync"]["qa_report"]).is_file()
    assert Path(result["video"]).is_file()
    assert Path(result["voice"]).is_file()
    assert Path(result["sound_effects"]).is_file()
    assert sfx_events[0][1] == 2
    assert Path(result["captions"]).is_file()
    assert Path(result["captions_vtt"]).is_file()
    assert Path(result["qc_report"]).is_file()
    assert Path(result["lip_sync"]["qa_report"]).is_file()


def test_produce_video_rejects_non_mp4_output(tmp_path: Path):
    with pytest.raises(ValueError, match=r"\.mp4"):
        pipeline.produce_video("story.json", "dialogue.json", tmp_path / "final.mov")


def test_produce_video_rejects_unknown_caption_theme(tmp_path: Path):
    storyboard = tmp_path / "storyboard.json"
    storyboard.write_text(
        '{"title":"demo","settings":{},"scenes":[{"start":0,"end":1,"objects":[]}]}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Unknown caption style"):
        pipeline.produce_video(storyboard, "dialogue.json", tmp_path / "final.mp4",
                               caption_style="made_up")
