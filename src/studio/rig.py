"""Hierarchical transforms for articulated 2D image-part characters."""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any


def resolve_rig_states(
    objects: list[dict[str, Any]],
    local_time: float,
    scene_duration: float,
    state_fn: Callable[[dict[str, Any], float, float], dict[str, Any]],
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Resolve parent-child image transforms; coordinates are local to the parent canvas."""
    by_id = {
        obj["id"]: obj
        for obj in objects
        if isinstance(obj.get("id"), str) and obj["id"]
    }
    states = {id(obj): state_fn(obj, local_time, scene_duration) for obj in objects}
    resolved: dict[str, dict[str, Any]] = {}
    visiting: set[str] = set()

    def world_state(object_id: str) -> dict[str, Any]:
        if object_id in resolved:
            return resolved[object_id]
        if object_id in visiting:
            raise ValueError(f"Character rig contains a parent cycle at {object_id!r}.")
        visiting.add(object_id)
        obj = by_id[object_id]
        state = dict(states[id(obj)])
        parent_id = obj.get("parent")
        if parent_id:
            if parent_id not in by_id:
                raise ValueError(f"Character rig parent {parent_id!r} does not exist.")
            parent_obj = by_id[parent_id]
            if obj.get("type") != "image" or parent_obj.get("type") != "image":
                raise ValueError("Only image layers can participate in a 2D character rig.")
            parent = world_state(parent_id)
            parent_pivot = parent.get("pivot", [0, 0])
            px, py = float(parent_pivot[0]), float(parent_pivot[1])
            angle = math.radians(float(parent.get("rotation", 0)))
            cosine, sine = math.cos(angle), math.sin(angle)
            local_x, local_y = float(state.get("x", 0)), float(state.get("y", 0))
            dx, dy = local_x - px, local_y - py
            state["x"] = float(parent.get("x", 0)) + px + cosine * dx - sine * dy
            state["y"] = float(parent.get("y", 0)) + py + sine * dx + cosine * dy
            state["rotation"] = float(parent.get("rotation", 0)) + float(state.get("rotation", 0))
        visiting.remove(object_id)
        resolved[object_id] = state
        return state

    for object_id in by_id:
        world_state(object_id)
    return [
        (obj, resolved[obj["id"]] if obj.get("id") in resolved else states[id(obj)])
        for obj in objects
    ]



def solve_two_bone_ik(
    origin: tuple[float, float],
    target: tuple[float, float],
    upper_length: float,
    lower_length: float,
    *,
    bend: int = 1,
) -> dict[str, float | tuple[float, float]]:
    """Solve a planar two-segment limb and return elbow plus segment angles in degrees."""
    if upper_length <= 0 or lower_length <= 0:
        raise ValueError("Limb segment lengths must be positive.")
    if bend not in {-1, 1}:
        raise ValueError("bend must be -1 or 1.")
    ox, oy = origin
    tx, ty = target
    dx, dy = tx - ox, ty - oy
    distance = math.hypot(dx, dy)
    if distance < 1e-9:
        raise ValueError("IK target must differ from the limb origin.")
    minimum = abs(upper_length - lower_length) + 1e-6
    maximum = upper_length + lower_length - 1e-6
    clamped = min(max(distance, minimum), maximum)
    direction = math.atan2(dy, dx)
    shoulder_offset = math.acos(
        max(-1.0, min(1.0, (upper_length**2 + clamped**2 - lower_length**2)
                      / (2 * upper_length * clamped)))
    )
    shoulder = direction - bend * shoulder_offset
    elbow_x = ox + upper_length * math.cos(shoulder)
    elbow_y = oy + upper_length * math.sin(shoulder)
    forearm = math.atan2(ty - elbow_y, tx - elbow_x)
    elbow_angle = math.degrees(forearm - shoulder)
    return {
        "elbow": (elbow_x, elbow_y),
        "shoulder_degrees": math.degrees(shoulder),
        "elbow_degrees": elbow_angle,
        "target_reached": minimum <= distance <= maximum,
    }
