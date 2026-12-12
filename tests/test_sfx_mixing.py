from studio.renderer import _audio_filter_complex


def test_audio_filter_mixes_voice_music_and_sfx_with_ducking():
    graph = _audio_filter_complex(
        has_narration=True, has_music=True, has_sfx=True,
        settings={"music_volume": 0.16, "sfx_volume": 0.45, "voice_target_lufs": -16},
    )
    assert "[music][voice_sc]sidechaincompress" in graph
    assert "[3:a]volume=0.45[sfx]" in graph
    assert "amix=inputs=3" in graph


def test_audio_filter_mixes_voice_and_sfx_without_music():
    graph = _audio_filter_complex(
        has_narration=True, has_music=False, has_sfx=True,
        settings={"sfx_volume": 0.5, "voice_target_lufs": -16},
    )
    assert "[voice][sfx]amix=inputs=2" in graph
