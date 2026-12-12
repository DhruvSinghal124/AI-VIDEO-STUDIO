"""Render a deterministic procedural-character demo for CI."""
from __future__ import annotations

import json
from pathlib import Path

from studio.qc import quality_report
from studio.renderer import render_storyboard
from studio.topic import build_assets

PLAN = {
    "title": "The Missing Key",
    "hook": "At midnight, the locked door opened.",
    "segments": [
        {"speaker": "narrator", "emotion": "suspense", "text": "At midnight, the locked door opened."},
        {"speaker": "character_male", "emotion": "sad", "text": "But nobody was inside."},
        {"speaker": "character_female", "emotion": "excited", "text": "The key was in my hand all along."},
    ],
    "scenes": [
        {"text": "MIDNIGHT. THE DOOR OPENS."},
        {"text": "NO ONE IS INSIDE."},
        {"text": "THE KEY WAS NEVER LOST."},
    ],
    "description": "A short original mystery.",
    "hashtags": ["HindiStory", "Mystery"],
    "thumbnail_text": "WHO OPENED IT?",
    "beats": ["Mystery", "Reveal", "Payoff"],
    "duration_target_seconds": 3,
}


def main() -> None:
    root = Path("/tmp/aivs-character-demo")
    assets = build_assets(PLAN, root, style="cutout_puppet")
    output = Path("/tmp/aivs-character-demo.mp4")
    storyboard = json.loads(Path(assets["storyboard"]).read_text(encoding="utf-8"))
    render_storyboard(storyboard, output)
    report = quality_report(output, expected_width=720, expected_height=1280, expected_fps=24)
    if not report["technical_pass"]:
        raise SystemExit(json.dumps(report, indent=2))
    print(json.dumps({"video": str(output), "technical_pass": True}, indent=2))


if __name__ == "__main__":
    main()
