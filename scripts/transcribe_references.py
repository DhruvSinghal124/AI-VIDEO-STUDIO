"""Transcribe Hindi/Hinglish reference audio locally with faster-whisper.

Install optional dependency: pip install -e ".[audio]"
The first run downloads the selected model. CPU int8 is the safe default for laptops.
"""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from studio.media import require_tool


def stamp(seconds: float) -> str:
    millis = max(0, round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="references")
    parser.add_argument("--output", default="work/transcripts")
    parser.add_argument("--model", default="small", choices=["tiny", "base", "small", "medium"])
    parser.add_argument("--language", default="hi", help="Whisper language code; use auto to detect")
    args = parser.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise SystemExit('Install with: pip install -e ".[audio]"') from exc

    ffmpeg = require_tool("ffmpeg")
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    input_dir, output_dir = Path(args.input), Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    for index in range(1, 13):
        source = input_dir / f"VIDEO_{index:02d}.mp4"
        if not source.is_file():
            print(f"[MISSING] {source}")
            continue
        with tempfile.TemporaryDirectory(prefix="aivs-audio-") as temp:
            wav = Path(temp) / "audio.wav"
            command = [
                ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(source), "-vn", "-ac", "1", "-ar", "16000", str(wav),
            ]
            subprocess.run(command, check=True)
            lang = None if args.language.lower() == "auto" else args.language
            segments, info = model.transcribe(
                str(wav), language=lang, vad_filter=True, beam_size=5
            )
            collected = list(segments)

        stem = f"VIDEO_{index:02d}"
        transcript = output_dir / f"{stem}.txt"
        subtitles = output_dir / f"{stem}.srt"
        lines = [
            f"# {stem} transcript",
            f"Detected language: {info.language} (probability {info.language_probability:.2f})",
            "Machine transcript — manually correct names, Hindi matras, and punctuation.",
            "",
        ]
        srt = []
        for number, segment in enumerate(collected, start=1):
            text = segment.text.strip()
            lines.append(f"[{segment.start:.2f}s–{segment.end:.2f}s] {text}")
            srt.extend([
                str(number),
                f"{stamp(segment.start)} --> {stamp(segment.end)}",
                text,
                "",
            ])
        transcript.write_text("\n".join(lines) + "\n", encoding="utf-8")
        subtitles.write_text("\n".join(srt), encoding="utf-8")
        print(f"[OK] {stem}: {len(collected)} segments -> {transcript}")


if __name__ == "__main__":
    main()
