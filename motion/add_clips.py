"""Drop your own footage into a rendered scene's clip slots.

    python motion/add_clips.py video.mp4 clips_folder --out final.mp4

`video.mp4.timings.json` (written by render.py) says when each named slot is on screen.
Put `<slot>.mp4` files in the folder; missing slots keep their graphic. Clip audio is
not used. Only add footage you have the right to publish.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("video")
    parser.add_argument("clips")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    spans: list[list] = []
    for line in json.loads(Path(f"{args.video}.timings.json").read_text(encoding="utf-8")):
        name = line.get("clip")
        if not name:
            continue
        if spans and spans[-1][0] == name and abs(spans[-1][2] - line["start"]) < 0.01:
            spans[-1][2] = line["end"]
        else:
            spans.append([name, line["start"], line["end"]])

    inputs, filters, last, used = ["-i", args.video], [], "0:v", []
    for name, start, end in spans:
        clip = Path(args.clips) / f"{name}.mp4"
        if not clip.exists():
            continue
        index = len(used) + 1
        inputs += ["-stream_loop", "-1", "-t", f"{end - start:.3f}", "-i", str(clip)]
        filters.append(
            f"[{index}:v]scale=1080:920:force_original_aspect_ratio=increase,crop=1080:920,"
            f"fps=30,setpts=PTS-STARTPTS+{start:.3f}/TB[c{index}];"
            f"[{last}][c{index}]overlay=0:580:eof_action=pass:"
            f"enable='between(t,{start:.3f},{end:.3f})'[v{index}]"
        )
        last = f"v{index}"
        used.append(name)
    if not used:
        raise SystemExit(f"No matching clips. Expected: {sorted({s[0] + '.mp4' for s in spans})}")
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
         "-filter_complex", ";".join(filters), "-map", f"[{last}]", "-map", "0:a",
         "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "copy",
         "-movflags", "+faststart", args.out],
        check=True,
    )
    print(f"Wrote {args.out} with clips: {', '.join(used)}")


if __name__ == "__main__":
    main()
