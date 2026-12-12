from __future__ import annotations

import wave

import pytest

from studio.sfx import render_sfx_bed


def test_render_sfx_bed_creates_stereo_pcm(tmp_path):
    output = render_sfx_bed(
        [{"type": "whoosh", "start": 0.2}, {"type": "impact", "start": 0.8}],
        tmp_path / "effects.wav", 2.0,
    )
    with wave.open(str(output), "rb") as audio:
        assert audio.getnchannels() == 2
        assert audio.getframerate() == 22050
        assert audio.getnframes() == 44100
        assert audio.getsampwidth() == 2


def test_sfx_rejects_unknown_type(tmp_path):
    with pytest.raises(ValueError, match="Unknown SFX"):
        render_sfx_bed([{"type": "explosion"}], tmp_path / "bad.wav", 1.0)


def test_sfx_rejects_invalid_event_time(tmp_path):
    with pytest.raises(ValueError, match="non-negative"):
        render_sfx_bed([{"type": "click", "start": -1}], tmp_path / "bad.wav", 1.0)
