# Topic-to-upload-pack workflow

The `aivs auto` command is the first local topic-driven workflow. It asks an installed
Ollama model to create an original Hindi/Hinglish story plan, dialogue, short visual
beats, title/description/hashtags/pinned comment and thumbnail text. It then uses the
existing Edge TTS → faster-whisper → Pillow/FFmpeg → technical-QC pipeline.

## Requirements
- Ollama installed and running, with a local model pulled (default: `ollama pull llama3.2:3b`).
- FFmpeg/FFprobe on PATH.
- Install `pip install -e ".[dev,voice,audio]"`.
- Edge TTS needs internet; it is not a local voice engine. faster-whisper downloads its
  selected model on first use. No paid API is used.

## Run
```powershell
aivs auto "A strange mystery in an Indian hostel" --out outputs/hostel-mystery.mp4 --llm-model llama3.2:3b --duration 45 --style suspense
```

The command writes the MP4, SRT, VTT, voice MP3, QC JSON, topic plan, upload pack,
thumbnail concept and source JSON files under the output folder. The generated visuals
are animated typography and simple motion graphics, not AI-generated photorealistic
footage or full character animation. The hook/title suggestions are not a promise of
virality. Review the script, factual claims, voice, captions and thumbnail before posting.
