# Claude Code Setup — Windows 11

This repository includes a root `CLAUDE.md` and a skill at `.claude/skills/reference-video-production/SKILL.md`. Claude Code can use these when started from the repository root.

## 1. Clone and open
```powershell
git clone https://github.com/DhruvSinghal124/AI-VIDEO-STUDIO.git
cd AI-VIDEO-STUDIO
claude
```

Sign in to Claude Code using your own Claude account. Do not paste passwords or API keys into chat.

## 2. Add private reference MP4s
Copy the twelve source videos into the local `references/` folder using exact names:
`VIDEO_01.mp4` … `VIDEO_12.mp4`.

The folder is gitignored. Do not push the source MP4s to GitHub unless you intentionally decide to and have the rights to store them there.

## 3. Ask Claude to verify the source set
Use this first task:

> Read CLAUDE.md and the reference-video-production skill. Check which of VIDEO_01.mp4 through VIDEO_12.mp4 are actually present in references/. Do not assume the files are available because their analysis documents exist. Run the reference intake script and report missing files. Then inspect the full timeline and audio of each available reference. Keep the current written analyses, distinguish observations from inferences, and do not overwrite existing work without checking it first.

## 4. Rebuild audio evidence
If you want local first-pass transcription, install the optional extra and run:
```powershell
pip install -e ".[audio]"
python scripts/transcribe_references.py --input references --output work/transcripts --model small --language hi
```

Correct transcripts manually and listen to the audio. Machine transcription cannot identify voice texture, performance, music genre, SFX or mix quality.

## 5. Use the skill
When asking Claude to make a video, provide a topic and selected STYLE-XX. Claude should read the matching profile and source analysis, create an original script and storyboard, produce assets, render, inspect, and report QC. The current renderer is a 2D compositor, not an AI video generator; use separate animation/generation tools only when available and cost-approved.
