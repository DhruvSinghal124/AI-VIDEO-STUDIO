# Voice-First Roadmap — Critical Production Priority

Voice is not an optional enhancement. For narration-led Reels/Shorts, it is the emotional lead and must be developed and approved before final animation.

## Definition of done
A video is not upload-ready unless:
1. The complete narration has been auditioned by a human.
2. Hindi/Hinglish pronunciation, names, numbers and code-switching are correct.
3. Emotion, pacing, emphasis, pauses and breath groups suit the story.
4. Dialogue sounds conversational rather than like a flat announcement.
5. Multiple characters have distinguishable, consistent voices where required.
6. Music and SFX support the performance without masking it.
7. Captions are checked against the final rendered audio, not estimated script timings.
8. The final encoded MP4 has been listened to from beginning to end.

## Candidate models to audition
No model is declared the winner before a controlled listening test.

| Candidate | What its public model card documents | Main caution |
|---|---|---|
| Maya 2 Native | Apache-2.0 weights/inference code; Hindi plus 10 other Indian languages and English; 20 built-in voices; zero-shot cloning; streaming | About 5 GB model files; reference engine targets Linux/Python 3.10–3.12/CUDA 12.8; not a default fit for 4 GB VRAM; upstream Mimi is CC-BY-4.0 |
| Pocket TTS Hindi | 109.5M parameters, 219 MB BF16 weights, CPU streaming, Hindi and prompt-based cloning | CC-BY-4.0; v0.1 research release; punctuation limitations; test naturalness, Hinglish and prosody before production |
| Jugnu Pocket TTS | Hindi/English/Hinglish, few-second reference voice prompting | Research preview; its own card says no human listening study |
| Edge TTS hi-IN voices | Easy internet-connected baseline | Not a local open-weight model; availability/terms can change; do not treat as final voice by default |

Links:
- Maya 2 Native: https://huggingface.co/Infinix-ai/maya2-native
- Pocket TTS Hindi: https://huggingface.co/saryps-labs/pocket-tts-hindi
- Jugnu Pocket TTS: https://huggingface.co/altslate/jugnu-pocket-tts

## Voice audition protocol
Use the same 20–30 second Hindi/Hinglish script for every candidate. Generate:
- neutral conversational narration
- warm/emotional story narration
- suspense narration
- energetic/funny narration
- two-character dialogue with clear speaker changes

Listen blind where possible and score:
- pronunciation and word accuracy: 25%
- naturalness / human feel: 25%
- emotional range and prosody: 20%
- Hindi/Hinglish code-switching: 15%
- consistency and artifact-free output: 10%
- generation speed / reliability: 5%

Reject any sample with missing/garbled words, awkward stress, unnatural pauses, robotic cadence, clipping, or unstable voice identity. A high score cannot compensate for a critical pronunciation error.

## Voice-first production order
1. Finalize story and spoken Hindi script.
2. Generate candidate performances.
3. Human audition and choose/revise the voice.
4. Lock final narration and dialogue.
5. Align captions to final speech using forced alignment or manual correction.
6. Build animation around the approved voice timing and emotional beats.
7. Add music/SFX and mix.
8. Listen to the final MP4 and run technical QC.

## Voice rights
Only clone a real person's voice with that person's explicit permission. A user's reference video is not permission to clone its narrator. Use original voice presets or authorized recordings.

## Current implementation status
The existing toolkit has a basic optional Edge TTS adapter and audio mixing. It does not yet provide a multi-model audition UI, emotion control, robust forced alignment, speaker diarization, or a verified high-quality Hindi voice. These are priority engineering tasks, not completed features.
