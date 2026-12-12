# AI-VIDEO-STUDIO

A local-first, reference-guided toolkit for creating original Hindi-first animated short videos.

## Vision
Turn a topic into an original, polished vertical short: clear story, consistent visual language, continuous motion, natural Hindi narration, synchronized captions, intentional audio, and a verified MP4. Reference videos teach high-level production principles; they are not copied shot-for-shot.

## Quick start (Windows 11)
See [Windows setup](docs/SETUP_WINDOWS.md).

```powershell
git clone https://github.com/DhruvSinghal124/AI-VIDEO-STUDIO.git
cd AI-VIDEO-STUDIO
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,voice]"
aivs --help
```

FFmpeg and FFprobe must be installed and available on PATH.

## Create a project
```powershell
aivs init "A story about courage" --out projects/courage
```

This creates project metadata, a starter storyboard, script placeholder, captions folder, render folder, and QC report.

## Inspect reference videos
Keep source MP4s in the private, gitignored `references/` folder. Name them `VIDEO_01.mp4` through `VIDEO_12.mp4`.

```powershell
python scripts/inspect_reference_set.py --input references --output work/reference_intake --frames 16
```

The script creates metadata and contact sheets. It does **not** listen to audio or complete human visual analysis. Complete each reference profile using [the analysis template](docs/templates/REFERENCE_ANALYSIS_TEMPLATE.md). See [reference inventory](docs/REFERENCE_INVENTORY.md) and [12 style profiles](docs/styles/).

## Render a sample
```powershell
aivs validate-story examples/storyboard_demo.json
aivs render examples/storyboard_demo.json --out outputs/demo.mp4
aivs inspect outputs/demo.mp4
aivs qc outputs/demo.mp4 --width 720 --height 1280 --fps 24
```

With narration, captions, and optional background music:
```powershell
aivs voice "नमस्ते, आज हम एक छोटी कहानी सुनेंगे।" --out outputs/narration.mp3 --voice hi-IN-SwaraNeural
aivs render projects/courage/source/storyboard.json --out outputs/courage.mp4 --audio outputs/narration.mp3 --captions projects/courage/captions/narration.srt --music assets/original_music.mp3
aivs qc outputs/courage.mp4 --width 1080 --height 1920 --fps 30 --require-audio
```

The optional Edge TTS adapter requires network access and may change availability. Always listen to the resulting voice; a generated file is not automatically natural or upload-ready.

## What is implemented
- FFprobe-based video metadata inspection.
- FFmpeg contact-sheet extraction at evenly spaced timestamps.
- Batch intake report for 12 reference slots.
- JSON storyboard validation with timing, overlap, and gap checks.
- Pillow-based 2D renderer for text, rectangles, ellipses, lines, and image layers with fit/opacity/rotation.
- Numeric keyframe interpolation with linear/ease-in/ease-out/ease-in-out easing.
- Optional SRT caption overlay.
- Optional Hindi Edge TTS adapter.
- Optional narration + background music mix.
- Technical QC for file, video stream, resolution, frame rate, duration, portrait aspect, and required audio.
- Per-video project scaffolding.
- Pytest suite and GitHub Actions CI.

## Honest capability boundary
This repository is a working **starter production toolkit**, not a one-click generative film studio yet. The current renderer does not generate AI images/video and does not yet support imported image layers, character rigging, advanced compositing, automatic speech recognition/alignment, word-level captions, lip-sync, sound-effect generation, or automatic story generation. Technical QC cannot judge whether animation feels smooth, Hindi voice sounds natural, or captions match every spoken word; those need human review. These are explicit future modules, not features to assume.

## Reference set status
Twelve style slots are documented. The eight earlier style labels are preserved as provisional labels; their source MP4s and detailed prior analysis files were not in the initially empty repository. Styles 09–12 await inspection of the four additional videos. The inventory never pretends that a filename or remembered label proves source access or audio analysis.

## Project map
- `CLAUDE.md` — Claude Code operating instructions.
- `.claude/skills/reference-video-production/SKILL.md` — reusable production skill.
- `src/studio/` — Python production toolkit.
- `scripts/` — batch utilities.
- `config/` — default render configuration.
- `examples/` — sample storyboard and captions.
- `docs/` — architecture, setup, workflow, style bibles, privacy, QC.
- `docs/styles/` — STYLE-01 through STYLE-12 profile files.
- `prompts/` — reusable analysis, creative brief, and QC prompts.
- `schemas/` — storyboard JSON schema.
- `LICENSE`, `CONTRIBUTING.md`, `CHANGELOG.md` — project governance.
- `tests/` — automated tests.
- `references/` and `outputs/` — private local media; ignored by Git.

## Privacy and rights
Never commit credentials, private source media, or assets without rights. See [Security and Privacy](docs/SECURITY_AND_PRIVACY.md).

## Quality gate
A successful export is not upload-ready by itself. Apply [the QC checklist](docs/QUALITY_CONTROL.md) to the final encoded MP4 and mark any untested dimension honestly.
