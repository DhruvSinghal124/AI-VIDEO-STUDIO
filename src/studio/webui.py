"""Optional local Gradio interface for topic-to-short production."""
from __future__ import annotations

import json
from pathlib import Path

from .pipeline import produce_video
from .style_registry import STYLES
from .topic import build_assets, generate_plan, package_delivery


def generate_short(
    topic: str,
    duration: int,
    visual_style: str,
    tone: str,
    output_root: str = "outputs",
) -> tuple[str, str, str, str, str]:
    """Generate a short and return paths for the video and its companion deliverables."""
    if not topic or not topic.strip():
        raise ValueError("Enter a topic before generating.")
    root = Path(output_root)
    root.mkdir(parents=True, exist_ok=True)
    safe_stem = "".join(char.lower() if char.isalnum() else "-" for char in topic[:42]).strip("-")
    project_dir = root / (safe_stem or "short")
    output = root / f"{safe_stem or 'short'}.mp4"
    plan = generate_plan(topic.strip(), duration=int(duration), tone=tone)
    assets = build_assets(plan, project_dir, style=visual_style)
    result = produce_video(
        assets["storyboard"], assets["dialogue"], output,
        model_size="tiny", language="hi", device="cpu",
    )
    delivery = package_delivery(project_dir, output, result)
    return (
        str(output),
        result["captions"],
        str(project_dir / "upload_pack.json"),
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
        with gr.Row():
            with gr.Column(scale=2):
                topic = gr.Textbox(label="Video topic", placeholder="A strange mystery in an Indian hostel", lines=2)
                duration = gr.Radio([30, 45, 60], value=45, label="Target duration (seconds)")
                style = gr.Dropdown(choices=list(STYLES), value="suspense", label="Visual style")
                tone = gr.Dropdown(
                    ["curiosity and suspense", "emotional", "comedy", "motivational", "educational"],
                    value="curiosity and suspense", label="Story tone",
                )
                generate = gr.Button("Generate short", variant="primary")
                gr.Markdown("Generation needs Ollama with llama3.2:3b, FFmpeg, Edge TTS internet access and the first Whisper model download.")
            with gr.Column(scale=3):
                video = gr.Video(label="Final MP4")
                qc = gr.Code(label="Technical quality report", language="json")
        with gr.Row():
            captions = gr.File(label="Captions (SRT)")
            upload_pack = gr.File(label="Upload metadata")
            bundle = gr.File(label="Complete project ZIP")
        generate.click(
            generate_short,
            inputs=[topic, duration, style, tone],
            outputs=[video, captions, upload_pack, bundle, qc],
        )
    demo.launch(server_name="127.0.0.1", share=False)


if __name__ == "__main__":
    launch()
