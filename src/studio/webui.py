"""Optional local Gradio interface with script/voice audition before rendering."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .pipeline import produce_video
from .style_registry import STYLES
from .topic import build_assets, generate_plan, package_delivery
from .voice_script import render_audition_set


def prepare_short(
    topic: str,
    duration: int,
    visual_style: str,
    tone: str,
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
    assets = build_assets(plan, project_dir, style=visual_style)
    auditions = render_audition_set(assets["dialogue"], project_dir / "voice_auditions")
    state = {
        "project_dir": str(project_dir),
        "storyboard": assets["storyboard"],
        "dialogue": assets["dialogue"],
        "output": str(root / f"{safe_stem or 'short'}.mp4"),
    }
    preview = json.dumps({
        "title": plan["title"], "hook": plan["hook"],
        "dialogue": plan["segments"], "story_beats": plan.get("beats", []),
        "visual_style": visual_style,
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
                prepare = gr.Button("1. Create story & voice auditions", variant="primary")
                script = gr.Code(label="Review generated script", language="json")
                auditions = gr.File(label="Listen to speaker/emotion auditions", file_count="multiple")
                approved = gr.Checkbox(label="I listened to the auditions and approve the configured voices")
                render = gr.Button("2. Render approved video")
                gr.Markdown("Requires Ollama llama3.2:3b, FFmpeg, Edge TTS internet access and the first Whisper model download.")
            with gr.Column(scale=3):
                video = gr.Video(label="Final MP4")
                qc = gr.Code(label="Technical quality report", language="json")
        with gr.Row():
            captions = gr.File(label="Captions (SRT)")
            upload_pack = gr.File(label="Upload metadata")
            bundle = gr.File(label="Complete project ZIP")
        prepare.click(
            prepare_short, inputs=[topic, duration, style, tone],
            outputs=[state, script, auditions],
        )
        render.click(
            render_approved_short, inputs=[state, approved],
            outputs=[video, captions, upload_pack, bundle, qc],
        )
    demo.launch(server_name="127.0.0.1", share=False)


if __name__ == "__main__":
    launch()
