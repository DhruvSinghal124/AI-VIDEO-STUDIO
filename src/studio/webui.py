"""Local Gradio Studio with progress, silent animatic preview and editable production JSON."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

from .pipeline import produce_video
from .renderer import render_storyboard
from .story_qa import evaluate_story_plan, write_story_report
from .storyboard import validate_storyboard
from .style_registry import STYLES
from .topic import EMOTIONS, SPEAKERS, build_assets, generate_plan, package_delivery
from .voice_script import load_voice_config, render_audition_set


def _update_progress(progress: Any, value: float, description: str) -> None:
    if progress is not None:
        progress(value, desc=description)


def _validate_dialogue(dialogue: dict[str, Any]) -> None:
    segments = dialogue.get("segments")
    if not isinstance(segments, list) or not segments:
        raise ValueError("Dialogue JSON must contain a non-empty segments list.")
    for index, segment in enumerate(segments, start=1):
        if not isinstance(segment, dict) or not str(segment.get("text", "")).strip():
            raise ValueError(f"Dialogue segment {index} needs non-empty text.")
        if segment.get("speaker", "narrator") not in SPEAKERS:
            raise ValueError(f"Dialogue segment {index} has an unsupported speaker.")
        if segment.get("emotion", "neutral") not in EMOTIONS:
            raise ValueError(f"Dialogue segment {index} has an unsupported emotion.")
        pause = segment.get("pause_after_ms", 0)
        if isinstance(pause, bool) or not isinstance(pause, int) or not 0 <= pause <= 5000:
            raise ValueError(f"Dialogue segment {index} pause_after_ms must be an integer from 0 to 5000.")


def apply_editor_overrides(
    state: dict[str, str],
    storyboard_json: str | None,
    dialogue_json: str | None,
) -> None:
    """Validate and persist user-edited storyboard/dialogue JSON before rendering."""
    storyboard = None
    dialogue = None
    if storyboard_json and storyboard_json.strip():
        storyboard = json.loads(storyboard_json)
        if not isinstance(storyboard, dict):
            raise TypeError("Storyboard editor must contain a JSON object.")
        validate_storyboard(storyboard)
    if dialogue_json and dialogue_json.strip():
        dialogue = json.loads(dialogue_json)
        if not isinstance(dialogue, dict):
            raise TypeError("Dialogue editor must contain a JSON object.")
        _validate_dialogue(dialogue)
    if storyboard is not None:
        Path(state["storyboard"]).write_text(
            json.dumps(storyboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    if dialogue is not None:
        Path(state["dialogue"]).write_text(
            json.dumps(dialogue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


def prepare_short(
    topic: str,
    duration: int,
    visual_style: str,
    tone: str,
    narrator_voice: str | None = None,
    male_voice: str | None = None,
    female_voice: str | None = None,
    tts_engine: str = "edge",
    narrator_pocket_voice: str | None = None,
    male_pocket_voice: str | None = None,
    female_pocket_voice: str | None = None,
    comfyui_url: str | None = None,
    comfyui_checkpoint: str | None = None,
    output_root: str = "outputs",
    progress: Any = None,
) -> tuple[dict[str, str], str, list[str], str, str, str, str]:
    """Create story, quality review, editable JSON, voice auditions and silent animatic."""
    if not topic or not topic.strip():
        raise ValueError("Enter a topic before preparing the short.")
    root = Path(output_root)
    root.mkdir(parents=True, exist_ok=True)
    safe_stem = "".join(char.lower() if char.isalnum() else "-" for char in topic[:42]).strip("-")
    project_dir = root / (safe_stem or "short")
    _update_progress(progress, 0.05, "Planning original story")
    plan = generate_plan(topic.strip(), duration=int(duration), tone=tone)
    _update_progress(progress, 0.22, "Building scenes and character assets")
    assets = build_assets(plan, project_dir, style=visual_style,
                          comfyui_url=comfyui_url or None, comfyui_checkpoint=comfyui_checkpoint or None)
    _update_progress(progress, 0.42, "Reviewing story structure and consistency")
    story_qa = evaluate_story_plan(plan)
    story_qa_path = write_story_report(story_qa, project_dir / "story_qa.json")
    profiles = load_voice_config("config/voice_profiles.json")
    selected = {"narrator": narrator_voice, "character_male": male_voice, "character_female": female_voice}
    for role, voice in selected.items():
        if voice:
            profiles["speakers"][role]["voice"] = voice
    pocket_selected = {
        "narrator": narrator_pocket_voice,
        "character_male": male_pocket_voice,
        "character_female": female_pocket_voice,
    }
    for role, voice in pocket_selected.items():
        if voice and voice.strip():
            profiles["speakers"][role]["pocket_voice"] = voice.strip()
    profiles_path = project_dir / "voice_profiles.json"
    profiles_path.write_text(json.dumps(profiles, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _update_progress(progress, 0.58, "Creating voice audition samples")
    if tts_engine == "pocket-hindi":
        from .pocket_voice import render_pocket_audition_set
        auditions = render_pocket_audition_set(assets["dialogue"], project_dir / "voice_auditions", profiles_path)
    else:
        auditions = render_audition_set(assets["dialogue"], project_dir / "voice_auditions", profiles_path)

    storyboard_path = Path(assets["storyboard"])
    dialogue_path = Path(assets["dialogue"])
    storyboard_data = json.loads(storyboard_path.read_text(encoding="utf-8"))
    preview_storyboard = deepcopy(storyboard_data)
    preview_storyboard.setdefault("settings", {})["fps"] = 12
    preview_path = project_dir / "animatic_preview.mp4"
    preview_error = None
    _update_progress(progress, 0.78, "Rendering silent animatic preview")
    try:
        render_storyboard(preview_storyboard, preview_path)
    except (OSError, RuntimeError, ValueError) as exc:
        preview_error = str(exc)

    state = {
        "project_dir": str(project_dir),
        "storyboard": str(storyboard_path),
        "dialogue": str(dialogue_path),
        "output": str(root / f"{safe_stem or 'short'}.mp4"),
        "profiles": str(profiles_path),
        "tts_engine": tts_engine,
        "story_qa": str(story_qa_path),
        "preview": str(preview_path) if preview_path.is_file() else "",
    }
    preview = json.dumps({
        "title": plan["title"], "hook": plan["hook"],
        "dialogue": plan["segments"], "story_beats": plan.get("beats", []),
        "visual_style": visual_style,
        "story_quality_review": story_qa,
        "animatic_preview_error": preview_error,
    }, ensure_ascii=False, indent=2)
    _update_progress(progress, 1.0, "Preparation complete — edit JSON and review auditions")
    return (
        state, preview, [str(path) for path in auditions],
        storyboard_path.read_text(encoding="utf-8"),
        dialogue_path.read_text(encoding="utf-8"),
        state["preview"],
        story_qa_path.read_text(encoding="utf-8"),
    )


def render_approved_short(
    state: dict[str, str],
    approved: bool,
    storyboard_json: str | None = None,
    dialogue_json: str | None = None,
    progress: Any = None,
) -> tuple[str, str, str, str, str, str]:
    """Validate edits and render only after explicit voice approval."""
    if not state:
        raise ValueError("Prepare a topic and review the voice auditions first.")
    if not approved:
        raise ValueError("Tick the voice-approval checkbox after listening to the auditions.")
    _update_progress(progress, 0.08, "Validating your storyboard and dialogue edits")
    apply_editor_overrides(state, storyboard_json, dialogue_json)
    output = Path(state["output"])
    _update_progress(progress, 0.18, "Rendering final video, narration and captions")
    result = produce_video(
        state["storyboard"], state["dialogue"], output,
        model_size="tiny", language="hi", device="cpu",
        profiles_path=state.get("profiles", "config/voice_profiles.json"),
        tts_engine=state.get("tts_engine", "edge"),
    )
    project_dir = Path(state["project_dir"])
    _update_progress(progress, 0.90, "Packaging final project and QA reports")
    delivery = package_delivery(project_dir, output, result)
    lipsync_path = Path((result.get("lip_sync") or {}).get("qa_report") or "")
    lipsync_report = (
        lipsync_path.read_text(encoding="utf-8") if lipsync_path.is_file()
        else json.dumps({"status": "UNAVAILABLE"}, indent=2)
    )
    _update_progress(progress, 1.0, "Video export complete")
    return (
        str(output), result["captions"], str(project_dir / "upload_pack.json"),
        delivery["bundle"],
        json.dumps({"technical_pass": result["technical_pass"], "qc": result["qc"]}, ensure_ascii=False, indent=2),
        lipsync_report,
    )


def launch() -> None:
    """Start the optional local web UI."""
    try:
        import gradio as gr
    except ImportError as exc:
        raise RuntimeError('Install the UI extra with: pip install -e ".[ui]"') from exc

    voice_config = load_voice_config("config/voice_profiles.json")
    voice_choices = sorted({speaker["voice"] for speaker in voice_config["speakers"].values()})

    def prepare_callback(*args: Any) -> tuple[Any, ...]:
        return prepare_short(*args, progress=gr.Progress())

    def render_callback(*args: Any) -> tuple[str, ...]:
        return render_approved_short(*args, progress=gr.Progress())

    with gr.Blocks(title="AI Video Studio", theme=gr.themes.Soft(), css="""
        .gradio-container {max-width: 1280px !important}
        #hero {padding: 26px 30px; border-radius: 18px; background: #101827; color: #fff}
        #hero h1 {margin: 0 0 8px; font-size: 30px}
        #hero p {margin: 0; opacity: .82}
    """) as demo:
        gr.HTML('<div id="hero"><h1>AI Video Studio</h1><p>One topic → Hindi/Hinglish story → editable animatic → approved voice → final short. Local-first, free-first.</p></div>')
        state = gr.State({})
        with gr.Row():
            with gr.Column(scale=2):
                topic = gr.Textbox(label="Video topic", placeholder="A strange mystery in an Indian hostel", lines=2)
                duration = gr.Radio([30, 45, 60], value=45, label="Target duration (seconds)")
                style = gr.Dropdown(choices=list(STYLES), value="suspense", label="Visual style")
                tone = gr.Dropdown(
                    ["curiosity and suspense", "emotional", "comedy", "motivational", "educational"],
                    value="curiosity and suspense", label="Story tone",
                )
                narrator_voice = gr.Dropdown(voice_choices, value=voice_config["speakers"]["narrator"]["voice"], label="Narrator voice")
                male_voice = gr.Dropdown(voice_choices, value=voice_config["speakers"]["character_male"]["voice"], label="Male character voice")
                female_voice = gr.Dropdown(voice_choices, value=voice_config["speakers"]["character_female"]["voice"], label="Female character voice")
                tts_engine = gr.Dropdown(["edge", "pocket-hindi"], value="edge", label="Speech engine")
                gr.Markdown("Pocket Hindi voice prompts: use your own recording only with permission, or keep the published default voice.")
                narrator_pocket_voice = gr.Textbox(label="Pocket narrator voice prompt (path or HF URI)", value="hf://Thanushttk/pocket-tts-hindi/voices/hindi.wav")
                male_pocket_voice = gr.Textbox(label="Pocket male character voice prompt (path or HF URI)", value="hf://Thanushttk/pocket-tts-hindi/voices/hindi.wav")
                female_pocket_voice = gr.Textbox(label="Pocket female character voice prompt (path or HF URI)", value="hf://Thanushttk/pocket-tts-hindi/voices/hindi.wav")
                comfyui_url = gr.Textbox(label="Optional local ComfyUI URL (leave blank for procedural scenes)", placeholder="http://127.0.0.1:8188")
                comfyui_checkpoint = gr.Textbox(label="ComfyUI checkpoint name (optional)")
                prepare = gr.Button("1. Create story, preview & voice auditions", variant="primary")
                script = gr.Code(label="Story overview", language="json")
                story_qa = gr.Code(label="Story quality review", language="json")
                auditions = gr.File(label="Listen to speaker voice auditions", file_count="multiple")
                approved = gr.Checkbox(label="I listened to the auditions and approve the configured voices")
                gr.Markdown("Edit the storyboard and dialogue below before rendering. Invalid JSON or unsupported fields will be rejected.")
                storyboard_editor = gr.Code(label="Edit storyboard JSON", language="json", lines=18)
                dialogue_editor = gr.Code(label="Edit dialogue JSON", language="json", lines=14)
                render = gr.Button("2. Render approved video")
                gr.Markdown("Requires Ollama, FFmpeg and the first Whisper model download. Edge TTS uses internet; Pocket Hindi is local after model download and needs the optional [pocket] extra.")
            with gr.Column(scale=3):
                animatic = gr.Video(label="Silent animatic preview")
                video = gr.Video(label="Final MP4")
                qc = gr.Code(label="Technical quality report", language="json")
                lipsync_qc = gr.Code(label="Hindi lip-sync QA", language="json")
        with gr.Row():
            captions = gr.File(label="Captions (SRT)")
            upload_pack = gr.File(label="Upload metadata")
            bundle = gr.File(label="Complete project ZIP")
        prepare.click(
            prepare_callback,
            inputs=[topic, duration, style, tone, narrator_voice, male_voice, female_voice,
                    tts_engine, narrator_pocket_voice, male_pocket_voice, female_pocket_voice,
                    comfyui_url, comfyui_checkpoint],
            outputs=[state, script, auditions, storyboard_editor, dialogue_editor, animatic, story_qa],
            show_progress="full",
        )
        render.click(
            render_callback, inputs=[state, approved, storyboard_editor, dialogue_editor],
            outputs=[video, captions, upload_pack, bundle, qc, lipsync_qc],
            show_progress="full",
        )
    demo.launch(server_name="127.0.0.1", share=False)


if __name__ == "__main__":
    launch()
