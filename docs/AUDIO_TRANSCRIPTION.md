# Local Audio Transcription (Optional)

The supplied 12 reference MP4s have AAC audio streams, but the current visual analysis did not listen to those tracks. To obtain a first-pass Hindi/Hinglish transcript locally:

```powershell
pip install -e ".[audio]"
python scripts/transcribe_references.py --input references --output work/transcripts --model small --language hi
```

- Uses the open-source faster-whisper package on CPU with int8 by default.
- The first run downloads the selected model; internet and disk space are required.
- It is not a paid API, but model download and CPU processing take time.
- Hindi/Hinglish code-switching, names, music, and overlapping speech can cause errors. Manually correct the transcript against the audio.
- A transcript does not identify speaker age, gender, timbre, accent reliably, emotional performance, music genre, SFX, or mix quality. Listen to the tracks for those observations.
- The script writes local `.txt` and `.srt` files under `work/transcripts/`; those are ignored by Git by default.
