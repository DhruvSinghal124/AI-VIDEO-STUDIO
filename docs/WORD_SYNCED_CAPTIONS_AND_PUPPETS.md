# Word-synced captions and 2D cut-out puppet layers

This document describes two incremental capabilities in the current Pillow/FFmpeg renderer.

## 1. Word-timed captions from narration

Install the optional local transcription backend:

```powershell
pip install -e ".[audio]"
```

After generating and approving narration, run:

```powershell
aivs align-audio outputs/narration.mp3 --out outputs/narration.srt --language hi --device cpu
```

The command writes:
- an SRT file, grouped into short readable cues;
- an adjacent `.alignment.json` report with model, detected language, cue and word counts, and a clear timing-method label.

The implementation requests `word_timestamps=True` from faster-whisper and groups adjacent words by word-count, character-count, punctuation and pause gaps. CPU `int8` is the default. The first run downloads the selected Whisper model.

**Important limitation:** these are decoder-estimated word boundaries from transcription, not forced alignment against a supplied transcript. Hindi matras, names, code-switching, punctuation and boundary times can be wrong. Correct the transcript and review the SRT before rendering. This command does not establish that a TTS voice sounds natural.

## 2. Articulated 2D cut-out image parts

Storyboard image objects support a `pivot` pair in local image coordinates:

```json
{
  "type": "image",
  "path": "projects/example/assets/arm_upper.png",
  "x": 410,
  "y": 620,
  "w": 90,
  "h": 220,
  "fit": "contain",
  "pivot": [45, 28],
  "keyframes": [
    {"t": 0, "rotation": -8},
    {"t": 0.5, "rotation": 26, "ease": "ease_out"},
    {"t": 1, "rotation": 0, "ease": "ease_in_out"}
  ]
}
```

The renderer rotates that transparent cut-out around the declared point rather than around its centre. This enables manually keyed upper arms, forearms, hands, legs, head ornaments and props. Place the torso and parts in the desired depth order in the scene's `objects` list. Keep each part as its own transparent PNG and make pivots line up at the joints.

The storyboard validator rejects malformed pivots, unordered keyframes and invalid easing values before rendering.

**Important limitation:** this is independent rigid-part animation. It does not provide a nested skeleton, inverse kinematics, mesh deformation, automatic facial acting, mouth-shape selection or voice-driven lip-sync. Those require a fuller character rig/animation backend. The art assets and keyframes are still authored by the creator.

## Quality gate

Listen to the approved narration first, correct its transcript and word cues, then key animation to the final voice. Do not shift captions merely to make them fit an animation that is already timed incorrectly.
