# AI-VIDEO-STUDIO

A local-first, reference-guided toolkit for creating original Hindi-first animated short videos.

## Vision
Turn a topic into an original vertical short with a clear story, consistent visual language, meaningful motion, natural Hindi narration, synchronized captions, intentional sound and a verified MP4. References teach high-level production principles; they are not copied shot-for-shot.

## Motion engine (new)
Code-drawn cut-paper animation with camera moves, a first-frame hook and word-highlighted Hindi captions. One sample scene so far.

```powershell
pip install -r motion/requirements.txt
python -m playwright install chromium
python motion/render.py chawl --out outputs/chawl.mp4
```

See [motion/README.md](motion/README.md), the [hook playbook](docs/HOOK_PLAYBOOK.md) and [reference measurements](docs/REFERENCE_METRICS.md).

## Quick start (Windows 11)
See [Windows setup](docs/SETUP_WINDOWS.md).

```powershell
git clone https://github.com/DhruvSinghal124/AI-VIDEO-STUDIO.git
cd AI-VIDEO-STUDIO
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,voice]"
aivs --help
```

FFmpeg and FFprobe must be installed and available on PATH.

## Create a project
```powershell
aivs init "A story about courage" --out projects/courage
```

## Inspect all 12 reference videos
Keep source MP4s in the private, gitignored `references/` folder as `VIDEO_01.mp4` through `VIDEO_12.mp4`.

```powershell
python scripts/inspect_reference_set.py --input references --output work/reference_intake --frames 16
```

The batch script creates metadata and contact sheets; it does not listen to audio or replace human visual analysis. All twelve written visual analyses are stored in [reference_analyses](docs/reference_analyses/), with a dedicated [style profile](docs/styles/) for each video. The eight original analyses used eight sampled frames per video; the four newer analyses used sixteen sampled frames per video.

### Word-synced captions from approved narration

After generating and approving a narration MP3, create short captions using decoder word timestamps:

```powershell
pip install -e ".[audio]"
aivs align-audio outputs/narration.mp3 --out outputs/narration.srt --language hi --device cpu
```

The command writes an SRT and a companion `.alignment.json` report. It uses faster-whisper word timestamp estimates, not forced alignment. Review Hindi transcription, punctuation and cue boundaries before rendering. CPU `int8` is the default; the first run downloads the selected model.

### Optional local Hindi/Hinglish transcription
```powershell
pip install -e ".[audio]"
python scripts/transcribe_references.py --input references --output work/transcripts --model small --language hi
```

This downloads a local Whisper model and runs on CPU; it is free/open source but needs internet for the initial model download and processing time. Machine transcripts require manual correction. They do not describe voice timbre, emotion, music, SFX or mix; listen to the audio for those.

## Render a sample
```powershell
aivs validate-story examples/storyboard_demo.json
aivs render examples/storyboard_demo.json --out outputs/demo.mp4
aivs inspect outputs/demo.mp4
aivs qc outputs/demo.mp4 --width 720 --height 1280 --fps 24
```

With narration, captions and optional background music:
```powershell
aivs voice "नमस्ते, आज हम एक छोटी कहानी सुनेंगे।" --out outputs/narration.mp3 --voice hi-IN-SwaraNeural 
aivs voice-script examples/dialogue_script.json --out outputs/dialogue.mp3 
aivs voice-audition examples/dialogue_script.json --out work/voice-auditions --render
aivs render projects/courage/source/storyboard.json --out outputs/courage.mp4 --audio outputs/narration.mp3 --captions projects/courage/captions/narration.srt --music assets/original_music.mp3
aivs qc outputs/courage.mp4 --width 1080 --height 1920 --fps 30 --require-audio
```

`voice-audition` creates audition JSON files by default; add `--render` to synthesize one MP3 for each configured speaker/emotion combination. This requires the optional Edge TTS dependency and network access. Voice IDs must be checked by an actual audition; rate/pitch presets are not true emotion acting. The editable pronunciation dictionary is documented in [Hindi/Hinglish pronunciation lexicon](docs/PRONUNCIATION_LEXICON.md). Always listen to the resulting voice; a generated file is not automatically natural or upload-ready.

### Local web studio

For a browser-based interface, install the optional UI extra and start the local-only app:

```powershell
pip install -e ".[ui,voice,audio]"
aivs studio
```

Open the local address printed by Gradio. The server binds to 127.0.0.1 and does not create a public share link.

### One-topic production workflow

Install the local planner and optional voice/audio dependencies:

```powershell
ollama pull llama3.2:3b
pip install -e ".[dev,voice,audio]"
aivs visual-styles
aivs auto "A mystery in an Indian hostel" --out outputs/hostel.mp4 --visual-style cutout_puppet

# Optional: AI-generated scene backgrounds via local ComfyUI + SD 1.5
aivs auto "A mystery in an Indian hostel" --out outputs/hostel-ai.mp4 --comfyui-url http://127.0.0.1:8188 --comfyui-checkpoint "your-sd15-checkpoint.safetensors"
```

The workflow creates reusable procedural 2D puppet parts (body, arms and mouth),
simple arm/idle/talking-mouth animation, an executable visual preset, dialogue,
storyboard, MP4, captions, thumbnail concept, upload metadata, SHA-256 manifest and
a ZIP project bundle. Story beats also receive original procedural whoosh, impact and ending-chime sound effects, mixed under narration and ducked background music. The puppet assets are generated with Pillow on CPU; this is a
lightweight 2D fallback, not diffusion-generated artwork, full IK or phoneme-accurate
lip-sync. See [executable visual styles](docs/EXECUTABLE_STYLES.md) and
[topic-to-upload workflow](docs/TOPIC_TO_UPLOAD.md).

## Implemented
- FFprobe media metadata inspection and FFmpeg contact sheets.
- Batch intake reporting for 12 references.
- JSON storyboard validation (scene timing, overlap, gaps, object types, keyframe ranges).
- Pillow/FFmpeg 2D renderer for text, shapes and local image layers with fit, opacity and rotation.
- Numeric keyframes with linear/ease-in/ease-out/ease-in-out easing.
- Pivot-based rotation and parent-child transforms for transparent image layers, enabling hierarchical 2D cut-out puppet rigs with manually keyed joints.
- Optional headless Blender 4.4+ rendering adapter for existing `.blend` scenes (Blender installation required).
- SRT caption overlays with eight selectable visual themes (`classic_box`, `clean`, `punch`, `word_pop`, `neon`, `comic`, `minimal`, `terminal`) and top/center/bottom safe positioning.
- Optional Hindi Edge TTS adapter with an editable longest-match Hindi/Hinglish pronunciation lexicon applied before synthesis.
- Optional narration + looped background music mix with voice loudness normalization, automatic music ducking and peak limiting.
- Technical QC for file, video stream, resolution, frame rate, duration, portrait aspect and required audio.
- Project scaffolding, pytest suite, Ruff lint and GitHub Actions CI.

## Honest capability boundary
This is a local-first production toolkit with topic-driven story planning, procedural 2D character animation, two-bone IK gesture poses, optional Rhubarb phonetic viseme timing, selectable local Hindi TTS, captions, sound design, packaging and technical QC. It does not provide diffusion-quality cinematic footage, a deformable 3D character rig, or AI visual critique. Technical QC checks files and streams; it cannot certify story quality, natural voice acting, rights, factual accuracy or perfect caption sync. Human review remains mandatory. See the [production roadmap](docs/PRODUCTION_STUDIO_ROADMAP.md).

## Reference set and evidence
Twelve visual reference analyses and twelve style profiles are included. Audio streams are present in all twelve source files, but the tracks have not yet been listened to; voice/music/SFX profiles remain pending. The first eight references were visually reviewed with eight sampled frames each; references 09–12 with sixteen sampled frames each. This is not exhaustive frame-by-frame review. See [inventory and evidence limits](docs/REFERENCE_INVENTORY.md).

Raw MP4s are intentionally not committed to GitHub. Keep them in private local storage. The repo contains written analyses, not source video files.

## Project map
- `CLAUDE.md` and `.claude/skills/reference-video-production/SKILL.md` — Claude operating instructions and skill.
- `src/studio/` — Python toolkit.
- `scripts/` — reference intake and optional transcription.
- `config/`, `schemas/`, `examples/` — settings, schema and examples.
- `docs/reference_analyses/`, `docs/styles/`, `docs/bibles/` — 12 reference analyses, 18 style profiles and production bibles. 
- `docs/TOOLKIT_REVIEW_2026-12.md` — review of the user-supplied video-editor, Blender, faceless, stream-clips, Roblox and style-skill archives. 
- `docs/PIPELINE_ARCHITECTURE_DECISIONS.md` — reusable pipeline/backend decisions from those archives.
- `docs/` — setup, architecture, workflow, audio, privacy, QC and templates.
- `prompts/` — reusable prompts.
- `tests/` and `.github/workflows/` — tests and CI.
- `references/` and `outputs/` — private local media; ignored by Git.

## Privacy and rights
Never commit credentials, private source media or assets without rights. See [Security and Privacy](docs/SECURITY_AND_PRIVACY.md).

### Caption visual variety

Choose a caption style in storyboard `settings`:

```json
{
  "caption_style": "punch",
  "caption_position": "bottom",
  "caption_font_size": 48,
  "caption_safe_margin": 56,
  "caption_max_lines": 2
}
```

Available themes: `classic_box`, `clean`, `punch`, `word_pop`, `neon`, `comic`, `minimal`, and `terminal`. Use `word_pop` with word-level SRT cues; the alignment command groups words into short phrase cues by default. List styles with `aivs caption-styles`.

### One-command production from a prepared storyboard and dialogue

```powershell
aivs produce examples/storyboard_demo.json examples/dialogue_script.json --out outputs/first-short.mp4 --caption-style punch --language hi --device cpu
```

This command renders multi-speaker dialogue, transcribes it into timed SRT cues, renders the storyboard with the selected caption theme and voice/music mix, then writes a technical QC report next to the MP4. It requires Edge TTS network access, FFmpeg and the optional faster-whisper dependency/model. It does not invent a storyboard from a topic prompt; supply a prepared storyboard and dialogue JSON. See the [production roadmap](docs/PRODUCTION_STUDIO_ROADMAP.md).

### Optional Blender render backend

Install Blender 4.4+ separately, then check detection:

```powershell
aivs blender-check
aivs blender-render projects/scene.blend --out outputs/scene.mp4 --width 720 --height 1280 --fps 24 --engine BLENDER_EEVEE_NEXT
```

For a CPU Cycles render, use `--engine CYCLES`. Blender is optional and is not downloaded by pip. This adapter renders an existing `.blend` file; it does not yet generate a Blender scene from a text prompt.


### Local Hindi neural voice option

The default Edge TTS adapter is network-based. For a CPU-first local Hindi neural option,
install the optional Pocket backend:

```powershell
pip install -e ".[pocket,audio]"
aivs auto "एक रहस्यमयी कहानी" --out outputs/story.mp4 --tts-engine pocket-hindi
```

This uses the community Hindi Pocket TTS checkpoint (CC-BY-4.0) and its published Hindi
reference voice. It is an early checkpoint: Hindi intelligibility is reported, but
code-mixed English and named entities can be uneven. Listen to the audition before use.
To use a different voice, add a per-role `pocket_voice` path to
`config/voice_profiles.json`; only use recordings you own or have explicit permission
to use. The model is CPU-based and downloads its weights/config on first run.

### Deep video quality checks

Run metadata-only QC with:

```powershell
aivs qc outputs/final.mp4 --width 720 --height 1280 --fps 24 --require-audio
```

For a full decode and signal review, add `--deep`:

```powershell
aivs qc outputs/final.mp4 --width 720 --height 1280 --fps 24 --require-audio --deep
```

Deep QC decodes the video and audio streams, reports black-frame, frozen-frame and long-silence intervals, and records audio level/clipping diagnostics. These content anomalies are warnings because fades, intentional still shots and pauses can be valid; decode failures, invalid output geometry and missing required audio fail the technical gate. Deep QC is also run automatically by the topic-to-video production pipeline. A technical pass is not a substitute for watching the complete video and checking its story, visuals, pronunciation and caption accuracy.

### Reference audio intelligence

Keep the 12 source MP4s in the private `references/` folder. Install the audio extra and analyze them locally:

```powershell
pip install -e ".[audio]"
aivs analyze-reference-audio --input references --output work/reference_audio --model small --language hi --device cpu
```

This creates a listenable mono 16 kHz WAV for each source, FFmpeg loudness/dynamics/peak/silence measurements, optional faster-whisper language/transcript/word-timing estimates, and JSON + Markdown summary reports. For acoustic measurements only, add `--no-transcribe`. The first Whisper run downloads the selected model. Review all transcripts and listen to every WAV: measurements and ASR cannot determine subjective voice character, emotion, music genre, ambience or SFX reliably. Raw MP4s and extracted WAVs remain local and must not be committed.

### Automatic visual intelligence

Install Ollama and pull a local vision-capable model (default: qwen2.5vl:3b):

```powershell
ollama pull qwen2.5vl:3b
aivs critique-video outputs/final.mp4 --output work/visual_critique --samples 12
```

The command extracts evenly spaced frames, sends them to the local Ollama vision endpoint, and saves a JSON + Markdown critique with a model score, strengths, timestamped visual issues, consistency observations and recommendations. It checks sampled composition, subject clarity, contrast, palette, text readability and safe margins. It does not prove motion smoothness, audio quality, lip-sync or story accuracy; watch the full video and inspect every flagged timestamp before publishing. The source video and sampled frames remain local.

### Emotion-driven character acting

Topic-generated characters now use reusable facial expression sprites (neutral, warm, sad, suspense, excited, angry and comedic) and emotion-specific two-bone IK arm gesture poses. The emotion assigned to each dialogue segment selects the matching face and gesture in its scene. This is a lightweight procedural 2D acting layer; it is not a deformable 3D rig or a substitute for reviewing acting and continuity in the rendered video.

### Hindi lip-sync validation

The production pipeline now keeps Whisper's recognized word timings and compares them with Rhubarb mouth-cue intervals and the intended dialogue. Each render writes a `.lipsync_qa.json` report with speech-timeline coverage, script/transcript similarity, viseme timeline integrity, mouth activity during long pauses, speaker-turn coverage and warnings. The report is also included in the project delivery ZIP. These are heuristic diagnostics, not visual ground truth: Whisper is not forced alignment and Rhubarb's phonetic mode is not a Hindi-specific phoneme oracle. Watch the final MP4 with sound and review the Hindi transcript before publishing.

### Automatic story quality review

Run a standalone review against a topic plan:

```powershell
aivs critique-story outputs/project/topic_plan.json --model llama3.2:3b
```

The one-topic `aivs auto` workflow also writes `story_qa.json` automatically. It combines deterministic structure/pacing checks with an optional local Ollama story-editor critique of hook, clarity, causality, character motivation, emotional arc, scene/dialogue match, payoff and originality. The report is included in the project delivery ZIP and shown in the Studio's script preview. The model review is advisory, not a factuality guarantee; read the script and verify cultural context and claims before production.

### Studio preview and editing workflow

The local Studio now shows stage progress, a silent animatic preview, story-quality review, voice auditions, and editable storyboard/dialogue JSON before final rendering. Edited JSON is validated before use. The final export remains gated behind explicit voice-audition approval and returns technical QC plus the Hindi lip-sync QA report. Start with `aivs studio` after installing the `ui` extra.

### Optional direct platform publishing

The `aivs publish` command supports YouTube Shorts and Instagram Reels. It is a separate, opt-in step: without `--confirm-upload`, it only prints a dry-run preview and makes no upload request. YouTube defaults to **unlisted** visibility.

YouTube setup requires a Google Cloud OAuth Desktop client and YouTube Data API v3 enabled:

```powershell
pip install -e ".[publish-youtube]"
# Save the downloaded OAuth client JSON locally at secrets/youtube_client_secrets.json
aivs publish --platform youtube --video outputs/final.mp4 --metadata outputs/final_project/upload_pack.json
aivs publish --platform youtube --video outputs/final.mp4 --metadata outputs/final_project/upload_pack.json --confirm-upload --privacy unlisted
```

The first confirmed upload opens Google's local OAuth consent flow and stores the refresh token in the ignored `secrets/` folder. Review the OAuth consent screen and channel before confirming.

Instagram Reels requires an eligible Instagram professional account, relevant Meta app permissions/access token, and a publicly reachable HTTPS URL for the finished MP4. The file must already be hosted; this command does not upload it to a CDN:

```powershell
$env:META_ACCESS_TOKEN = "YOUR_META_ACCESS_TOKEN"
aivs publish --platform instagram --video outputs/final.mp4 --metadata outputs/final_project/upload_pack.json --public-video-url https://your-public-host/final.mp4 --ig-user-id YOUR_IG_USER_ID
aivs publish --platform instagram --video outputs/final.mp4 --metadata outputs/final_project/upload_pack.json --public-video-url https://your-public-host/final.mp4 --ig-user-id YOUR_IG_USER_ID --confirm-upload
```

Meta tokens are read from the environment and are never written to the report. Keep OAuth files and tokens private. Inspect the MP4, title, caption, account and visibility first. API eligibility, permissions, review requirements and platform media rules still apply. No automatic posting happens during video generation.

### Windows hardware and full-pipeline verification

Run the diagnostic command to inspect Windows version, CPU, RAM, free disk, NVIDIA telemetry, Python packages, FFmpeg/ffprobe, Ollama and ComfyUI availability:

```powershell
aivs hardware-check --out outputs/windows_hardware_report.json
```

For an end-to-end check on the target laptop, open PowerShell in the repository root and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\verify_windows.ps1 -InstallDependencies
```

The script validates the sample storyboard, renders a silent test MP4, performs deep media QC, then runs the full Hindi TTS + Whisper alignment + captions + final render pipeline and deep audio/video QC. It saves a stage-by-stage summary under `outputs/windows_verification_summary.json`. The full run needs internet for Edge TTS and the first Whisper model download. CPU is the safe default; use `-Device cuda` only after confirming the local CUDA stack. I cannot remotely execute this script on your physical laptop; the generated report is the evidence needed to verify its actual hardware and drivers.
