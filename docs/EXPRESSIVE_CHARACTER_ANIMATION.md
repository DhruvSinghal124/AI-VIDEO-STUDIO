# Emotion-driven Character Animation

## What changed

The procedural 2D character generator creates separate transparent face-expression overlays for neutral, warm, sad, suspense, excited, angry and comedic dialogue. The static body no longer bakes in one permanent eye/mouth expression. The topic builder selects the expression using the current dialogue segment's emotion.

Arm targets are selected from an emotion-specific gesture library and solved with the existing two-bone IK solver. Poses are interpolated over the scene with eased keyframes, retaining the low-VRAM Pillow/FFmpeg pipeline.

## Current limitations

- Expressions are stylized sprite overlays, not facial muscle/deformation animation.
- Gesture selection is emotion-driven and deterministic; it does not yet interpret sentence-level emphasis or prosody.
- Character turnaround, clothing/prop continuity and natural hand articulation still need full-video review.
- This improves acting variety but does not claim cinematic character animation.
