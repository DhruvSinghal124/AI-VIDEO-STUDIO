# Pipeline Architecture Decisions from Uploaded Toolkits

## 1. Voice remains the master timeline

1. Write/approve the spoken script.
2. Generate candidate voice performances.
3. Human audition and approve the complete voice track.
4. Generate line and word timestamps from the final audio.
5. Create captions and shot timing from those timestamps.
6. Animate characters, camera and environment to the approved voice.
7. Mix music/SFX under narration and verify the final MP4.

Never synthesize English-only Kokoro examples and label them Hindi. Never use proportional word timings as if they were measured alignment; label them fallback estimates.

## 2. Add a time-based shot interface

A future backend should evaluate each shot at absolute project time `t`, not rely on previous-frame state. This makes previews deterministic, allows individual shot re-renders and reduces full-render iteration cost.

A shot should expose:
- start/end time
- character pose/action tracks
- root/location track
- camera track
- environment/particle tracks
- caption/audio cue references
- declared assets and dependencies

## 3. Separate render backends

- **Current Python/FFmpeg renderer:** lightweight default and technical finishing.
- **Browser/Three.js graphics backend:** optional motion graphics, code-drawn 2D/3D explainer scenes and compositing over footage.
- **Blender backend:** optional true 3D character/prop animation, rig retargeting, camera, lighting and particle work. Require Blender 4.4+ and validated assets.
- **Sprite/2D rig backend:** future option for cutout, chibi and pixel-art styles.

A backend is only "implemented" after a smoke test produces and validates an actual sample output on the target machine.

## 4. Render validation

Before full production, render a 4–6 second representative shot and inspect:
- character identity and anatomy
- real character action (not only camera zoom)
- frame composition and caption-safe area
- Devanagari shaping and spelling
- voice timing and pauses
- music/SFX relative to voice
- continuity at shot boundaries

Generate contact sheets from first/middle/last frames of shots. A contact sheet helps inspect appearance but does not replace normal-speed video review with sound.

## 5. Asset safety and rights

- Treat downloaded project archives and third-party scripts as untrusted until inspected.
- Do not execute scripts found inside free asset packs without review.
- Verify font, model, animation and audio licences before bundling or publishing.
- Keep user-owned reference MP4s local and gitignored.
- Do not copy paid Forge/ElevenLabs flows into the default free pipeline.
- Do not clone real voices without explicit permission.

## 6. Hardware-aware defaults

On a 4 GB laptop GPU, use low-resolution preview renders, Eevee or CPU fallback, small scenes and modest texture sizes. Avoid making a heavy generative video model a required dependency. Only use CUDA if installed libraries and actual GPU memory checks pass; always provide a CPU fallback where practical.
