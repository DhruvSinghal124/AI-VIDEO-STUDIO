from studio.retime import fit_to_narration


def _board():
    return {
        "settings": {"sfx_events": [{"type": "impact", "start": 5.0}]},
        "scenes": [{"start": 0, "end": 5}, {"start": 5, "end": 10}],
    }


def test_scenes_follow_spoken_segments():
    board = _board()
    fit_to_narration(board, [{"start": 0, "end": 2}, {"start": 3, "end": 12}])
    assert [(s["start"], s["end"]) for s in board["scenes"]] == [(0, 3), (3, 12)]
    assert board["settings"]["sfx_events"][0]["start"] == 3


def test_scenes_scale_when_counts_differ():
    board = _board()
    fit_to_narration(board, [{"start": 0, "end": 20}])
    assert [(s["start"], s["end"]) for s in board["scenes"]] == [(0, 10), (10, 20)]
