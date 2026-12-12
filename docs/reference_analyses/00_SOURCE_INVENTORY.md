# 00 — SOURCE INVENTORY
Date: 10 Dec 2026

## What the earlier analysis workspace accessed
| Item | Count | Status |
|---|---:|---|
| AI_VIDEO_STUDIO_FRAMES.zip | 1 | Opened; README + 8 contact sheets + 64 frames (73 files) |
| Contact sheets | 8 | Viewed; 8 frames per video |
| Full-resolution sampled frames | 64 | Present; 8 per video |
| Original MP4 files | 8 | Opened; all 720x1280, H.264 + AAC |
| Instagram Reel URLs | 8 listed (6 in chat message) | Not accessible to automated analysis; Instagram blocked automated access |
| Speech transcripts/caption text files | 0 | None supplied |

## MP4-to-video mapping
| Video | Filename prefix | Duration | FPS | Audio |
|---|---|---:|---:|---|
| 01 | AQPJiAmt… | 53.2 s | 30 | AAC 44.1 kHz stereo |
| 02 | AQMDAZUD… | 64.4 s | 30 | AAC 48 kHz stereo |
| 03 | AQOXadB2… | 39.7 s | 30 | AAC 44.1 kHz stereo |
| 04 | AQM7Pb7L… | 35.8 s | 30 | AAC 48 kHz stereo |
| 05 | AQPU-CDy… | 42.6 s | 30 | AAC 44.1 kHz stereo |
| 06 | AQN7owUP… | 57.9 s | 24 | AAC 44.1 kHz stereo |
| 07 | AQNdp4zO… | 75.1 s | 30 | AAC 44.1 kHz stereo |
| 08 | AQOi6N_x… | 90.8 s | 30 | AAC 48 kHz stereo |

Video 03 had the weakest match score (0.77), but duration and frame timestamps matched only Video 03. The other mapping scores were 0.77–0.999.

## Evidence labels
- [OBSERVED]: directly seen in frames or measured from the MP4.
- [INFERRED]: reasonable visual/story inference, not directly established.
- [NEED EVIDENCE]: cannot be known from supplied material.

## Measured hard cuts
| Video | Hard cuts | Notes |
|---|---:|---|
| 01 | 7 | About 6.7 s average between hard cuts; much motion occurs within shots |
| 02 | 3 | Slow long shots; blur/dissolve transitions not counted |
| 03 | 24 | Many cuts about every 1–1.1 s; average 1.6 s |
| 04 | 0 | Continuous layered parallax camera move |
| 05 | 0 | Dissolve/morph scene changes; no hard cuts |
| 06 | 10 | About 5 s average |
| 07 | 8 | About 8 s average; six short silences, total 3.0 s |
| 08 | 4 | Mostly animated in-shot transitions |

Measured loudness across all eight files was approximately -14 LUFS (-14.0 to -14.3). This likely reflects Instagram normalization and does not reveal the creator's original mix. A hard-cut detector misses camera moves and dissolves; low cut counts do not imply few shots.

## Known limitations
1. **Voice, narration, music, SFX:** audio tracks existed, but the prior analysis could not listen to them. Voice/music descriptions are NOT ANALYZED. Captions/transcripts were not supplied.
2. **Lip-sync and fine motion:** eight sampled frames and a few 0.5-second strips establish broad motion types, not precise timing or full animation behavior.
3. **Instagram account research:** links were not mapped to individual videos; profile details are unavailable.
4. **Production tools:** the files do not identify the tools used. Any tool attribution would be speculation.

## What would improve the evidence
- Run local speech-to-text (e.g. Whisper) on the supplied MP4 audio, then manually correct Hindi/Hinglish transcript.
- Listen to each audio track to identify voice characteristics, music, ambience, SFX, and mix.
- Inspect full video or additional 3–5 second clips for important animation moments.
- Map Reel links to video numbers only when confirmed by the user.
