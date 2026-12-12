import math

import pytest

from studio.rig import solve_two_bone_ik


def test_two_bone_ik_reaches_reachable_target():
    result = solve_two_bone_ik((0, 0), (6, 8), 6, 6)
    elbow = result["elbow"]
    assert result["target_reached"] is True
    assert math.isclose(math.hypot(*elbow), 6, rel_tol=1e-6)
    assert math.isclose(math.dist(elbow, (6, 8)), 6, rel_tol=1e-6)


def test_two_bone_ik_clamps_unreachable_target():
    result = solve_two_bone_ik((0, 0), (30, 0), 5, 4)
    assert result["target_reached"] is False
    assert math.isclose(math.hypot(*result["elbow"]), 5, rel_tol=1e-6)


@pytest.mark.parametrize("upper,lower", [(0, 2), (2, -1)])
def test_two_bone_ik_rejects_non_positive_lengths(upper, lower):
    with pytest.raises(ValueError, match="positive"):
        solve_two_bone_ik((0, 0), (1, 1), upper, lower)
