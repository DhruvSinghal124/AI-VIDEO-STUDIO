# System Architecture

## Design goals
- Local-first and reproducible.
- Small modular Python core; FFmpeg performs media encoding.
- Explicit evidence tracking for references.
- Original content generation rather than reference duplication.
- Optional voice dependency; no paid API required for the base renderer.

## Components
| Component | Responsibility |
|---|---|
| `media.py` | FFprobe metadata and FFmpeg contact sheets |
| `storyboard.py` | JSON loading and validation |
| `renderer.py` | Deterministic 2D keyframe animation and MP4 rendering |
| `captions.py` | SRT parsing and active caption lookup |
| `voice.py` | Optional Edge TTS adapter |
| `qc.py` | Technical stream/resolution/duration checks |
| `cli.py` | User-facing command line |

## Data flow
Reference MP4s (private) → metadata/contact sheets/audio review → evidence-backed style profile → original creative brief/storyboard → original visual assets and animation → Hindi narration → SRT captions → render → technical and human QC → final export.

## Boundaries
The current Python renderer is a starter 2D motion-graphics engine, not a generative video model. It supports primitive shapes, text, simple keyframe interpolation, optional narration, and SRT caption overlays. Character rigging, imported image layers, advanced compositing, lip-sync, automatic speech alignment, music ducking, and AI video generation are future modules and must not be described as implemented until added and tested.
