"""Stretch storyboard timing so scenes follow the real narration length."""
from __future__ import annotations

from typing import Any


def fit_to_narration(storyboard: dict[str, Any], speaker_timings: list[dict[str, Any]]) -> None:
    """Retime scenes (and their sound effects) in place to match generated speech.

    With one scene per spoken segment, each scene starts when its segment starts.
    Otherwise all scenes are scaled by the same factor.
    """
    scenes = storyboard["scenes"]
    old = [float(scene["start"]) for scene in scenes] + [float(scenes[-1]["end"])]
    total = float(speaker_timings[-1]["end"])
    if total <= 0:
        return
    if len(speaker_timings) == len(scenes):
        new = [0.0] + [float(item["start"]) for item in speaker_timings[1:]] + [total]
    else:
        new = [point * total / old[-1] for point in old]

    def remap(t: float) -> float:
        for i in range(len(scenes)):
            if t < old[i + 1]:
                break
        ratio = (t - old[i]) / (old[i + 1] - old[i])
        return round(new[i] + min(max(ratio, 0.0), 1.0) * (new[i + 1] - new[i]), 3)

    for event in storyboard.get("settings", {}).get("sfx_events", []):
        event["start"] = remap(float(event["start"]))
    for i, scene in enumerate(scenes):
        scene["start"], scene["end"] = round(new[i], 3), round(new[i + 1], 3)
