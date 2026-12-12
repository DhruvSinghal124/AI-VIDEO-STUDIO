import pytest

from studio.pronunciation import (
    apply_pronunciation_lexicon,
    validate_pronunciation_lexicon,
)


def test_longest_phrase_wins_and_counts_are_returned():
    result, counts = apply_pronunciation_lexicon(
        "AI Video Studio uses AI.",
        {"AI": "ए आई", "AI Video Studio": "ए आई वीडियो स्टूडियो"},
    )
    assert result == "ए आई वीडियो स्टूडियो uses ए आई."
    assert counts == {"AI Video Studio": 1, "AI": 1}


def test_latin_term_does_not_match_inside_another_word():
    result, counts = apply_pronunciation_lexicon(
        "AI is useful; paid plans are optional.",
        {"AI": "ए आई"},
    )
    assert result == "ए आई is useful; paid plans are optional."
    assert counts == {"AI": 1}


def test_hindi_terms_are_substituted_literally():
    result, counts = apply_pronunciation_lexicon(
        "मेरा नाम Dhruv है।",
        {"Dhruv": "ध्रुव"},
    )
    assert result == "मेरा नाम ध्रुव है।"
    assert counts == {"Dhruv": 1}


def test_empty_lexicon_is_a_noop():
    assert apply_pronunciation_lexicon("नमस्ते", {}) == ("नमस्ते", {})


@pytest.mark.parametrize("value", [None, []])
def test_non_object_lexicon_is_rejected(value):
    with pytest.raises(TypeError):
        validate_pronunciation_lexicon(value)


@pytest.mark.parametrize("value", [{"AI": ""}, {"": "ए आई"}, {"AI": 12}])
def test_invalid_lexicon_entries_are_rejected(value):
    with pytest.raises(ValueError):
        validate_pronunciation_lexicon(value)
