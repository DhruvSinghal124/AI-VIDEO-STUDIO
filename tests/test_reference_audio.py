from studio.reference_audio import parse_audio_diagnostics, speech_metrics


def test_parse_audio_diagnostics_extracts_loudness_and_silence():
    log = """
    I: -14.2 LUFS
    LRA: 3.1 LU
    Peak: -1.4 dBFS
    RMS level dB: -18.2
    Peak level dB: -1.1
    silence_start: 2.000
    silence_end: 2.750 | silence_duration: 0.750
    silence_start: 8.000
    """
    result = parse_audio_diagnostics(log, 10.0)
    assert result["integrated_loudness_lufs"] == -14.2
    assert result["loudness_range_lu"] == 3.1
    assert result["true_peak_dbfs"] == -1.4
    assert result["rms_level_db"] == -18.2
    assert result["silence_seconds"] == 2.75
    assert result["silence_intervals"] == [
        {"start": 2.0, "end": 2.75, "duration": 0.75},
        {"start": 8.0, "end": 10.0, "duration": 2.0},
    ]


def test_parse_audio_diagnostics_handles_missing_measurements():
    result = parse_audio_diagnostics("", 12.0)
    assert result["integrated_loudness_lufs"] is None
    assert result["silence_intervals"] == []
    assert result["silence_ratio"] == 0.0


def test_speech_metrics_calculates_timed_word_rate():
    result = speech_metrics([
        {"text": "नमस्ते दुनिया", "words": [
            {"word": "नमस्ते", "start": 0.0, "end": 0.5},
            {"word": "दुनिया", "start": 0.5, "end": 1.0},
        ]}
    ], 1.0)
    assert result["transcript"] == "नमस्ते दुनिया"
    assert result["word_count_estimate"] == 2
    assert result["timed_word_count"] == 2
    assert result["words_per_minute_estimate"] == 120.0
