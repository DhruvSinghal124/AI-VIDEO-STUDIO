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

## New video

Copy `scenes/chawl.js`, change `SCENE.lines` (text, duration, camera framing) and
draw your own art in `SCENE.draw`. `engine.js` has the shared helpers.

## Limits

- One scene so far. It has no narration until you pass `--voice`; music is synthesized.
- Each new style needs its own scene file; there is no topic-to-video for this engine yet.

Font: Tiro Devanagari Hindi (SIL Open Font License, see `fonts/OFL-LICENSE.txt`).
