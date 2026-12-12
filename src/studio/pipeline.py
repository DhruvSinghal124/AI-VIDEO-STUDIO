"""End-to-end local production orchestration for prepared storyboards and dialogue."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .alignment import transcribe_audio_to_srt
from .captions import convert_srt_to_vtt
from .lipsync_qa import evaluate_lipsync, write_lipsync_report
from .qc import quality_report
from .renderer import render_storyboard
from .retime import fit_to_narration
from .storyboard import load_storyboard
from .voice_script import render_dialogue


def produce_video(
    storyboard_path: str | Path,
    dialogue_path: str | Path,
    output_path: str | Path,
    *,
    profiles_path: str | Path = "config/voice_profiles.json",
    music_path: str | Path | None = None,
    font_path: str | None = None,
    model_size: str = "small",
    language: str = "hi",
    device: str = "cpu",
    caption_style: str | None = None,
    sound_effects: bool = True,
    tts_engine: str = "edge",
) -> dict[str, Any]:
    """Generate dialogue audio, align captions, render MP4 and write a technical QC report."""
    output = Path(output_path)
    if output.suffix.lower() != ".mp4":
        raise ValueError("Output path must end in .mp4.")
    output.parent.mkdir(parents=True, exist_ok=True)
    storyboard = load_storyboard(storyboard_path)
    if caption_style is not None:
        from .caption_styles import CAPTION_STYLES

        if caption_style not in CAPTION_STYLES:
            raise ValueError(f"Unknown caption style {caption_style!r}.")
        storyboard.setdefault("settings", {})["caption_style"] = caption_style

    effective_caption_style = caption_style or storyboard.get("settings", {}).get("caption_style", "classic_box")
    voice_path = output.with_name(f"{output.stem}.voice.mp3")
    captions_path = output.with_suffix(".srt")
    vtt_path = output.with_suffix(".vtt")
    report_path = output.with_suffix(".qc.json")

    if tts_engine == "edge":
        render_dialogue(dialogue_path, voice_path, profiles_path)
    elif tts_engine == "pocket-hindi":
        from .pocket_voice import render_pocket_dialogue
        render_pocket_dialogue(dialogue_path, voice_path, profiles_path)
    else:
        raise ValueError("tts_engine must be 'edge' or 'pocket-hindi'.")
    dialogue = json.loads(Path(dialogue_path).read_text(encoding="utf-8"))
    dialogue_text = " ".join(str(segment.get("text", "")) for segment in dialogue.get("segments", []))
    from .lipsync import apply_viseme_cues, generate_viseme_cues
    lipsync_path = output.with_suffix(".lipsync.json")
    lipsync_payload = generate_viseme_cues(voice_path, dialogue_text, lipsync_path)
    timings_path = voice_path.with_suffix(".timings.json")
    speaker_timings = (
        json.loads(timings_path.read_text(encoding="utf-8")).get("segments", [])
        if timings_path.is_file() else None
    )
    if speaker_timings:
        fit_to_narration(storyboard, speaker_timings)
    lipsync_count = (
        apply_viseme_cues(storyboard, lipsync_payload, speaker_timings)
        if lipsync_payload else 0
    )
    alignment = transcribe_audio_to_srt(
        voice_path,
        captions_path,
        model_size=model_size,
        language=language,
        device=device,
        max_words=1 if effective_caption_style == "word_pop" else 5,
    )
    lipsync_qa = evaluate_lipsync(
        alignment.get("word_timings", []),
        lipsync_payload,
        dialogue_text,
        speaker_timings=speaker_timings,
    )
    lipsync_qa_path = output.with_suffix(".lipsync_qa.json")
    write_lipsync_report(lipsync_qa, lipsync_qa_path)
    convert_srt_to_vtt(captions_path, vtt_path)
    sfx_path = None
    if sound_effects and storyboard.get("settings", {}).get("sfx_events"):
        from .sfx import render_sfx_bed
        sfx_path = output.with_name(f"{output.stem}.sfx.wav")
        duration = max(float(scene["end"]) for scene in storyboard["scenes"])
        render_sfx_bed(storyboard["settings"]["sfx_events"], sfx_path, duration)
    render_storyboard(
        storyboard,
        output,
        narration=voice_path,
        font_path=font_path,
        captions_path=captions_path,
        music_path=music_path,
        sfx_path=sfx_path,
    )
    settings = storyboard.get("settings", {})
    report = quality_report(
        output,
        expected_width=settings.get("width"),
        expected_height=settings.get("height"),
        expected_fps=settings.get("fps"),
        require_audio=True,
        deep=True,
    )
    result = {
        "video": str(output),
        "voice": str(voice_path),
        "speaker_timings": str(timings_path) if timings_path.is_file() else None,
        "sound_effects": str(sfx_path) if sfx_path else None,
        "lip_sync": {"engine": "rhubarb-phonetic", "cue_count": lipsync_count,
                     "file": str(lipsync_path) if lipsync_payload else None,
                     "available": lipsync_payload is not None,
                     "speaker_timing_count": len(speaker_timings or []),
                     "qa_report": str(lipsync_qa_path)},
        "lip_sync_qa": lipsync_qa,
        "captions": str(captions_path),
        "captions_vtt": str(vtt_path),
        "alignment": alignment,
        "qc_report": str(report_path),
        "technical_pass": report["technical_pass"],
        "qc": report,
    }
    report_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result
