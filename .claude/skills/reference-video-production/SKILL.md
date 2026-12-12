---
name: reference-video-production
description: Analyze short-form video references and produce original Hindi-first animated Reels/Shorts using a documented style bible, free tools, synchronized audio/captions, and a strict QC gate.
---

# Reference Video Production Skill

Use this skill whenever the user asks to analyze reference videos, select a reference style, create a short-form video, improve an existing render, or maintain this pipeline.

## 1. Load project knowledge
Read `CLAUDE.md`, `docs/REFERENCE_INVENTORY.md`, `docs/STYLE_INDEX.md`, `docs/PRODUCTION_WORKFLOW.md`, `docs/QUALITY_CONTROL.md`, and relevant bibles.

## 2. Verify source availability
List files actually available in the current environment. Distinguish source MP4 accessible and inspected, analysis document available, remembered style label only, and inaccessible/missing. Do not infer access from another chat. If an MP4 is available, inspect its full duration, representative frames throughout, dimensions, frame rate, scene changes, and audio track. Listen to audio or run suitable audio analysis before writing voice/music/SFX observations. If audio cannot be inspected, mark it NOT ANALYZED.

## 3. Analyze each reference
Record evidence, timestamps, and confidence for:
- format: duration, resolution, aspect ratio, frame rate
- story: hook, setup, escalation, payoff, CTA
- visual language: medium, line/edge quality, palette, texture, lighting, depth
- characters: shape language, proportions, expressions, consistency
- animation: motion, timing, easing, secondary motion, transitions
- camera: shot scale, angle, movement, composition
- environment: layout, props, continuity
- typography: font character, placement, hierarchy, animation
- voice: language, delivery, pace, emotion, articulation (only if heard)
- sound: music, ambience, SFX, mix (only if heard)
- editing: cut rhythm, transitions, pauses, caption timing
- reusable principles vs. elements that must not be copied

Use `docs/templates/REFERENCE_ANALYSIS_TEMPLATE.md`.

## 4. Build an original creative brief
Decide audience/platform, duration/aspect ratio, selected style ID and evidence-backed rules, original story angle/hook, natural spoken Hindi script, storyboard/timestamps, character/environment continuity, camera/animation plan, sound plan, and captions. Do not reproduce reference scripts, distinctive characters, logos, or shot-for-shot sequences.

## 5. Produce, don't just describe
Use available local/cloud tools only after checking actual availability and cost. Prefer reproducible local open-source workflows. Do not assume a 4 GB GPU can run heavy video diffusion. Separate asset creation, animation/compositing, Hindi TTS/recorded voice, captions, sound mix, and final encoding.

## 6. Hindi voice and synchronization
Prefer natural human-recorded Hindi voice when supplied/authorized, or free Hindi TTS that passes listening checks. Do not clone an identifiable person's voice without explicit permission. Check pronunciation, stress, pauses, emotion, clipping, noise, and intelligibility. Generate captions from final audio timing and review manually. Lip-sync is optional; verify it if included.

## 7. Motion quality
A moving camera over static images is not enough. Use layered assets, articulated motion, parallax, secondary motion, and motivated camera movement. Maintain consistent proportions and screen direction. Avoid abrupt pose jumps and repetitive loops.

## 8. Quality control
Run `docs/QUALITY_CONTROL.md`. Inspect the final encoded MP4, not only source frames. Record actual results. Any critical failure means preview, not upload-ready.

## 9. Final response
Report selected style and rationale, what was actually analyzed, tools and cost status, output file/duration/resolution, QC summary, and limitations. Never claim a deliverable exists until rendered and verified.
