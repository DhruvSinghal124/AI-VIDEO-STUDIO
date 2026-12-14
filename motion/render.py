"""Render a motion scene to a 9:16 MP4 with Chromium (frames) and FFmpeg (encode + mix).

    python motion/render.py chawl --out outputs/chawl.mp4
    python motion/render.py chawl --voice voice.mp3 --timings timings.json --out outputs/chawl.mp4

timings.json is a list of [start, end] seconds, one pair per caption line.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
import tempfile
from pathlib import Path

from music import write_music
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FPS = 30


def probe_duration(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def build_timeline(lines: list[dict], voice: str | None, timings: str | None) -> list[dict]:
    """Give every caption line a start and end. Narration, when present, sets the pace."""
    if timings:
        pairs = json.loads(Path(timings).read_text(encoding="utf-8"))
        if len(pairs) != len(lines):
            raise ValueError(f"Expected {len(lines)} timing pairs, got {len(pairs)}.")
        return [{**line, "start": a, "end": b} for line, (a, b) in zip(lines, pairs)]
    scale = 1.0
    if voice:
        scale = probe_duration(voice) / sum(line["dur"] for line in lines)
        print("No --timings given: captions are spread over the voice by estimate. Check sync.")
    clock, timed = 0.0, []
    for line in lines:
        timed.append({**line, "start": clock, "end": clock + line["dur"] * scale})
        clock += line["dur"] * scale
    return timed


def speech_intervals(path: str) -> list[tuple[float, float]]:
    """Return the spoken stretches of an audio file (everything that is not a pause)."""
    log = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-38dB:d=0.3",
         "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    ).stderr
    starts = [float(v) for v in re.findall(r"silence_start: (-?[\d.]+)", log)]
    ends = [float(v) for v in re.findall(r"silence_end: ([\d.]+)", log)]
    edges = [0.0, *[v for pair in zip(starts, ends) for v in pair], probe_duration(path)]
    return [(a, b) for a, b in zip(edges[::2], edges[1::2]) if b - a > 0.05]


def mix_command(music: Path, voice: str | None, bed: float = 0.4) -> tuple[list[str], str]:
    if not voice:
        return ["-i", str(music)], "[1:a]loudnorm=I=-14:TP=-1.5[a]"
    return (
        ["-i", voice, "-i", str(music)],
        "[1:a]loudnorm=I=-14:TP=-1.5,apad,asplit=2[v][key];"
        f"[2:a]volume={bed}[m];[m][key]sidechaincompress=threshold=0.03:ratio=6[duck];"
        "[v][duck]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("scene")
    parser.add_argument("--out", required=True)
    parser.add_argument("--voice", help="Narration audio file")
    parser.add_argument("--timings", help="JSON list of [start, end] per caption line")
    parser.add_argument("--tts", help="Offline voice: hm_omega, hm_psi, hf_alpha or hf_beta")
    parser.add_argument("--tts-model", help="Extracted kokoro-multi-lang-v1_0 folder")
    args = parser.parse_args()
    if args.tts and (args.voice or args.timings or not args.tts_model):
        parser.error("--tts needs --tts-model and cannot be combined with --voice/--timings")

    font_css = "".join(
        "@font-face{font-family:Story;src:url(data:font/woff2;base64,"
        + base64.b64encode((HERE / "fonts" / f"tiro-devanagari-hindi-{subset}-400-normal.woff2")
                           .read_bytes()).decode()
        + f") format('woff2');unicode-range:{ranges}}}"
        for subset, ranges in (("devanagari", "U+0900-097F,U+200C-200D,U+25CC"),
                               ("latin", "U+0000-00FF,U+2000-206F"))
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p, tempfile.TemporaryDirectory() as temp:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content(f"<style>{font_css}body{{margin:0}}</style>"
                         "<canvas id=c width=1080 height=1920></canvas>")
        page.add_script_tag(path=str(HERE / "engine.js"))
        page.add_script_tag(path=str(HERE / "scenes" / f"{args.scene}.js"))
        page.evaluate("document.fonts.load('64px Story', 'कैसे हो a')")
        if errors:
            raise RuntimeError("\n".join(errors))
        scene_lines = page.evaluate("SCENE.lines")
        if args.tts:
            from tts import narrate

            args.voice = str(Path(temp) / "voice.wav")
            args.timings = str(Path(temp) / "timings.json")
            horror = page.evaluate("SCENE.mood === 'horror'")
            pairs = narrate([line["text"] for line in scene_lines], args.tts_model,
                            args.tts, args.voice, options=scene_lines,
                            **({"speed": 1.22, "pause": 0.14} if horror else {}),
                            **(page.evaluate("SCENE.tts || {}")))
            Path(args.timings).write_text(json.dumps(pairs), encoding="utf-8")
        lines = build_timeline(scene_lines, args.voice, args.timings)
        if args.voice:
            spoken = speech_intervals(args.voice)
            for line in lines:
                line["talk"] = [[max(a, line["start"]), min(b, line["end"])] for a, b in spoken
                                if min(b, line["end"]) - max(a, line["start"]) > 0.05]
        page.evaluate("lines => { SCENE.lines = lines; }", lines)
        duration = lines[-1]["end"]
        if args.voice:
            duration = max(duration, probe_duration(args.voice) + 0.8)

        music = Path(temp) / "music.wav"
        if page.evaluate("SCENE.mood === 'sports'"):
            from sports_audio import write_bed

            write_bed(music, lines, duration)
            inputs, graph = mix_command(music, args.voice, bed=0.6)
        elif page.evaluate("SCENE.mood === 'horror'"):
            from horror_audio import write_bed

            write_bed(music, lines, duration)
            inputs, graph = mix_command(music, args.voice, bed=0.85)
        else:
            write_music(music, duration, [line["start"] for line in lines])
            inputs, graph = mix_command(music, args.voice)
        encoder = subprocess.Popen(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-f", "image2pipe", "-framerate", str(FPS), "-i", "-", *inputs,
             "-filter_complex", graph, "-map", "0:v", "-map", "[a]",
             "-t", f"{duration:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
             "-movflags", "+faststart", str(out)],
            stdin=subprocess.PIPE,
        )
        for frame in range(int(duration * FPS)):
            data = page.evaluate(
                "t => { SCENE.draw(document.getElementById('c').getContext('2d'), t);"
                " return document.getElementById('c').toDataURL('image/jpeg', 0.92); }",
                frame / FPS,
            )
            encoder.stdin.write(base64.b64decode(data.split(",", 1)[1]))
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg encoding failed.")
        browser.close()
    Path(f"{out}.timings.json").write_text(json.dumps(lines, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out} ({duration:.1f}s)")


if __name__ == "__main__":
    main()
