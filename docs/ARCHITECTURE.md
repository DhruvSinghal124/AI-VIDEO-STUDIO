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
| `storyboard.py` | JSON loading and timeline/object validation |
| `renderer.py` | Deterministic 2D keyframe animation, captions, and MP4 rendering |
| `captions.py` | SRT parsing and active caption lookup |
| `voice.py` | Optional Edge TTS adapter |
| `qc.py` | Technical stream/resolution/frame-rate/duration checks |
| `project.py` | Per-video project folder scaffolding |
| `cli.py` | User-facing command line |

## Data flow
Private reference MP4s → metadata/contact sheets/audio review → evidence-backed style profile → original creative brief/storyboard → original visual assets and animation → Hindi narration → timed SRT captions → optional music mix → render → technical and human QC → final export.

## Current renderer
The renderer creates frames with Pillow and encodes with FFmpeg. Supported primitives: text, rectangles, ellipses, lines, and image layers. Image objects load a local asset path and support cover/contain/stretch fitting, opacity, rotation, and keyframed x/y/width/height changes. Supported keyframe properties are numeric values (for example x/y/width/height/opacity) interpolated across normalized scene time. Easing modes: linear, ease-in, ease-out, ease-in-out. SRT captions are burned in as a bottom overlay. Narration and optional looped background music can be mixed; music is currently attenuated to a fixed low level.

## Boundaries
This is a functional starter 2D motion-graphics engine, not a generative video model. It does not yet support imported image layers, SVG assets, character rigging, advanced compositing, automatic speech recognition/alignment, word-level captions, lip-sync, automatic SFX generation, or AI story/image/video generation. Human review is still required for Devanagari shaping, animation feel, voice naturalness, caption synchronization, and rights.
