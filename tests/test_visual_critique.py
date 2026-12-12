import pytest

from studio.visual_critique import parse_vision_response, sample_timestamps


def test_sample_timestamps_are_evenly_spaced_and_inside_clip():
    assert sample_timestamps(12.0, 3) == [2.0, 6.0, 10.0]


@pytest.mark.parametrize("duration,count", [(0, 3), (10, 0), (10, 61)])
def test_sample_timestamps_reject_invalid_input(duration, count):
    with pytest.raises(ValueError):
        sample_timestamps(duration, count)


def test_parse_vision_response_accepts_valid_json_string():
    result = parse_vision_response({
        "response": '{"overall_score":7.5,"summary":"Clear subject",'
        '"issues":[],"frame_scores":[]}'
    })
    assert result["overall_score"] == 7.5
    assert result["summary"] == "Clear subject"


def test_parse_vision_response_rejects_invalid_score():
    with pytest.raises(ValueError, match="overall_score"):
        parse_vision_response({"response": '{"overall_score":12,"issues":[]}'})
