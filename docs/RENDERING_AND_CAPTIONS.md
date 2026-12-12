# Rendering and Captions

## Storyboard renderer
The current renderer accepts JSON scenes containing text, rectangles, ellipses, and lines. Objects may use normalized keyframe time (0–1) with numeric properties interpolated between keyframes. Supported easing: `linear`, `ease_in`, `ease_out`, `ease_in_out`.

## SRT captions
Captions are stored as SubRip (.srt). Each cue has start/end timestamps and one or two readable lines. Keep lines concise and within safe margins. Inspect Devanagari shaping in the final encode.

## Limitations
The current renderer does not yet support imported image layers, SVG/vector assets, character rigs, audio waveform alignment, karaoke word highlighting, or automatic subtitle generation. Do not promise these features until implemented and tested.
