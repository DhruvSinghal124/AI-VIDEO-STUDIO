# Voice Pipeline — Implemented Dialogue Foundation

## Current command
Install the optional network-connected adapter and run:

```powershell
pip install -e ".[voice]"
aivs voice-script examples/dialogue_script.json --out outputs/dialogue-demo.mp3
```

The JSON script supports:
- named speakers mapped to different Hindi voices
- per-line emotion labels
- rate/pitch starting presets per emotion
- deliberate pauses between lines
- a single combined MP3 output

Edit `config/voice_profiles.json` to change voice IDs and prosody presets. The included voices are Edge TTS voice IDs and require network access. Availability can change.

## Important limitation
This is a first usable multi-speaker/prosody orchestration layer, not a human-level expressive TTS model. Edge TTS rate and pitch controls are not true emotion conditioning. A line tagged `sad` may sound slower/lower, but it is not guaranteed to convey sadness convincingly. Human listening tests decide whether a voice is usable.

## Next backend evaluation
1. **Pocket TTS Hindi:** small, 219 MB BF16 checkpoint, CPU streaming; early research release. Test Hindi naturalness, punctuation and Hinglish code-switching. The model card warns about punctuation limitations. License shown on model card is CC-BY-4.0, not Apache.
2. **Maya 2 Native:** supports Hindi, built-in voices and permitted voice cloning; Apache-2.0 weights/inference code, but upstream Mimi component is CC-BY-4.0. Model files are about 5 GB; the published reference engine targets Linux, Python 3.10–3.12 and CUDA 12.8. Not a sensible default on a 4 GB laptop GPU; consider cloud only if truly free and approved.
3. Keep a voice backend interface so the selected model can change without rewriting script, timing, captions or rendering.

## Quality gate
Do not claim a candidate sounds natural until the generated samples have actually been listened to by the user. Do not use the narrator's reference audio to clone their voice without explicit permission.
