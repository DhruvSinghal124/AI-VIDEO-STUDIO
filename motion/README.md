# Motion engine

Code-drawn 9:16 animation: layered cut-paper art, camera moves, parallax and
word-by-word Hindi captions. It runs separately from the `aivs` storyboard renderer.

## Run (Windows PowerShell)

    pip install -r motion/requirements.txt
    python -m playwright install chromium
    python motion/render.py chawl --out outputs/chawl.mp4

## Add narration

    python motion/render.py chawl --voice voice.mp3 --timings timings.json --out outputs/chawl.mp4

`timings.json` holds one `[start, end]` pair (seconds) per caption line. Without it,
captions are spread over the voice by estimate, so check sync. Word highlighting
inside a line is always estimated from word length.

## Free offline voice

Download and extract
[kokoro-multi-lang-v1_0](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2)
(Apache-2.0), then:

    python motion/render.py dadi --tts hm_psi --tts-model path/to/kokoro-multi-lang-v1_0 --out outputs/dadi.mp4

Captions then follow each generated line. Listen before posting.
Known limit: this free voice mispronounces some Hindi aspirated sounds (for example घर, थी).
For a more natural voice, generate audio elsewhere and pass it with `--voice`.

## Scenes

| Scene | What it is | Notes |
|---|---|---|
| `chawl` | Paper-cut sample | Smoke test |
| `dadi` | Family story, paper-cut puppets | Published as a test; see below |
| `shamshan` | Horror short, silhouettes, per-line voices, synthesized horror bed | `horror_audio.py` |
| `cricket` | News story told with graphics only | `sports_audio.py`; no real match footage |
| `vivah` | Draft: Vivah Panchami | Framing fixes not yet verified by a render |

Each scene sets `SCENE.mood` (`horror`, `sports`, or none) to choose its sound bed, and a line can carry
`say` (spoken text, if different from the caption), `voice`, `fx: 'phone'`, `pause`, and `sfx` cues.

## Your own footage

`render.py` writes `<out>.timings.json`. Lines tagged `clip: 'name'` mark where footage belongs:

    python motion/add_clips.py outputs/video.mp4 my_clips --out outputs/video-with-clips.mp4

Put `name.mp4` files in `my_clips`. Missing ones keep the graphic. Only use footage you may publish.

## New video

Copy a scene from `scenes/`, change `SCENE.lines` and draw your own art in `SCENE.draw`.
`engine.js` has the shared helpers.

## Limits

- No topic-to-video for this engine yet; every style needs its own scene file.
- Output is graphics and silhouettes, not photoreal footage.
- Voice, captions and sync must be checked by listening before posting.

Font: Tiro Devanagari Hindi (SIL Open Font License, see `fonts/OFL-LICENSE.txt`).
