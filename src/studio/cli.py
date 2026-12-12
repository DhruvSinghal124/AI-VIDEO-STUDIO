"""Command-line interface for AI Video Studio."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .media import make_contact_sheet, probe_media
from .qc import quality_report
from .renderer import render_storyboard
from .storyboard import load_storyboard, validate_storyboard


def _write_json(data: object, path: str | None = None) -> None:
    output = json.dumps(data, ensure_ascii=False, indent=2)
    if path:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(output + "\n", encoding="utf-8")
    print(output)


def main() -> None:
    parser = argparse.ArgumentParser(prog="aivs", description="AI Video Studio local production toolkit")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="Create a new video project folder")
    init.add_argument("topic", help="Topic for the original short")
    init.add_argument("--out", required=True, help="New project directory")

    inspect = sub.add_parser("inspect", help="Inspect media metadata with ffprobe")
    inspect.add_argument("video")
    inspect.add_argument("--out")

    sheet = sub.add_parser("contact-sheet", help="Extract a contact sheet from a reference video")
    sheet.add_argument("video")
    sheet.add_argument("--out", required=True)
    sheet.add_argument("--frames", type=int, default=12)

    validate = sub.add_parser("validate-story", help="Validate a storyboard JSON file")
    validate.add_argument("storyboard")

    render = sub.add_parser("render", help="Render storyboard JSON to MP4")
    render.add_argument("storyboard")
    render.add_argument("--out", required=True)
    render.add_argument("--audio")
    render.add_argument("--font")
    render.add_argument("--captions", help="Optional timed SRT captions")
    render.add_argument("--music", help="Optional background music file (looped and mixed quietly under narration)")

    voice = sub.add_parser("voice", help="Generate optional Hindi TTS audio using Edge TTS")
    voice.add_argument("text", help="Narration text in Hindi or another supported language")
    voice.add_argument("--out", required=True)
    voice.add_argument("--voice", default="hi-IN-SwaraNeural")
    voice.add_argument("--rate", default="+0%")
    voice.add_argument("--pitch", default="+0Hz")

    voice_script = sub.add_parser("voice-script", help="Render multi-speaker Hindi dialogue from JSON")
    voice_script.add_argument("script")
    voice_script.add_argument("--out", required=True)
    voice_script.add_argument("--profiles", default="config/voice_profiles.json")

    audition = sub.add_parser("voice-audition", help="Generate audio audition files for every speaker/emotion")
    audition.add_argument("script")
    audition.add_argument("--out", required=True)
    audition.add_argument("--profiles", default="config/voice_profiles.json")
    audition.add_argument("--render", action="store_true", help="Also synthesize each audition to MP3 (network required)")

    align = sub.add_parser("align-audio", help="Create word-timed SRT captions from narration audio")
    align.add_argument("audio")
    align.add_argument("--out", required=True)
    align.add_argument("--model", default="small", choices=["tiny", "base", "small", "medium"])
    align.add_argument("--language", default="hi", help="Whisper language code; use auto to detect")
    align.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    align.add_argument("--max-words", type=int, default=5)
    align.add_argument("--max-chars", type=int, default=32)

    produce = sub.add_parser(
        "produce",
        help="Generate dialogue, align captions, render a short and run technical QC",
    )
    produce.add_argument("storyboard", help="Prepared storyboard JSON")
    produce.add_argument("dialogue", help="Multi-speaker dialogue JSON")
    produce.add_argument("--out", required=True, help="Final MP4 output path")
    produce.add_argument("--profiles", default="config/voice_profiles.json")
    produce.add_argument("--music", help="Optional background music file")
    produce.add_argument("--font", help="Optional font with Hindi glyph support")
    produce.add_argument("--model", default="small", choices=["tiny", "base", "small", "medium"])
    produce.add_argument("--language", default="hi")
    produce.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    produce.add_argument("--tts-engine", default="edge", choices=["edge", "pocket-hindi"])
    produce.add_argument("--caption-style", choices=[
        "classic_box", "clean", "punch", "word_pop", "neon", "comic", "minimal", "terminal"
    ])

    blender_check = sub.add_parser("blender-check", help="Check optional Blender 4.4+ installation")
    blender_check.add_argument("--executable", help="Explicit Blender binary path")

    blender_render = sub.add_parser("blender-render", help="Render an existing .blend scene to MP4")
    blender_render.add_argument("blend_file")
    blender_render.add_argument("--out", required=True)
    blender_render.add_argument("--executable")
    blender_render.add_argument("--width", type=int, default=720)
    blender_render.add_argument("--height", type=int, default=1280)
    blender_render.add_argument("--fps", type=int, default=24)
    blender_render.add_argument("--engine", choices=["BLENDER_EEVEE_NEXT", "CYCLES"], default="BLENDER_EEVEE_NEXT")
    blender_render.add_argument("--timeout", type=int, default=900)

    sub.add_parser("caption-styles", help="List available caption visual themes")
    sub.add_parser("visual-styles", help="List executable visual presets for topic-generated videos")
    sub.add_parser("studio", help="Launch the optional local web studio interface")

    story_review = sub.add_parser("critique-story", help="Evaluate story structure and coherence with a local LLM")
    story_review.add_argument("plan", help="Topic plan JSON file")
    story_review.add_argument("--model", default="llama3.2:3b")
    story_review.add_argument("--base-url", default="http://127.0.0.1:11434")
    story_review.add_argument("--no-llm", action="store_true", help="Run deterministic structure checks only")

    visual_review = sub.add_parser("critique-video", help="Critique sampled video frames with a local Ollama vision model")
    visual_review.add_argument("video")
    visual_review.add_argument("--output", default="work/visual_critique")
    visual_review.add_argument("--model", default="qwen2.5vl:3b")
    visual_review.add_argument("--base-url", default="http://127.0.0.1:11434")
    visual_review.add_argument("--samples", type=int, default=12)
    visual_review.add_argument("--timeout", type=int, default=600)

    audio_refs = sub.add_parser("analyze-reference-audio", help="Profile audio from VIDEO_01.mp4 ... VIDEO_12.mp4")
    audio_refs.add_argument("--input", default="references")
    audio_refs.add_argument("--output", default="work/reference_audio")
    audio_refs.add_argument("--model", default="small", choices=["tiny", "base", "small", "medium"])
    audio_refs.add_argument("--language", default="hi", help="Whisper language code or auto")
    audio_refs.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    audio_refs.add_argument("--no-transcribe", action="store_true", help="Measure audio without Whisper transcription")
    audio_refs.add_argument("--expected-count", type=int, default=12)

    publish = sub.add_parser("publish", help="Publish a reviewed video to YouTube Shorts or Instagram Reels (dry-run by default)")
    publish.add_argument("--platform", required=True, choices=["youtube", "instagram"])
    publish.add_argument("--video", required=True, help="Final MP4 file")
    publish.add_argument("--metadata", required=True, help="upload_pack.json generated by the Studio")
    publish.add_argument("--confirm-upload", action="store_true", help="Actually upload; without this flag the command only previews")
    publish.add_argument("--privacy", default="unlisted", choices=["private", "unlisted", "public"], help="YouTube privacy setting")
    publish.add_argument("--client-secrets", default="secrets/youtube_client_secrets.json")
    publish.add_argument("--token-file", default="secrets/youtube_token.json")
    publish.add_argument("--public-video-url", help="Public HTTPS hosted MP4 URL required for Instagram Reels")
    publish.add_argument("--ig-user-id", help="Instagram professional account ID")
    publish.add_argument("--access-token-env", default="META_ACCESS_TOKEN", help="Environment variable containing Meta access token")
    publish.add_argument("--api-version", default="v27.0")
    publish.add_argument("--no-share-to-feed", action="store_true")

    hardware = sub.add_parser("hardware-check", help="Report Windows hardware, dependencies and local AI services")
    hardware.add_argument("--out", help="Optional JSON report output path")
    hardware.add_argument("--comfyui-url", default="http://127.0.0.1:8188")

    qc = sub.add_parser("qc", help="Run technical QC on a rendered video")
    qc.add_argument("video")
    qc.add_argument("--width", type=int)
    qc.add_argument("--height", type=int)
    qc.add_argument("--fps", type=int)
    qc.add_argument("--require-audio", action="store_true")
    qc.add_argument("--deep", action="store_true", help="Decode media and inspect black/frozen frames, silence and clipping")
    qc.add_argument("--out")

    auto = sub.add_parser("auto", help="Create a short from a topic using local Ollama + voice/render pipeline")
    auto.add_argument("topic", help="The only required creative input")
    auto.add_argument("--out", required=True, help="Final MP4 path")
    auto.add_argument("--llm-model", default="llama3.2:3b")
    auto.add_argument("--duration", type=int, choices=[30, 45, 60], default=45)
    auto.add_argument("--language", default="Hindi/Hinglish")
    auto.add_argument("--audience", default="18-30")
    auto.add_argument("--style", default="curiosity and suspense", help="Story tone")
    auto.add_argument("--visual-style", default="auto", help="Use auto to select from 24 reference profiles, or choose a renderer preset manually")
    auto.add_argument("--whisper-model", default="small", choices=["tiny", "base", "small", "medium"])
    auto.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    auto.add_argument("--music")
    auto.add_argument("--font")
    auto.add_argument("--profiles", default="config/voice_profiles.json")
    auto.add_argument("--tts-engine", default="edge", choices=["edge", "pocket-hindi"])
    auto.add_argument("--comfyui-url", help="Optional local ComfyUI API URL (e.g. http://127.0.0.1:8188)")
    auto.add_argument("--comfyui-checkpoint", help="Installed ComfyUI checkpoint name (prefer SD 1.5 for 4GB VRAM)")
    auto.add_argument("--story-critic-model", default="llama3.2:3b")
    auto.add_argument("--no-story-critic", action="store_true", help="Skip local LLM story critique")

    args = parser.parse_args()
    if args.command == "init":
        from .project import create_project
        print(create_project(args.topic, args.out))
    elif args.command == "inspect":
        _write_json(probe_media(args.video), args.out)
    elif args.command == "contact-sheet":
        print(make_contact_sheet(args.video, args.out, args.frames))
    elif args.command == "validate-story":
        validate_storyboard(load_storyboard(args.storyboard))
        print("Storyboard valid.")
    elif args.command == "render":
        print(render_storyboard(
            load_storyboard(args.storyboard), args.out, args.audio, args.font,
            args.captions, args.music
        ))
    elif args.command == "voice":
        from .voice import generate_voice
        print(generate_voice(args.text, args.out, args.voice, args.rate, args.pitch))
    elif args.command == "voice-script":
        from .voice_script import render_dialogue
        print(render_dialogue(args.script, args.out, args.profiles))
    elif args.command == "voice-audition":
        from .voice_script import create_audition_scripts, render_audition_set
        scripts = create_audition_scripts(args.script, args.out, args.profiles)
        print(f"Created {len(scripts)} audition scripts in {args.out}")
        if args.render:
            for output in render_audition_set(args.script, args.out, args.profiles):
                print(output)
    elif args.command == "align-audio":
        from .alignment import transcribe_audio_to_srt
        result = transcribe_audio_to_srt(
            args.audio, args.out, model_size=args.model, language=args.language,
            device=args.device, max_words=args.max_words, max_chars=args.max_chars,
        )
        _write_json(result)
    elif args.command == "produce":
        from .pipeline import produce_video
        _write_json(produce_video(
            args.storyboard, args.dialogue, args.out,
            profiles_path=args.profiles, music_path=args.music, font_path=args.font,
            model_size=args.model, language=args.language, device=args.device,
            caption_style=args.caption_style, tts_engine=args.tts_engine,
        ))
    elif args.command == "auto":
        from .pipeline import produce_video
        from .topic import build_assets, generate_plan, package_delivery
        output = Path(args.out)
        project_dir = output.parent / f"{output.stem}_project"
        plan = generate_plan(
            args.topic, model=args.llm_model, language=args.language,
            audience=args.audience, tone=args.style, duration=args.duration,
        )
        from .story_qa import evaluate_story_plan, write_story_report
        story_qa = evaluate_story_plan(
            plan, model=args.story_critic_model, use_llm=not args.no_story_critic,
        )
        visual_style = args.visual_style
        if visual_style == "auto":
            from .style_router import select_reference_style
            selection = select_reference_style(args.topic, plan)
            plan["reference_style_selection"] = selection
            visual_style = selection["renderer_style"]
        assets = build_assets(plan, project_dir, style=visual_style,
                              comfyui_url=args.comfyui_url, comfyui_checkpoint=args.comfyui_checkpoint)
        write_story_report(story_qa, project_dir / "story_qa.json")
        result = produce_video(
            assets["storyboard"], assets["dialogue"], output,
            profiles_path=args.profiles, music_path=args.music, font_path=args.font,
            model_size=args.whisper_model, language="hi", device=args.device,
            tts_engine=args.tts_engine,
        )
        delivery = package_delivery(project_dir, output, result)
        result.update({"project_dir": str(project_dir), "upload_pack": str(project_dir / "upload_pack.json"),
                       "thumbnail_concept": str(project_dir / "thumbnail_concept.jpg"),
                       "story_qa": str(project_dir / "story_qa.json"),
                       "project_bundle": delivery["bundle"], "manifest": delivery["manifest"]})
        _write_json(result)

    elif args.command == "blender-check":
        from .blender import blender_info
        _write_json(blender_info(args.executable))
    elif args.command == "blender-render":
        from .blender import render_blend_file
        _write_json(render_blend_file(
            args.blend_file, args.out, executable=args.executable,
            width=args.width, height=args.height, fps=args.fps,
            engine=args.engine, timeout_seconds=args.timeout,
        ))
    elif args.command == "caption-styles":
        from .caption_styles import CAPTION_STYLES
        _write_json(CAPTION_STYLES)
    elif args.command == "visual-styles":
        from .style_registry import STYLES
        _write_json(STYLES)
    elif args.command == "studio":
        from .webui import launch
        launch()
    elif args.command == "critique-story":
        from .story_qa import evaluate_story_plan
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
        _write_json(evaluate_story_plan(
            plan, model=args.model, base_url=args.base_url, use_llm=not args.no_llm,
        ))
    elif args.command == "critique-video":
        from .visual_critique import critique_video
        _write_json(critique_video(
            args.video, args.output, model=args.model, base_url=args.base_url,
            samples=args.samples, timeout=args.timeout,
        ))
    elif args.command == "analyze-reference-audio":
        from .reference_audio import analyze_reference_audio
        _write_json(analyze_reference_audio(
            args.input, args.output, model_size=args.model, language=args.language,
            transcribe=not args.no_transcribe, expected_count=args.expected_count, device=args.device,
        ))
    elif args.command == "hardware-check":
        from .hardware import collect_hardware_report
        _write_json(collect_hardware_report(comfyui_url=args.comfyui_url), args.out)
    elif args.command == "publish":
        from .publishing import publish_video
        _write_json(publish_video(
            args.video, args.metadata, platform=args.platform,
            confirm_upload=args.confirm_upload, privacy=args.privacy,
            client_secrets=args.client_secrets, token_file=args.token_file,
            public_video_url=args.public_video_url, ig_user_id=args.ig_user_id,
            access_token_env=args.access_token_env, api_version=args.api_version,
            share_to_feed=not args.no_share_to_feed,
        ))
    elif args.command == "qc":
        _write_json(
            quality_report(args.video, args.width, args.height, args.fps, args.require_audio, deep=args.deep),
            args.out,
        )


if __name__ == "__main__":
    main()
