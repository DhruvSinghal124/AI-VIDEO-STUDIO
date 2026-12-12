"""Deterministic and local-LLM quality review for topic-generated story plans."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


def _normalise(value: str) -> str:
    return " ".join(re.findall(r"[\w]+", value.casefold(), flags=re.UNICODE))


def deterministic_story_checks(plan: dict[str, Any]) -> dict[str, Any]:
    """Check story structure and pacing without making subjective quality claims."""
    segments = plan.get("segments", [])
    scenes = plan.get("scenes", [])
    beats = plan.get("beats", [])
    dialogue = [str(item.get("text", "")).strip() for item in segments if isinstance(item, dict)]
    normalized_lines = [_normalise(item) for item in dialogue if item]
    unique_lines = set(normalized_lines)
    word_count = sum(len(item.split()) for item in dialogue)
    target_duration = float(plan.get("duration_target_seconds", 45) or 45)
    estimated_speech_seconds = word_count / 2.25
    duration_ratio = estimated_speech_seconds / target_duration if target_duration > 0 else 0.0
    repeated_line_ratio = (
        1.0 - len(unique_lines) / len(normalized_lines) if normalized_lines else 1.0
    )
    unique_scenes = {
        _normalise(str(item.get("text", "")))
        for item in scenes if isinstance(item, dict) and str(item.get("text", "")).strip()
    }
    speaker_count = len({
        str(item.get("speaker", "narrator"))
        for item in segments if isinstance(item, dict)
    })
    emotion_count = len({
        str(item.get("emotion", "neutral"))
        for item in segments if isinstance(item, dict)
    })

    checks = [
        {"name": "hook_present", "passed": bool(str(plan.get("hook", "")).strip()),
         "detail": "A spoken opening hook is present."},
        {"name": "dialogue_present", "passed": bool(dialogue),
         "detail": f"{len(dialogue)} dialogue segments."},
        {"name": "scene_coverage", "passed": len(scenes) >= 3 and len(unique_scenes) >= 3,
         "detail": f"{len(scenes)} scenes, {len(unique_scenes)} distinct scene descriptions."},
        {"name": "story_beats_present", "passed": len(beats) >= 3,
         "detail": f"{len(beats)} listed story beats."},
        {"name": "dialogue_repetition", "passed": repeated_line_ratio <= 0.20,
         "detail": f"{repeated_line_ratio:.0%} repeated dialogue lines."},
        {"name": "speech_duration_plausible", "passed": 0.55 <= duration_ratio <= 1.20,
         "detail": (
             f"Estimated spoken duration {estimated_speech_seconds:.1f}s for "
             f"{target_duration:.0f}s target (rough 135 words/min estimate)."
         )},
    ]
    warnings = []
    if emotion_count < 2:
        warnings.append("Dialogue uses only one emotion label; review whether the emotional arc needs variation.")
    if speaker_count == 1:
        warnings.append("Only one speaker is used; this may be intentional but limits character interaction.")
    if repeated_line_ratio > 0.20:
        warnings.append("Repeated dialogue lines may make the story feel circular.")
    if not 0.55 <= duration_ratio <= 1.20:
        warnings.append("Dialogue length may be too short or too dense for the target duration.")
    passed = sum(item["passed"] for item in checks)
    return {
        "score": round(100 * passed / len(checks), 1),
        "checks": checks,
        "warnings": warnings,
        "metrics": {
            "dialogue_segment_count": len(dialogue),
            "scene_count": len(scenes),
            "story_beat_count": len(beats),
            "word_count": word_count,
            "estimated_speech_seconds": round(estimated_speech_seconds, 1),
            "target_duration_seconds": target_duration,
            "speaker_count": speaker_count,
            "emotion_count": emotion_count,
            "repeated_line_ratio": round(repeated_line_ratio, 4),
        },
    }


def _parse_model_response(payload: dict[str, Any]) -> dict[str, Any]:
    response = payload.get("response", payload)
    if isinstance(response, str):
        critique = json.loads(response)
    elif isinstance(response, dict):
        critique = response
    else:
        raise ValueError("Story critic response must be a JSON object.")
    score = critique.get("overall_score")
    if not isinstance(score, (int, float)) or not 0 <= score <= 10:
        raise ValueError("Story critic must return an overall_score from 0 to 10.")
    if not isinstance(critique.get("issues", []), list):
        raise TypeError("Story critic issues must be a list.")
    return critique


def _call_ollama(
    plan: dict[str, Any], *, model: str, base_url: str, timeout: int
) -> dict[str, Any]:
    brief = {
        "title": plan.get("title"),
        "hook": plan.get("hook"),
        "segments": plan.get("segments", []),
        "scenes": plan.get("scenes", []),
        "beats": plan.get("beats", []),
        "duration_target_seconds": plan.get("duration_target_seconds"),
        "language": plan.get("language", "Hindi/Hinglish"),
    }
    prompt = (
        "Act as a rigorous short-form story editor for an original Hindi/Hinglish animated short. "
        "Evaluate story craft, not production polish. Check whether the hook creates honest curiosity, "
        "the premise is clear, events cause one another, characters have understandable motivations, "
        "dialogue sounds natural and distinct, emotions develop, scenes support the spoken story, "
        "the ending pays off the opening, and the story avoids repetition, clichés and unsupported facts. "
        "Use exact dialogue/scene evidence in every issue. Do not invent missing context. Return JSON only: "
        '{"overall_score":0,"summary":"...","dimensions":{"hook":0,"clarity":0,"causality":0,'
        '"character_motivation":0,"emotional_arc":0,"scene_dialogue_match":0,"payoff":0,'
        '"originality":0},"strengths":["..."],'
        '"issues":[{"severity":"low|medium|high","dimension":"...","evidence":"exact phrase or scene",'
        '"observation":"...","recommendation":"specific rewrite direction"}],'
        '"rewrite_suggestions":["..."],"human_review_items":["..."]}. '
        "Scores are 0-10. A short story can be simple; do not penalize simplicity if it is coherent. "
        "Do not rewrite the entire story. Story plan follows:\n"
        + json.dumps(brief, ensure_ascii=False)
    )
    body = json.dumps({
        "model": model, "prompt": prompt, "stream": False, "format": "json",
        "options": {"temperature": 0.1},
    }).encode("utf-8")
    request = urllib.request.Request(
        base_url.rstrip("/") + "/api/generate", data=body,
        headers={"Content-Type": "application/json"}, method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return _parse_model_response(json.loads(response.read().decode("utf-8")))


def evaluate_story_plan(
    plan: dict[str, Any],
    *,
    model: str = "llama3.2:3b",
    base_url: str = "http://127.0.0.1:11434",
    timeout: int = 600,
    use_llm: bool = True,
) -> dict[str, Any]:
    """Return deterministic checks plus an optional local Ollama story-editor review."""
    structural = deterministic_story_checks(plan)
    model_review: dict[str, Any]
    if not use_llm:
        model_review = {"status": "SKIPPED"}
    else:
        try:
            model_review = {"status": "COMPLETE", "model": model,
                            "critique": _call_ollama(plan, model=model, base_url=base_url, timeout=timeout)}
        except (urllib.error.URLError, TimeoutError, ValueError, TypeError, OSError) as exc:
            model_review = {"status": "UNAVAILABLE", "model": model, "error": str(exc)}
    return {
        "status": "REVIEW_REQUIRED",
        "deterministic_review": structural,
        "model_review": model_review,
        "human_review_required": True,
        "limitations": [
            "The deterministic score checks structure and pacing heuristics, not literary quality.",
            "The local language-model review is subjective and can miss cultural nuance or factual errors.",
            "Review Hindi/Hinglish wording, sensitive claims, character motivation and the final payoff yourself.",
        ],
    }


def write_story_report(report: dict[str, Any], output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output
