# Hindi Voice and Audio Policy

## Voice priorities
1. User-provided human narration with permission.
2. A genuinely natural, authorized voice recording.
3. A free Hindi TTS option that passes listening review.
4. If none passes, deliver a silent/rough preview only after clearly stating the limitation.

## Current adapter
`src/studio/voice.py` provides an optional Edge TTS adapter using `hi-IN-SwaraNeural` by default. It requires the optional `edge-tts` dependency and network access. It is a convenience adapter, not an offline guarantee, and external availability or terms may change.

Example from Python:
```python
from studio.voice import generate_voice
generate_voice("नमस्ते, आज हम एक छोटी कहानी सुनेंगे।", "outputs/narration.mp3")
```

## Review checklist
- Hindi pronunciation, matras, names, and borrowed words.
- Natural sentence stress and pauses.
- Emotion matches the scene.
- No clipping, abrupt cuts, or excessive noise.
- Speech is intelligible above music.
- Captions are timed against the final audio, not merely the script.

## Consent and rights
Do not clone an identifiable person's voice without explicit permission. Do not use copyrighted songs or reference-video audio without rights. Prefer original or properly licensed music and sound effects. Record the source and license of every audio asset.
