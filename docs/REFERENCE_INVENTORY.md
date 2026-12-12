# Reference Inventory — 12 Videos

This inventory separates verified media metadata, sampled visual analysis, audio review, and missing evidence. Raw MP4s are intentionally not committed to this private GitHub repository; keep them in private local storage.

| ID | File | Working style | Duration | Resolution / FPS | Video review | Audio review |
|---|---|---|---:|---|---|---|
| 01 | VIDEO_01.mp4 | Lamp-lit Diary | 53.20 s | 720x1280 / 30 | 8 sampled frames + analysis | AAC present; not listened |
| 02 | VIDEO_02.mp4 | Folk Puppet Epic | 64.40 s | 720x1280 / 30 | 8 sampled frames + analysis | AAC present; not listened |
| 03 | VIDEO_03.mp4 | 3D Brand Story | 39.70 s | 720x1280 / 30 | 8 sampled frames + analysis | AAC present; not listened |
| 04 | VIDEO_04.mp4 | Paper Mohalla | 35.80 s | 720x1280 / 30 | 8 sampled frames + analysis | AAC present; not listened |
| 05 | VIDEO_05.mp4 | Kinetic Poetry Night | 42.60 s | 720x1280 / 30 | 8 sampled frames + analysis | AAC present; not listened |
| 06 | VIDEO_06.mp4 | Toy-board Nostalgia | 57.90 s | 720x1280 / 24 | 8 sampled frames + analysis | AAC present; not listened |
| 07 | VIDEO_07.mp4 | Explainer Mascot | 75.10 s | 720x1280 / 30 | 8 sampled frames + analysis | AAC present; not listened |
| 08 | VIDEO_08.mp4 | Vaidya's Clinic | 90.80 s | 720x1280 / 30 | 8 sampled frames + analysis | AAC present; not listened |
| 09 | VIDEO_09.mp4 | ScanSePrint Shopkeeper Explainer | 53.31 s | 720x1280 / 30 | 16 sampled frames; visually reviewed | AAC 48 kHz stereo; not listened |
| 10 | VIDEO_10.mp4 | Surya Rath Katha | 52.54 s | 720x1280 / 30 | 16 sampled frames; visually reviewed | AAC 48 kHz stereo; not listened |
| 11 | VIDEO_11.mp4 | Jaipur Hotel SaaS Story | 93.31 s | 720x1280 / 30 | 16 sampled frames; visually reviewed | AAC 48 kHz stereo; not listened |
| 12 | VIDEO_12.mp4 | Night Drive Family Mystery | 59.66 s | 720x1280 / 24 | 16 sampled frames; visually reviewed | AAC 48 kHz stereo; not listened |

## Detailed analysis files
- [Original source inventory and limitations](reference_analyses/00_SOURCE_INVENTORY.md)
- [VIDEO_01 analysis](reference_analyses/VIDEO_01_ANALYSIS.md) through [VIDEO_12 analysis](reference_analyses/VIDEO_12_ANALYSIS.md)
- [Style index](STYLE_INDEX.md)
- [Individual style profiles](styles/)

## Evidence rules
- [OBSERVED]: visible in reviewed frames or measured from metadata.
- [INFERRED]: plausible interpretation, not fully established.
- [NEED EVIDENCE]: cannot be known from current material.

## Audio analysis status
A local audio-intelligence command is now available. It extracts listenable WAVs, measures integrated loudness, loudness range, peaks, RMS and silence, and can generate Hindi/Hinglish ASR transcripts with estimated word timings. These outputs must be generated from the private local MP4s. Subjective voice character, emotion, music, ambience, SFX and mix still require a person to listen to every extracted WAV. ASR is not a verified transcript; manually correct it. Do not use visual captions as a substitute for verified speech.

Run: `aivs analyze-reference-audio --input references --output work/reference_audio --model small --language hi --device cpu`.

## Coverage limitation
The first eight source videos were previously inspected using eight contact-sheet samples and 64 full-resolution sampled frames in total. The new four were reviewed using 16 evenly spaced frames per video plus FFprobe metadata. This is useful visual style analysis, but it is not exhaustive frame-by-frame animation analysis. Fine motion, lip-sync, and exact cut/transition timing need full playback review.

## Private media handling
Keep `VIDEO_01.mp4` … `VIDEO_12.mp4` in the local `references/` folder or private storage. The batch intake utility generates metadata/contact sheets; it does not listen to audio or automatically write complete style analyses.
