"""Optional local Gradio interface with script/voice audition before rendering."""
from __future__ import annotations

import json
from pathlib import Path

from .pipeline import produce_video
from .story_qa import evaluate_story_plan, write_story_report
from .style_registry import STYLES
from .topic import build_assets, generate_plan, package_delivery
from .voice_script import load_voice_config, render_audition_set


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
) -> tuple[dict[str, str], str, list[str]]:
    """Create the script/storyboard and synthesize audition samples before video rendering."""
    if not topic or not topic.strip():
        raise ValueError("Enter a topic before preparing the short.")
    root = Path(output_root)
    root.mkdir(parents=True, exist_ok=True)
    safe_stem = "".join(char.lower() if char.isalnum() else "-" for char in topic[:42]).strip("-")
    project_dir = root / (safe_stem or "short")
    plan = generate_plan(topic.strip(), duration=int(duration), tone=tone)
    assets = build_assets(plan, project_dir, style=visual_style,
                          comfyui_url=comfyui_url or None, comfyui_checkpoint=comfyui_checkpoint or None)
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
    if tts_engine == "pocket-hindi":
        from .pocket_voice import render_pocket_audition_set
        auditions = render_pocket_audition_set(assets["dialogue"], project_dir / "voice_auditions", profiles_path)
    else:
        auditions = render_audition_set(assets["dialogue"], project_dir / "voice_auditions", profiles_path)
    state = {
        "project_dir": str(project_dir),
        "storyboard": assets["storyboard"],
        "dialogue": assets["dialogue"],
        "output": str(root / f"{safe_stem or 'short'}.mp4"),
        "profiles": str(profiles_path),
        "tts_engine": tts_engine,
        "story_qa": str(story_qa_path),
    }
    preview = json.dumps({
        "title": plan["title"], "hook": plan["hook"],
        "dialogue": plan["segments"], "story_beats": plan.get("beats", []),
        "visual_style": visual_style, "story_quality_review": story_qa,
    }, ensure_ascii=False, indent=2)
    return state, preview, [str(path) for path in auditions]


def render_approved_short(state: dict[str, str], approved: bool) -> tuple[str, str, str, str, str]:
    """Render only after the user explicitly confirms that the voice auditions were reviewed."""
    if not state:
        raise ValueError("Prepare a topic and review the voice auditions first.")
    if not approved:
        raise ValueError("Tick the voice-approval checkbox after listening to the auditions.")
    output = Path(state["output"])
    result = produce_video(
        state["storyboard"], state["dialogue"], output,
        model_size="tiny", language="hi", device="cpu",
        profiles_path=state.get("profiles", "config/voice_profiles.json"),
        tts_engine=state.get("tts_engine", "edge"),
    )
    project_dir = Path(state["project_dir"])
    delivery = package_delivery(project_dir, output, result)
    return (
        str(output), result["captions"], str(project_dir / "upload_pack.json"),
        delivery["bundle"],
        json.dumps({"technical_pass": result["technical_pass"], "qc": result["qc"]}, ensure_ascii=False, indent=2),
    )


def launch() -> None:
    """Start the optional local web UI."""
    try:
        import gradio as gr
    except ImportError as exc:
        raise RuntimeError('Install the UI extra with: pip install -e ".[ui]"') from exc

    voice_config = load_voice_config("config/voice_profiles.json")
    voice_choices = sorted({speaker["voice"] for speaker in voice_config["speakers"].values()})
    with gr.Blocks(title="AI Video Studio", theme=gr.themes.Soft(), css="""
        .gradio-container {max-width: 1120px !important}
        #hero {padding: 26px 30px; border-radius: 18px; background: #101827; color: #fff}
        #hero h1 {margin: 0 0 8px; font-size: 30px}
        #hero p {margin: 0; opacity: .82}
    """) as demo:
        gr.HTML('<div id="hero"><h1>AI Video Studio</h1><p>One topic → Hindi/Hinglish story → animated 2D short → upload-ready project pack. Local-first, free-first.</p></div>')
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
                prepare = gr.Button("1. Create story & voice auditions", variant="primary")
                script = gr.Code(label="Review generated script", language="json")
                auditions = gr.File(label="Listen to speaker voice auditions", file_count="multiple")
                approved = gr.Checkbox(label="I listened to the auditions and approve the configured voices")
                render = gr.Button("2. Render approved video")
                gr.Markdown("Requires Ollama, FFmpeg and the first Whisper model download. Edge TTS uses internet; Pocket Hindi is local after model download and needs the optional [pocket] extra.")
            with gr.Column(scale=3):
                video = gr.Video(label="Final MP4")
                qc = gr.Code(label="Technical quality report", language="json")
        with gr.Row():
            captions = gr.File(label="Captions (SRT)")
            upload_pack = gr.File(label="Upload metadata")
            bundle = gr.File(label="Complete project ZIP")
        prepare.click(
            prepare_short, inputs=[topic, duration, style, tone, narrator_voice, male_voice, female_voice, tts_engine, narrator_pocket_voice, male_pocket_voice, female_pocket_voice, comfyui_url, comfyui_checkpoint],
            outputs=[state, script, auditions],
        )
        render.click(
            render_approved_short, inputs=[state, approved],
            outputs=[video, captions, upload_pack, bundle, qc],
        )
    demo.launch(server_name="127.0.0.1", share=False)


if __name__ == "__main__":
    launch()
