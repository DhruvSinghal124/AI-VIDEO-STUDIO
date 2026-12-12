# Production Studio roadmap

This is the implementation contract for turning the current deterministic renderer into a Hindi-first short-video production studio. A feature is only marked implemented when its executable path, tests, and an example are present. A prompt or style description alone is not an implementation.

## Product workflow target

1. Topic and brief intake: audience, platform, duration, language, tone, format, style and content restrictions.
2. Story development: hook, beat sheet, narration/dialogue, shot list and continuity facts. Keep story generation provider-pluggable; local/offline mode must remain available.
3. Voice production: narrator and named character tracks, voice auditions, pronunciation dictionary, emotion/performance direction, retakes and human approval.
4. Asset production: character sheets, expressions, poses, backgrounds, props, transparent layers and asset provenance/licence records.
5. Animation: reusable 2D puppet rigs with parent-child joints and IK; optional Three.js 2.5D scenes; optional Blender 3D scenes and retargeted motion.
6. Audio: voice cleanup, loudness, ducking, ambience, SFX, music stems, fades and final mix.
7. Captions: transcript correction, word timestamps, multiple visual themes, safe areas, Hindi font validation, line breaking and platform-specific exports.
8. Editing: shot timing, transitions, camera moves, overlays, reframing and vertical/square/landscape variants.
9. QC: technical file checks plus scene/asset/caption/audio review reports and a human approval gate.
10. Delivery: MP4, SRT/VTT, thumbnail, title/description/hashtags, project bundle and reproducibility manifest.

## Executable features in this branch

- Existing Pillow/FFmpeg 2D renderer with numeric keyframes and transparent image layers.
- Pivot-based rotation and parent-child transform propagation for hierarchical cut-out image parts.
- Hindi/Hinglish SRT generation using faster-whisper decoder timestamps (review required).
- Eight caption themes with configurable position and safe margin.
- One-command voice -> word-timed captions -> MP4 render -> technical QC orchestration.
- Multi-speaker Edge TTS dialogue scripts and audition generation (network required; voice acting quality not verified).
- Voice loudness normalization, sidechain music ducking and peak limiting.
- `aivs produce` orchestration: render dialogue -> create timed SRT -> render MP4 -> write technical QC JSON.
- Storyboard validation, Ruff/pytest and FFmpeg CI smoke tests.

## Backend lanes and acceptance criteria

### 2D character system
- Rig manifest: named parts, parent, pivot, rest transform, draw order, optional masks.
- Parent-child transform propagation, interpolation, easing, squash/stretch and reusable action clips.
- Expression atlas and mouth viseme atlas; manual mouth cue support first, audio-driven viseme selection after alignment.
- Acceptance: sample character can walk, turn, gesture, blink and speak without limb separation or joint drift across a 30-second portrait render.

### Blender backend (optional)
- **Adapter available:** detect Blender 4.4+, render an existing `.blend` file headlessly, configure portrait dimensions/FPS, select Eevee Next or CPU Cycles, enforce a timeout and save a log.
- Remaining backend work: scene templates, asset import/retargeting, camera/light setup, project-to-Blender scene generation and verified low-memory presets.
- Use the supplied Blender story-shorts kit as a reference implementation, not an unreviewed wholesale copy. Preserve upstream notices and CC0 attribution for any imported Quaternius assets.
- Scene templates, camera, lights, asset linking, animation clips and render settings must be isolated from the Pillow backend.
- Acceptance: render one low-poly/rigged 10-second portrait scene on CPU and test a low-memory render profile before enabling GPU use.

### Three.js backend (optional)
- Browser renderer in an isolated project/worker, deterministic timeline, fixed FPS capture and reproducible asset manifest.
- Do not load untrusted external scripts from Creator Store assets.
- Acceptance: render a 10-second scene at exact frame count and compare deterministic frame hashes within a defined tolerance.

### Style catalogue
- Keep one canonical registry with ID, name, backend, capabilities, asset requirements, caption/audio defaults and renderability.
- Mark a style renderable only when its backend has a tested example. A 3D reference style cannot be labelled executable merely because a written style guide exists.
- Add preview renders and style-specific tests for every renderable entry.

### Visual/audio QC
- Technical checks remain deterministic and automated.
- Add scene contact sheets, black-frame/freeze detection, safe-area checks, caption coverage, silence/clipping/loudness reports and missing-asset detection.
- AI-based critique must be advisory and must never silently approve rights, factual accuracy or voice consent.

## Engineering guardrails

- Free-first, local-first defaults. No paid API or hosted generation service without explicit user approval.
- RTX 3050 4 GB profile: CPU fallback, low VRAM defaults, short preview renders, optional 720x1280 drafts and explicit model download sizes.
- No voice cloning unless the speaker has explicitly authorized it.
- Keep user-provided reference footage private and out of Git.
- Every backend is optional; failure to install Blender/Three.js/ASR must not break basic storyboard validation or 2D rendering.
- Each feature lands in a focused PR with unit tests, CLI help, example project and a real render smoke test where practical.

## Next engineering order

1. Consolidate PR #1 and PR #2 into main.
2. Complete one-command pipeline and caption themes; test on a real Hindi narration.
3. Implement parent-child 2D rig manifests and mouth/face replacement cues.
4. Add project manifest, asset library and reusable character/style registry.
5. Integrate Blender as an optional backend, then Three.js.
6. Add automatic script/shot generation through an explicitly configured local or user-approved model provider.
7. Add visual/audio QC and packaging/export variants.
