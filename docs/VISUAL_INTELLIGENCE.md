# Automatic Visual Intelligence

## Local setup

Install Ollama, then pull a vision model:

```powershell
ollama pull qwen2.5vl:3b
```

Run the critique against a rendered MP4:

```powershell
aivs critique-video outputs/final.mp4 --output work/visual_critique --samples 12
```

The default local Ollama endpoint is `http://127.0.0.1:11434`. Use `--model` and `--base-url` to select another installed local model/endpoint. The analyzer extracts evenly spaced frame samples and requests a structured JSON review. It saves the source timestamps, sampled frame paths, model critique and a Markdown summary.

## Review dimensions

- Subject readability and composition.
- Contrast, lighting and palette consistency.
- Background clutter and visual hierarchy.
- Caption/text legibility and safe margins.
- Visible illustration/anatomy artifacts.
- Character, palette and layout consistency across sampled frames.

## Evidence limitations

This is a model-assisted review of sparse frames, not a frame-by-frame video understanding system. It cannot validate animation smoothness, exact transitions, speech, sound mix, Hindi pronunciation, lip-sync or story/factual correctness. Sparse-frame continuity comments are hypotheses, not proof. A model score is a heuristic, not an objective quality certificate. Always watch the full video and review flagged timestamps.

Source videos and extracted frames are private local assets and must not be committed to Git.
