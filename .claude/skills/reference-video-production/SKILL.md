---
name: reference-video-production
description: Analyze the 12 documented short-form references and produce original Hindi-first animated Reels/Shorts with a free-first workflow, synchronized audio/captions, and strict QC.
---

# Reference Video Production Skill

Use this skill for reference analysis, style selection, original video creation, render improvement, or maintenance of the AI Video Studio pipeline.

## 1. Load project knowledge
Read `CLAUDE.md`, `docs/REFERENCE_INVENTORY.md`, `docs/reference_analyses/00_SOURCE_INVENTORY.md`, the selected VIDEO analysis, matching style profile, `docs/STYLE_INDEX.md`, `docs/PRODUCTION_WORKFLOW.md`, `docs/QUALITY_CONTROL.md`, and relevant bibles.

## 2. Verify source availability
Check actual files in the current environment. The 12 written visual analyses are present in the repository; raw MP4s are intentionally not committed. Distinguish analysis-document availability from source-video availability. Do not assume old chat attachments are available. If only a contact sheet is available, say so.

Audio evidence is incomplete: all 12 source files have audio streams, but the tracks have not yet been listened to. Do not invent voice, music, SFX, or mix observations. If the user supplies files locally, optionally run `pip install -e ".[audio]"` and `python scripts/transcribe_references.py` for first-pass Hindi/Hinglish transcripts, then manually correct them and listen to the audio for vocal/sound characteristics.

## 3. Analyze references
Record technical metadata, story beats, visual language, characters, environments, animation, camera, typography, editing, and audio. Cite timestamps when full playback permits. Separate observed facts, inference and unknowns. Use `docs/templates/REFERENCE_ANALYSIS_TEMPLATE.md`. Never copy distinctive assets, exact dialogue, logos, or shot sequences.

## 4. Create an original brief
Define audience, platform, duration, aspect ratio, selected style ID, fresh hook, original story, natural spoken Hindi script, timestamped storyboard, character/environment continuity, camera/motion plan, captions, and audio plan. State when a style's evidence is sampled rather than full-timeline.

## 5. Use the implemented toolkit
Install using `docs/SETUP_WINDOWS.md`. Commands:
- `aivs init "topic" --out projects/topic`
- `aivs inspect references/VIDEO_01.mp4`
- `aivs contact-sheet references/VIDEO_01.mp4 --out work/VIDEO_01.jpg`
- `python scripts/inspect_reference_set.py`
- `python scripts/transcribe_references.py` (optional; requires `.[audio]` and model download)
- `aivs validate-story projects/topic/source/storyboard.json`
- `aivs voice "Hindi narration" --out projects/topic/audio/voice.mp3`
- `aivs render ... --audio voice.mp3 --captions narration.srt --music music.mp3`
- `aivs qc final.mp4 --width 1080 --height 1920 --fps 30 --require-audio`

The current renderer supports text, rectangles, ellipses, lines, local image layers, numeric keyframes, SRT caption overlays, optional narration and optional background music mixing. It is not a generative AI video system and does not provide character rigs, advanced compositing, automatic speech alignment, lip-sync, SFX generation, or automatic story/image/video generation.

## 6. Voice-first production gate (critical)
Voice is the emotional lead for narration-led Shorts. Do not treat it as optional or accept a robotic voice merely because a file was generated. Read `docs/VOICE_FIRST_ROADMAP.md` and audition with `docs/VOICE_AUDITION_SCRIPT.md`. Compare candidate Hindi/Hinglish TTS performances on the same script, including neutral, emotional, suspense, energetic and dialogue samples. Human-listen and score pronunciation, naturalness, emotional range, code-switching and consistency. Do not declare a model winner without actual listening tests. Lock approved narration before animation; captions must align to the final audio. A technical MP3 export is not a quality pass.

## 7. Hindi voice and synchronization
Prefer authorized human narration or free Hindi TTS that passes listening checks. Edge TTS requires internet and its availability/terms may change. Do not clone an identifiable person's voice without explicit permission. Listen for pronunciation, stress, pauses, emotion, clipping, noise and intelligibility. Review captions against final audio.

## 8. Motion quality
Use layered assets, articulated movement, parallax, secondary motion and motivated camera movement where tools permit. A camera zoom over a static image is not equivalent to animation. The current renderer has limited image/shape keyframes; do not call its basic demo a polished animated film.

## 9. Quality control
Run `docs/QUALITY_CONTROL.md`. Inspect the final encoded MP4, not just storyboard or frames. Record actual results. Any critical failure means preview, not upload-ready.

## 10. Additional style and backend references\nRead `docs/TOOLKIT_REVIEW_2026-12.md`, `docs/STYLE_CATALOGUE_ADDITIONS.md`, and `docs/PIPELINE_ARCHITECTURE_DECISIONS.md` when planning new production capabilities. STYLE-13 to STYLE-18 are additional selectable art-direction profiles. They are not implemented renderer presets.\n\n- Use the browser/Three.js motion-graphics archive as a design reference for optional graphics overlays and chunked FFmpeg rendering; do not assume it is a full character-animation engine.\n- Treat Blender Story Shorts as a separate optional 3D backend requiring Blender 4.4+, compatible rigged assets and a representative render test.\n- Treat stream-clips and Roblox Story Shorts as separate optional workflows, not dependencies of the core video creator.\n- Do not copy external fonts, models, animation libraries or audio until licence and provenance are verified.\n- Kokoro examples supplied in the archives are configured for English (`en-us`); do not use them for Hindi/Hinglish production without a separate language-quality validation.\n\n## 11. Final response
Report selected style, evidence actually reviewed, tools/cost status, output duration/resolution, QC results and limitations. Never claim a deliverable exists until rendered and verified.
