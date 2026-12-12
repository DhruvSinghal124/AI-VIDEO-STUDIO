# Studio Preview and Editing Workflow

Launch the local interface with `aivs studio` after installing the UI extra.

## Preparation

1. Enter a topic and choose duration, visual style, tone and voices.
2. The Studio reports progress while it generates the story, scene assets, story review and voice auditions.
3. A silent 12 FPS animatic preview is rendered for scene timing and visual review.
4. Storyboard and dialogue JSON are exposed in editable controls.

## Editing and final rendering

Edit scene objects, text, colors, timing and dialogue in the JSON editors. The storyboard is validated with the existing schema validator; dialogue edits are checked for valid speakers, emotions, non-empty text and pause ranges. Invalid JSON is rejected before rendering.

The final render remains gated by the explicit voice-audition approval checkbox. On completion the UI returns the final MP4, SRT, upload metadata, delivery ZIP, technical QC and Hindi lip-sync QA.

## Notes

The animatic is silent and lower frame-rate than the final render. It is intended for composition, scene order and rough timing review, not final motion/audio approval. Always watch the final video with sound.
