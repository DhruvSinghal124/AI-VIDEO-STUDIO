# Uploaded Toolkit Review — 2026-12

This review covers the user-supplied archives: ai-video-editor, faceless-shorts, stream-clips, blender-story-shorts, roblox-story-shorts, six mythology style skills, and the pasted 62-style catalogue. It separates reusable engineering ideas from claims that still need local validation.

## Executive decision

| Source | Reusable value | Decision |
|---|---|---|
| ai-video-editor | Browser/Three.js-style motion graphics over footage, FFmpeg chunk rendering, still/contact-sheet review, 7 code-driven styles, Devanagari caption font routing, local Whisper transcription | Adopt design patterns and style profiles. Do not transplant wholesale: it is primarily a talking-head editor, not a full character-animation generator. |
| blender-story-shorts | Headless Blender production, deterministic time-based shot scripting, reusable scene kit, humanoid rig detection/retargeting, 43-clip CC0 animation library, still checks, audio finish stage | Best future route for real 3D character animation. Keep as an optional Blender backend, not a dependency of the lightweight default renderer. Validate Blender 4.4+ and model/rig compatibility first. |
| faceless-shorts | Modular story production, reusable style examples, line-level voice generation and timing, production scripts | Adopt story/shot workflow and modular style idea. Inspect each style's renderer before integration. |
| stream-clips | Long-video audio-only scan, local Whisper word timestamps, per-second loudness, optional chat-reaction signals, AI highlight ranking, word-boundary snapping | Optional future repurposing module. Not part of the core original-video creator. Only clip content the user owns or is allowed to reuse. |
| roblox-story-shorts | Deterministic time-based cinematics, scene/cast planning, practical Studio gotchas | Do not merge into core. Roblox Studio MCP + OBS workflow is a separate product target and requires manual recording. |
| six mythology skills | Specific art direction, character continuity, shot grammar, Hindi caption constraints, story/voice timeline, audio direction, rejection checks | Adopt as six selectable style profiles. Their production instructions are guidance, not proof that a given renderer can achieve the look. |
| pasted 62-style catalogue | Broad inspiration for 2D, 3D, data, typography, shorts, overlays and character-story treatments | Use as a style inspiration index only. The pasted descriptions are not complete implementation prompts or executable templates. |

## Important voice finding

The Kokoro examples in the supplied Blender and Roblox packages call the model with `lang="en-us"`; their Whisper alignment examples also default to English. They are not validated Hindi/Hinglish voice engines. Do not use those scripts as evidence of natural Hindi narration or silently make them the default Hindi provider.

The Kokoro package may still be auditioned for English, but a Hindi/Hinglish provider must pass a controlled listening test. Current repo voice provider remains modular; retain Edge TTS as an online baseline, and evaluate Hindi-capable local candidates separately. No candidate is approved until a human listens to the full audition set.

## What is technically worth adopting

### From ai-video-editor
- Render graphics in chunks and stream frames into FFmpeg rather than keeping an entire video in RAM.
- Generate contact sheets/stills before full render; inspect actual frames and repair layout.
- Separate transcript, edit decisions, graphics story and final render so changing one stage does not redo all stages.
- Use word timestamps and an editable transcript for captions.
- Select Devanagari-capable fonts based on script detection; do not uppercase or distort Hindi.
- Keep motion graphics style-specific rather than one generic overlay treatment.

### From Blender Story Shorts
- Make shot motion deterministic from absolute time so shots can be previewed/re-rendered independently.
- Keep character animation, root movement, camera, particles, captions and final audio mix as separate concerns.
- Retarget known animation libraries only after skeleton compatibility checks.
- Measure physical contacts (seat/hand/ground) instead of guessing offsets.
- Render representative stills for each narration beat before the full render.
- Preserve voiceover as the timing master and use a time-aligned word/line map.

### From Stream Clips
- Cache transcription in fixed time blocks to make interrupted jobs resumable.
- Combine transcript semantics with loudness and optional audience-reaction signals; loudness alone is not proof of a good moment.
- Snap AI-selected clip boundaries to actual word boundaries.
- Keep creator permission/copyright review as a publishing gate.

## What must not be copied blindly

- Kokoro English language configuration into Hindi/Hinglish voice generation.
- ForgeGUI paid generation routes, API keys, OAuth, Roblox or other external account operations.
- Roblox asset insertion instructions: free Creator Store models may contain executable scripts; the Roblox skill itself warns to remove untrusted scripts.
- Any external binary fonts, models, animation libraries or bundled assets before verifying their licence and provenance.
- Claims such as “fully automatic”, “free”, “production ready”, “60 fps” or “natural voice” without running the actual pipeline on this user's machine and auditioning the output.

## Hardware-aware architecture decision

Keep the current Python/FFmpeg renderer as the low-friction default. Add a separately installed Blender backend for users who have Blender 4.4+ and compatible rigged character assets. The user's RTX 3050 Laptop GPU has 4 GB VRAM, so Blender Eevee/CPU fallback and low-resolution test renders should be evaluated before promising heavy Cycles renders or large generative video models.

## Integration status

- The six mythology visual profiles are being added under `docs/styles/`.
- The style catalogue and production gate are documentation-level integration; they do not imply that all six styles are already implemented in the Python renderer.
- No external project code or binary assets are vendored by this review.
- Next engineering milestones: voice audition quality gate, word/phrase alignment, optional Blender backend interface, and renderer support for layered assets/character rigs.
