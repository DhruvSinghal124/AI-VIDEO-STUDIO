---
name: reference-video-production
description: Analyze short-form video references and produce original Hindi-first animated Reels/Shorts using a documented style bible, free tools, synchronized audio/captions, and a strict QC gate.
---

# Reference Video Production Skill

Use this skill whenever the user asks to analyze reference videos, select a reference style, create a short-form video, improve an existing render, or maintain this pipeline.

## 1. Load project knowledge
Read `CLAUDE.md`, `docs/REFERENCE_INVENTORY.md`, `docs/reference_analyses/00_SOURCE_INVENTORY.md`, `docs/STYLE_INDEX.md`, `docs/PRODUCTION_WORKFLOW.md`, `docs/QUALITY_CONTROL.md`, and relevant files under `docs/reference_analyses/`, `docs/styles/`, and `docs/bibles/`.

## 2. Verify source availability
List files actually available in the current environment. Distinguish source MP4 accessible and inspected, analysis document available, remembered style label only, and inaccessible/missing. Do not infer access from another chat. If an MP4 is available, inspect its full duration, representative frames throughout, dimensions, frame rate, scene changes, and audio track. Listen to audio before writing voice/music/SFX observations. If audio cannot be inspected, mark it NOT ANALYZED.

## 3. Analyze references
Record evidence and timestamps for format, story beats, visual medium, palette, materials, lighting, depth, characters, animation, camera, environment, typography, voice, sound, and editing. Separate observations, inference, and unknowns. Use `docs/templates/REFERENCE_ANALYSIS_TEMPLATE.md`. Do not copy distinctive assets, exact dialogue, logos, or shot sequences.

## 4. Create an original brief
Choose audience/platform/duration/aspect ratio/style ID. Create a fresh hook, story arc, natural spoken Hindi script, storyboard, character/environment continuity sheets, camera/motion plan, captions, and audio plan. If the style profile is provisional, disclose it.

## 5. Use the implemented local toolkit
Install according to `docs/SETUP_WINDOWS.md`. Useful commands:
- `aivs init "topic" --out projects/topic`
- `aivs inspect references/VIDEO_01.mp4`
- `aivs contact-sheet references/VIDEO_01.mp4 --out work/VIDEO_01.jpg`
- `python scripts/inspect_reference_set.py`
- `aivs validate-story projects/topic/source/storyboard.json`
- `aivs voice "Hindi narration" --out projects/topic/audio/voice.mp3`
- `aivs render ... --audio voice.mp3 --captions narration.srt --music music.mp3`
- `aivs qc final.mp4 --width 1080 --height 1920 --fps 30 --require-audio`

The renderer currently supports basic 2D shapes/text, numeric keyframes, SRT caption overlays, narration, and optional background music. It is not a generative AI video system. Do not promise image layers, rigs, lip-sync, automatic alignment, or generative video unless those modules are separately implemented and tested.

## 6. Hindi voice and synchronization
Prefer natural human-recorded Hindi voice when supplied/authorized, or free Hindi TTS that passes listening checks. The current Edge TTS adapter requires network access and its availability/terms may change. Do not clone an identifiable person's voice without explicit permission. Listen for pronunciation, stress, pauses, emotion, clipping, noise, and intelligibility. Captions must be reviewed against the final audio; script-based estimates are not enough.

## 7. Motion quality
A moving camera over static images is not enough. Use layered assets, articulated motion, parallax, secondary motion, and motivated camera movement when available. The current renderer itself only supports primitives/text and simple keyframes; disclose that limitation and do not call its demo output a polished animated film.

## 8. Quality control
Run `docs/QUALITY_CONTROL.md`. Inspect the final encoded MP4, not only source frames. Record actual results. Any critical failure means preview, not upload-ready.

## 9. Final response
Report selected style and rationale, what was actually analyzed, tools and cost status, output file/duration/resolution, QC summary, and limitations. Never claim a deliverable exists until rendered and verified.
