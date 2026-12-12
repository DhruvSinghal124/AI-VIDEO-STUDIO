# Voice Pipeline — Current Implementation and Test Boundaries

## Install and render dialogue

```powershell
pip install -e ".[voice]"
aivs voice-script examples/dialogue_script.json --out outputs/dialogue-demo.mp3
```

`voice-script` reads a JSON dialogue with named speakers, emotion labels, rate/pitch presets and deliberate pauses. It concatenates generated speech and silence segments into one MP3.

## Create an audition set

```powershell
aivs voice-audition examples/dialogue_script.json --out work/voice-auditions
aivs voice-audition examples/dialogue_script.json --out work/voice-auditions --render
```

Without `--render`, the command writes JSON audition scripts for every configured speaker/emotion pair. With `--render`, it also synthesizes one MP3 per pair. The current three-speaker, seven-emotion configuration creates 21 candidate clips.

## What the current implementation does — and does not do

- Speaker mapping chooses a configured Edge TTS voice ID for each dialogue segment.
- Emotion labels select rate/pitch presets. They are not a model that understands emotion or performs expressive acting.
- Pauses are generated as silence segments and inserted between dialogue lines.
- The adapter requires network access and the optional `edge-tts` dependency.
- The current voice profiles include candidate IDs. A configured ID is not proof that the service currently offers it or that it sounds right; synthesize and listen to every candidate before production.
- Speaker roles must be audibly distinct. If two profiles sound too similar, change the voice assignment after audition.
- The GitHub CI checks lint, unit tests, compilation and the base 2D MP4 demo. CI does not synthesize live TTS audio, test the availability of Edge voice IDs, or approve naturalness.

## Word-timed captions\n\nAfter the final narration is approved, use `aivs align-audio <audio> --out <captions.srt> --language hi --device cpu` to create word-timed caption cues. This uses faster-whisper decoder timestamps, not forced alignment. See [word-synced captions and cut-out puppet layers](WORD_SYNCED_CAPTIONS_AND_PUPPETS.md).\n\n## Human voice quality gate

Listen for Hindi pronunciation and matras, natural stress, sentence rhythm, pauses, character distinction, emotional fit, clipping and intelligibility above music. Approve the voice before building detailed animation around it.

## Backend evaluation

Pocket TTS Hindi and Maya 2 Native remain candidates for later evaluation, not installed or approved backends in this implementation. Keep any new engine behind a backend interface so voice selection can change without rewriting script, timing, captions or rendering.

## Consent and rights

Do not clone an identifiable person's voice without explicit permission. Do not use copyrighted reference-video audio without rights.
