from pathlib import Path
from types import SimpleNamespace

import pytest

from studio.alignment import group_word_timestamps, transcribe_audio_to_srt, write_srt


def words(*items):
    return [SimpleNamespace(word=text, start=start, end=end) for text, start, end in items]


def test_group_word_timestamps_respects_word_limit():
    cues = group_word_timestamps(
        words(("Namaste", 0.0, 0.3), ("dosto", 0.31, 0.6), ("kaise", 0.7, 0.9)),
        max_words=2,
    )
    assert [cue["text"] for cue in cues] == ["Namaste dosto", "kaise"]
    assert cues[0]["start"] == 0.0
    assert cues[0]["end"] == 0.6


def test_group_word_timestamps_breaks_after_sentence_punctuation():
    cues = group_word_timestamps(
        words(("नमस्ते।", 0.0, 0.5), ("दोस्तों", 0.6, 1.0)),
    )
    assert len(cues) == 2


def test_group_word_timestamps_breaks_on_long_pause_and_chars():
    pause_cues = group_word_timestamps(
        words(("पहला", 0.0, 0.2), ("दूसरा", 1.0, 1.2)),
        max_gap_seconds=0.4,
    )
    char_cues = group_word_timestamps(
        words(("extraordinarily", 0.0, 0.3), ("longword", 0.4, 0.8)),
        max_chars=16,
    )
    assert len(pause_cues) == 2
    assert len(char_cues) == 2


def test_invalid_word_timestamp_is_rejected():
    with pytest.raises(ValueError, match="Invalid word timing"):
        group_word_timestamps(words(("bad", 1.0, 0.5)))


def test_srt_writer_outputs_utf8_and_valid_cues(tmp_path: Path):
    output = write_srt(
        [{"start": 0.0, "end": 1.25, "text": "नमस्ते दोस्तों"}],
        tmp_path / "captions.srt",
    )
    assert output.read_text(encoding="utf-8") == (
        "1\n00:00:00,000 --> 00:00:01,250\nनमस्ते दोस्तों\n"
    )


def test_srt_writer_rejects_overlapping_cues(tmp_path: Path):
    with pytest.raises(ValueError, match="overlaps"):
        write_srt(
            [
                {"start": 0.0, "end": 2.0, "text": "first"},
                {"start": 1.5, "end": 3.0, "text": "second"},
            ],
            tmp_path / "bad.srt",
        )


def test_transcribe_audio_requires_existing_file(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        transcribe_audio_to_srt(tmp_path / "missing.wav", tmp_path / "captions.srt")

def test_transcribe_audio_uses_word_timestamps_and_writes_metadata(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    audio = tmp_path / "approved-voice.mp3"
    audio.write_bytes(b"not decoded by the fake backend")
    calls = {}

    class FakeWhisperModel:
        def __init__(self, model_size, device, compute_type):
            calls["init"] = (model_size, device, compute_type)

        def transcribe(self, source, **kwargs):
            calls["transcribe"] = kwargs
            segment = SimpleNamespace(
                words=words(("नमस्ते", 0.0, 0.4), ("दोस्तों।", 0.45, 0.9))
            )
            info = SimpleNamespace(language="hi", language_probability=0.99)
            return [segment], info

    monkeypatch.setitem(
        sys.modules,
        "faster_whisper",
        SimpleNamespace(WhisperModel=FakeWhisperModel),
    )
    result = transcribe_audio_to_srt(
        audio, tmp_path / "approved-voice.srt", model_size="tiny", language="hi"
    )

    srt = Path(result["output_srt"]).read_text(encoding="utf-8")
    metadata = Path(result["metadata_json"]).read_text(encoding="utf-8")
    assert "नमस्ते दोस्तों।" in srt
    assert '"timing_method"' in metadata
    assert calls["transcribe"]["word_timestamps"] is True
    assert calls["transcribe"]["vad_filter"] is True
    assert result["word_count"] == 2

def test_transcribe_audio_uses_word_timestamps_and_writes_metadata(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    audio = tmp_path / "approved-voice.mp3"
    audio.write_bytes(b"fake audio input")
    calls = {}

    class FakeWhisperModel:
        def __init__(self, model_size, device, compute_type):
            calls["init"] = (model_size, device, compute_type)

        def transcribe(self, source, **kwargs):
            calls["transcribe"] = kwargs
            segment = SimpleNamespace(
                words=words(("नमस्ते", 0.0, 0.4), ("दोस्तों।", 0.45, 0.9))
            )
            info = SimpleNamespace(language="hi", language_probability=0.99)
            return [segment], info

    monkeypatch.setitem(
        sys.modules,
        "faster_whisper",
        SimpleNamespace(WhisperModel=FakeWhisperModel),
    )
    result = transcribe_audio_to_srt(
        audio, tmp_path / "approved-voice.srt", model_size="tiny", language="hi"
    )

    srt = Path(result["output_srt"]).read_text(encoding="utf-8")
    metadata = Path(result["metadata_json"]).read_text(encoding="utf-8")
    assert "नमस्ते दोस्तों।" in srt
    assert '"timing_method"' in metadata
    assert calls["transcribe"]["word_timestamps"] is True
    assert calls["transcribe"]["vad_filter"] is True
    assert result["word_count"] == 2
