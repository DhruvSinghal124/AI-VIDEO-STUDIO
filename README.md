# AI-VIDEO-STUDIO

Reference-driven AI video production and animation system.

## Goal
Given a topic and a selected reference style, produce an original short-form video with coherent continuous animation, natural Hindi narration, synchronized captions, intentional sound design, and a technically validated MP4.

## Non-negotiable principles
- Use references to learn visual grammar and production qualities, not to copy scenes, scripts, characters, logos, or distinctive assets.
- Make every story, script, character design, and scene original.
- Never claim audio was analyzed unless the audio track was actually listened to or processed.
- Never claim a reference was inspected unless its file was available and inspected.
- Prefer free/open-source tools. No paid APIs, subscriptions, or surprise cloud costs.
- A rendered file is not upload-ready merely because it exports successfully. Apply the quality gate in `docs/QUALITY_CONTROL.md`.

## Start here
1. Read [CLAUDE.md](CLAUDE.md).
2. Read the production skill at [`.claude/skills/reference-video-production/SKILL.md`](.claude/skills/reference-video-production/SKILL.md).
3. Review [reference inventory](docs/REFERENCE_INVENTORY.md) and [style index](docs/STYLE_INDEX.md).
4. Follow [the production workflow](docs/PRODUCTION_WORKFLOW.md).

## Reference status
The project has 12 intended reference slots. Styles 01–08 were previously identified in a separate analysis. The original eight video files and detailed analysis documents are not currently in this repository. Styles 09–12 are pending direct inspection of the four supplied videos. See the inventory for exact status. Do not treat a style name as a substitute for source footage.

## Suggested output
- 1080 × 1920, 9:16, MP4 (H.264 + AAC), 30 fps unless the selected platform/workflow requires otherwise.
- Hindi narration with natural pacing and correct pronunciation.
- Captions timed to speech, safe margins, no clipping.
- Continuous motion with purposeful transitions; avoid static slideshow sequences.
- Keep project source, assets, render settings, and QC report alongside each final export.

## Privacy
Keep reference videos and personal/licensed assets in private storage. Do not commit reference MP4s, credentials, API keys, or copyrighted source media to this repository. Commit written analysis and original project assets only when permitted.
