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


## Procedural sound design

Generated storyboards now include timestamped transition and payoff cues. The local SFX
synthesizer creates original whoosh, impact, riser, chime, heartbeat and click sounds as
stereo PCM WAV, without downloaded samples or paid services. The production pipeline
mixes the SFX with narration; when background music is supplied, music is sidechain-ducked
under narration. Set `sound_effects=False` in the Python `produce_video` API to disable
automatic effects.

## Voice selection in the web studio

The local UI lets you assign one of the configured Hindi Edge TTS voices to narrator,
male-character and female-character roles before generating auditions. The chosen voice
profile is saved with the project and reused for final rendering. The available choices
are limited to the voice IDs already present in `config/voice_profiles.json`; audition
them because Edge availability and pronunciation quality can vary.
