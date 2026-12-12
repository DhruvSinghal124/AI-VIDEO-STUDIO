from pathlib import Path

import pytest

from studio.captions import caption_at, load_srt


def test_load_srt_and_lookup(tmp_path: Path):
    source = tmp_path / "captions.srt"
    source.write_text(
        "1\n00:00:01,000 --> 00:00:02,500\nनमस्ते\n\n"
        "2\n00:00:03,000 --> 00:00:04,000\nदुनिया\n",
        encoding="utf-8",
    )
    captions = load_srt(source)
    assert caption_at(captions, 1.5) == "नमस्ते"
    assert caption_at(captions, 2.7) is None
    assert caption_at(captions, 3.2) == "दुनिया"


def test_overlapping_srt_fails(tmp_path: Path):
    source = tmp_path / "bad.srt"
    source.write_text(
        "1\n00:00:01,000 --> 00:00:03,000\nA\n\n"
        "2\n00:00:02,000 --> 00:00:04,000\nB\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        load_srt(source)
