"""Topic-to-production planning with a local Ollama model and upload metadata packaging.

The planner creates original scripts and motion-graphics storyboards. It does not
claim that hooks are viral or that text-only graphics are equivalent to generated footage.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from .character_assets import create_character_assets
from .rig import solve_two_bone_ik
from .storyboard import validate_storyboard
from .style_registry import get_style

EMOTIONS = {"neutral", "warm", "sad", "suspense", "excited", "angry", "comedic"}
SPEAKERS = {"narrator", "character_male", "character_female"}
PALETTES = [
    ("#101827", "#F4B942"), ("#17233B", "#E07A5F"),
    ("#102A2A", "#62C6B8"), ("#241B35", "#C6A0F6"),
]

GESTURE_TARGETS = {
    "neutral": {"left": (225.0, 835.0), "right": (495.0, 835.0), "left_peak": (225.0, 805.0), "right_peak": (495.0, 805.0)},
    "warm": {"left": (190.0, 790.0), "right": (530.0, 790.0), "left_peak": (210.0, 755.0), "right_peak": (510.0, 755.0)},
    "sad": {"left": (270.0, 900.0), "right": (450.0, 900.0), "left_peak": (280.0, 875.0), "right_peak": (440.0, 875.0)},
    "suspense": {"left": (235.0, 680.0), "right": (485.0, 680.0), "left_peak": (250.0, 650.0), "right_peak": (470.0, 650.0)},
    "excited": {"left": (220.0, 630.0), "right": (500.0, 630.0), "left_peak": (195.0, 600.0), "right_peak": (525.0, 600.0)},
    "angry": {"left": (270.0, 700.0), "right": (450.0, 700.0), "left_peak": (255.0, 680.0), "right_peak": (465.0, 680.0)},
    "comedic": {"left": (230.0, 650.0), "right": (490.0, 820.0), "left_peak": (210.0, 625.0), "right_peak": (510.0, 790.0)},
}


def _prompt(topic: str, language: str, audience: str, tone: str, duration: int) -> str:
    return f"""You are a Hindi-first short-form story producer. Create an ORIGINAL {duration}-second
vertical short about: {topic!r}. Language: {language}. Audience: {audience}. Tone: {tone}.
Return ONLY valid JSON with keys:
title (short), hook (one spoken opening line that earns attention honestly),
segments (6-12 objects: speaker narrator|character_male|character_female,
emotion neutral|warm|sad|suspense|excited|angry|comedic, text in {language},
pause_after_ms integer 0-900), scenes (6-10 objects: text short enough for a
vertical screen, background hex color), description (2-3 sentences), hashtags
(array of 5-8 strings), thumbnail_text (2-5 words), pinned_comment (one question),
and beats (array of 3-5 story beats). Start with a concrete curiosity gap, deliver
payoff, avoid fake claims, fabricated facts, engagement bait and copied catchphrases.
Keep spoken dialogue natural and concise. Every segment must be original.
Do not include markdown fences or any text outside JSON."""


def _extract_json(raw: str) -> dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^\`\`\`(?:json)?\s*|\s*\`\`\`$", "", text, flags=re.IGNORECASE)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("Local model did not return a JSON object.")
    value = json.loads(text[start:end + 1])
    if not isinstance(value, dict):
        raise TypeError("Topic plan must be a JSON object.")
    return value


def generate_plan(topic: str, *, model: str = "llama3.2:3b", language: str = "Hindi/Hinglish",
                  audience: str = "18-30", tone: str = "curiosity and suspense",
                  duration: int = 45) -> dict[str, Any]:
    """Generate a structured short plan using a locally installed Ollama model."""
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")
    if duration not in {30, 45, 60}:
        raise ValueError("Duration must be 30, 45 or 60 seconds.")
    executable = shutil.which("ollama")
    if not executable:
        raise RuntimeError("Ollama is not installed or not on PATH. Install Ollama and pull a model first.")
    check = subprocess.run([executable, "list"], capture_output=True, text=True, check=False)
    if check.returncode:
        raise RuntimeError(check.stderr.strip() or "Could not query Ollama models.")
    if model not in check.stdout:
        raise RuntimeError(f"Ollama model {model!r} is not installed. Run: ollama pull {model}")
    result = subprocess.run(
        [executable, "run", model, _prompt(topic, language, audience, tone, duration)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=600, check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Ollama generation failed.")
    plan = _extract_json(result.stdout)
    _validate_plan(plan)
    plan["topic"] = topic
    plan["language"] = language
    plan["duration_target_seconds"] = duration
    plan["model"] = model
    return plan


def _validate_plan(plan: dict[str, Any]) -> None:
    required = ("title", "hook", "segments", "scenes", "description", "hashtags", "thumbnail_text")
    missing = [key for key in required if key not in plan]
    if missing:
        raise ValueError(f"Topic plan is missing: {', '.join(missing)}")
    if not isinstance(plan["segments"], list) or not plan["segments"]:
        raise ValueError("Topic plan must contain dialogue segments.")
    if not isinstance(plan["scenes"], list) or len(plan["scenes"]) < 3:
        raise ValueError("Topic plan must contain at least three scenes.")
    for i, segment in enumerate(plan["segments"], 1):
        if not isinstance(segment, dict) or not str(segment.get("text", "")).strip():
            raise ValueError(f"Dialogue segment {i} has no text.")
        if segment.get("speaker", "narrator") not in SPEAKERS:
            raise ValueError(f"Dialogue segment {i} has an unsupported speaker.")
        if segment.get("emotion", "neutral") not in EMOTIONS:
            raise ValueError(f"Dialogue segment {i} has an unsupported emotion.")
        pause = segment.get("pause_after_ms", 0)
        if isinstance(pause, bool) or not isinstance(pause, int) or not 0 <= pause <= 5000:
            raise ValueError(f"Dialogue segment {i} pause_after_ms must be an integer from 0 to 5000.")
    for i, scene in enumerate(plan["scenes"], 1):
        if not isinstance(scene, dict) or not str(scene.get("text", "")).strip():
            raise ValueError(f"Scene {i} has no on-screen text.")
        background = scene.get("background")
        if background is not None and (
            not isinstance(background, str) or re.fullmatch(r"#[0-9a-fA-F]{6}", background) is None
        ):
            raise ValueError(f"Scene {i} background must be a six-digit hex color.")
    if not isinstance(plan["hashtags"], list) or not all(isinstance(tag, str) for tag in plan["hashtags"]):
        raise ValueError("Topic plan hashtags must be a list of strings.")
    if not isinstance(plan["thumbnail_text"], str) or not plan["thumbnail_text"].strip():
        raise ValueError("Topic plan thumbnail_text must be a non-empty string.")


def _thumbnail(path: Path, text: str, accent: str, character_path: str | None = None) -> None:
    """Compose a high-contrast 16:9 thumbnail with a reusable character cut-out."""
    width, height = 1280, 720
    image = Image.new("RGB", (width, height))
    pixels = image.load()
    top = (13, 22, 39)
    bottom = (34, 25, 55)
    for y in range(height):
        blend = y / max(1, height - 1)
        color = tuple(round(top[i] * (1 - blend) + bottom[i] * blend) for i in range(3))
        for x in range(width):
            pixels[x, y] = color
    draw = ImageDraw.Draw(image)
    draw.ellipse((770, -250, 1450, 650), fill="#202D4A", outline=accent, width=12)
    draw.rounded_rectangle((58, 58, 1222, 662), radius=38, outline=accent, width=7)
    draw.rounded_rectangle((105, 105, 430, 158), radius=18, fill=accent)
    tag_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 24) if Path("C:/Windows/Fonts/arial.ttf").is_file() else ImageFont.load_default()
    draw.text((125, 118), "AIVS  /  ORIGINAL SHORT", fill="#101827", font=tag_font)
    font_path = next((candidate for candidate in (
        "C:/Windows/Fonts/Nirmala.ttf", "C:/Windows/Fonts/mangal.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ) if Path(candidate).is_file()), None)
    font = ImageFont.truetype(font_path, 82) if font_path else ImageFont.load_default()
    words = text.strip()[:48].split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) > 15 and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    try:
        draw.multiline_text((112, 250), "\n".join(lines[:3]), fill="#FFFFFF", font=font,
                            spacing=20, stroke_width=3, stroke_fill="#101827")
    except UnicodeEncodeError:
        draw.multiline_text((112, 250), "A STORY YOU DID NOT EXPECT", fill="#FFFFFF",
                            font=ImageFont.load_default(), spacing=16)
    if character_path and Path(character_path).is_file():
        character = Image.open(character_path).convert("RGBA")
        character.thumbnail((410, 570), Image.Resampling.LANCZOS)
        image_rgba = image.convert("RGBA")
        image_rgba.alpha_composite(character, (790, 105))
        image = image_rgba.convert("RGB")
    image.save(path, quality=94)


def build_assets(
    plan: dict[str, Any], project_dir: str | Path, *, style: str = "suspense",
    comfyui_url: str | None = None, comfyui_checkpoint: str | None = None,
) -> dict[str, str]:
    """Write validated dialogue, storyboard, metadata pack and a simple thumbnail concept."""
    _validate_plan(plan)
    root = Path(project_dir)
    root.mkdir(parents=True, exist_ok=True)
    source = root / "source"
    source.mkdir(parents=True, exist_ok=True)
    duration = int(plan.get("duration_target_seconds", 45))
    visual_style = get_style(style)
    # At least one scene per spoken segment, so every speaker gets screen time.
    count = max(len(plan["segments"]), len(plan["scenes"]))
    scenes = [plan["scenes"][i * len(plan["scenes"]) // count] for i in range(count)]
    scene_duration = duration / len(scenes)
    width, height, fps = 720, 1280, 24
    rendered_scenes = []
    asset_root = root / "assets" / "characters"
    roles = sorted({str(segment.get("speaker", "narrator")) for segment in plan["segments"]})
    characters = {role: create_character_assets(asset_root, role) for role in roles}
    segments = plan["segments"]
    scene_backgrounds: dict[int, str] = {}
    if comfyui_url:
        from .comfyui import generate_scene_background
        background_root = root / "assets" / "backgrounds"
        for scene_index, scene in enumerate(scenes):
            scene_prompt = (
                f"Vertical 9:16 background environment for an original {visual_style['label']} short, "
                f"scene: {scene['text']}. {visual_style['label']} art direction, cinematic composition, "
                "rich environmental detail, clean negative space for subtitles, no people, no characters, "
                "no text, no letters, no logos, coherent color palette."
            )
            generated = generate_scene_background(
                scene_prompt, background_root / f"scene_{scene_index + 1:02d}.png",
                base_url=comfyui_url, checkpoint=comfyui_checkpoint, seed=20261212 + scene_index,
            )
            scene_backgrounds[scene_index] = str(generated.resolve())
    for index, scene in enumerate(scenes):
        start, end = index * scene_duration, (index + 1) * scene_duration
        background = visual_style["backgrounds"][index % len(visual_style["backgrounds"])]
        accent = visual_style["accent"]
        text = str(scene["text"]).strip()[:90]
        segment = segments[index * len(segments) // count]
        speaker = str(segment.get("speaker", "narrator"))
        emotion = str(segment.get("emotion", "neutral"))
        gesture = GESTURE_TARGETS.get(emotion, GESTURE_TARGETS["neutral"])
        character = characters.get(speaker, characters[roles[0]])
        character_objects = []
        # Two-bone IK is solved at authored gesture poses and sampled into renderer keyframes.
        for side, shoulder, targets, bend in (
            ("left", (292.0, 755.0),
             (gesture["left"], gesture["left_peak"], gesture["left"]), 1),
            ("right", (428.0, 755.0),
             (gesture["right"], gesture["right_peak"], gesture["right"]), -1),
        ):
            upper_frames, lower_frames = [], []
            for pose_t, target in zip((0.0, 0.5, 1.0), targets):
                solved = solve_two_bone_ik(shoulder, target, 76.0, 76.0, bend=bend)
                upper_frames.append({"t": pose_t, "rotation": solved["shoulder_degrees"],
                                     "ease": "ease_in_out"})
                lower_frames.append({"t": pose_t, "rotation": solved["elbow_degrees"],
                                     "ease": "ease_in_out"})
            upper_id = f"{speaker}_{side}_upper"
            character_objects.extend([
                {"type": "image", "id": upper_id, "path": character[f"{side}_upper"],
                 "x": shoulder[0] - 12, "y": shoulder[1] - 14, "w": 88, "h": 28,
                 "fit": "contain", "pivot": [12, 14], "keyframes": upper_frames},
                {"type": "image", "id": f"{speaker}_{side}_forearm",
                 "parent": upper_id, "path": character[f"{side}_forearm"],
                 "x": 88, "y": 14, "w": 88, "h": 28, "fit": "contain",
                 "pivot": [12, 14], "keyframes": lower_frames},
            ])
        character_objects.extend([
            {"type": "image", "id": f"{speaker}_body", "path": character["body"],
             "x": 230, "y": 570, "w": 260, "h": 555, "fit": "contain",
             "keyframes": [{"t": 0, "y": 570}, {"t": 0.5, "y": 560, "ease": "ease_in_out"}, {"t": 1, "y": 570}]},
            {"type": "image", "id": f"{speaker}_expression",
             "path": character["expressions"].get(emotion, character["expressions"]["neutral"]),
             "x": 230, "y": 570, "w": 260, "h": 555, "fit": "contain",
             "keyframes": [{"t": 0, "y": 570}, {"t": 0.5, "y": 560, "ease": "ease_in_out"}, {"t": 1, "y": 570}]},
            {"type": "image", "id": f"{speaker}_blink", "path": character["blink"],
             "x": 230, "y": 570, "w": 260, "h": 555, "fit": "contain",
             "keyframes": [{"t": 0, "opacity": 0}, {"t": 0.16, "opacity": 255},
                           {"t": 0.19, "opacity": 0}, {"t": 0.73, "opacity": 255},
                           {"t": 0.76, "opacity": 0}, {"t": 1, "opacity": 0}]},
            {"type": "image", "id": f"{speaker}_mouth", "path": character["visemes"]["X"],
             "viseme_paths": character["visemes"], "speaker": speaker, "x": 230, "y": 570, "w": 260, "h": 555,
             "fit": "contain", "keyframes": [{"t": 0, "path": character["visemes"]["X"]}]},
        ])
        rendered_scenes.append({
            "start": round(start, 3), "end": round(end, 3), "background": scene.get("background", background),
            "objects": [
                *([{"type": "image", "path": scene_backgrounds[index], "x": 0, "y": 0,
                    "w": 720, "h": 1280, "fit": "cover",
                    "keyframes": [{"t": 0, "x": 0, "y": 0, "w": 720, "h": 1280},
                                  {"t": 1, "x": -18, "y": -32, "w": 756, "h": 1344,
                                   "ease": "ease_in_out"}]}] if index in scene_backgrounds else []),
                {"type": "rect", "x": 54, "y": 300, "w": 612, "h": 5, "fill": accent,
                 "keyframes": [{"t": 0, "w": 0}, {"t": 1, "w": 612, "ease": "ease_out"}]},
                *character_objects,
                {"type": "text", "x": 360, "y": 360, "text": text, "font_size": 40,
                 "fill": "#FFFFFF", "anchor": "mm",
                 "keyframes": [{"t": 0, "y": 420, "opacity": 0}, {"t": 0.35, "y": 360, "opacity": 255, "ease": "ease_out"}]},
                {"type": "text", "x": 360, "y": 1180, "text": str(plan["title"])[:48],
                 "font_size": 22, "fill": accent, "anchor": "mm"},
            ],
        })
    sfx_events = []
    for index, scene in enumerate(rendered_scenes):
        sfx_events.append({"type": "whoosh", "start": max(0.0, float(scene["start"]) - 0.12), "duration": 0.45})
        if index == len(rendered_scenes) - 1:
            sfx_events.append({"type": "chime", "start": max(0.0, float(scene["end"]) - 0.8), "duration": 0.8})
        elif index > 0:
            sfx_events.append({"type": "impact", "start": float(scene["start"]), "duration": 0.5})
    storyboard = {"title": plan["title"], "settings": {
        "width": width, "height": height, "fps": fps, "crf": 20,
        "caption_style": visual_style["caption_style"], "caption_position": "bottom",
        "sfx_events": sfx_events, "sfx_volume": 0.45,
        "platform_safe_zone": True,
    }, "scenes": rendered_scenes}
    validate_storyboard(storyboard)
    dialogue = {"title": plan["title"], "language": "hi-IN", "segments": plan["segments"]}
    storyboard_path, dialogue_path = source / "storyboard.json", source / "dialogue.json"
    storyboard_path.write_text(json.dumps(storyboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    dialogue_path.write_text(json.dumps(dialogue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    hashtags = [tag if str(tag).startswith("#") else f"#{tag}" for tag in plan["hashtags"]]
    metadata = {
        "visual_style": style, "visual_style_label": visual_style["label"],
        "title_options": [str(plan["title"]), str(plan["hook"])[:90]],
        "description": plan["description"], "hashtags": hashtags,
        "pinned_comment": plan.get("pinned_comment", ""),
        "hook": plan["hook"], "story_beats": plan.get("beats", []),
        "thumbnail_text": plan["thumbnail_text"],
        "disclaimer": "These are creative suggestions, not a guarantee of reach, views or virality. Review claims and platform policies before posting.",
    }
    metadata_path = root / "upload_pack.json"
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    thumb_path = root / "thumbnail_concept.jpg"
    _thumbnail(thumb_path, str(plan["thumbnail_text"]), visual_style["accent"],
               characters[roles[0]]["body"])
    plan_path = root / "topic_plan.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"storyboard": str(storyboard_path), "dialogue": str(dialogue_path),
            "upload_pack": str(metadata_path), "thumbnail": str(thumb_path), "plan": str(plan_path)}



def package_delivery(project_dir: str | Path, video_path: str | Path, result: dict[str, Any]) -> dict[str, str]:
    """Create a reproducible delivery folder, SHA-256 manifest and ZIP project bundle."""
    root = Path(project_dir)
    delivery = root / "delivery"
    delivery.mkdir(parents=True, exist_ok=True)
    candidates = {
        "final_video.mp4": Path(video_path),
        "captions.srt": Path(result.get("captions", "")),
        "captions.vtt": Path(result.get("captions_vtt", "")),
        "voice.mp3": Path(result.get("voice", "")),
        "sound_effects.wav": Path(result.get("sound_effects") or ""),
        "lip_sync.json": Path((result.get("lip_sync") or {}).get("file") or ""),
        "lip_sync_qa.json": Path((result.get("lip_sync") or {}).get("qa_report") or ""),
        "speaker_timings.json": Path(result.get("speaker_timings") or ""),
        "technical_qc.json": Path(result.get("qc_report", "")),
        "upload_pack.json": root / "upload_pack.json",
        "thumbnail_concept.jpg": root / "thumbnail_concept.jpg",
        "topic_plan.json": root / "topic_plan.json",
        "story_qa.json": root / "story_qa.json",
    }
    copied: list[Path] = []
    for name, source in candidates.items():
        if str(source) and source.is_file():
            destination = delivery / name
            if source.resolve() != destination.resolve():
                shutil.copy2(source, destination)
            copied.append(destination)
    manifest = {
        "format_version": 1,
        "video": str(Path(video_path).name),
        "files": [
            {"path": path.relative_to(root).as_posix(),
             "size_bytes": path.stat().st_size,
             "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
            for path in sorted(copied)
        ],
        "notes": [
            "Generated locally from the saved topic plan and source storyboard.",
            "Review visual quality, Hindi pronunciation, caption timing and factual claims before publishing.",
        ],
    }
    manifest_path = delivery / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    bundle_path = root / "project_bundle.zip"
    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(root.rglob("*")):
            if path.is_file() and path != bundle_path:
                archive.write(path, path.relative_to(root).as_posix())
    return {"bundle": str(bundle_path), "manifest": str(manifest_path)}
