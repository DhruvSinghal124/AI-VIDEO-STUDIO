# Story Quality Evaluation

## Run a review

```powershell
aivs critique-story projects/my-short/topic_plan.json --model llama3.2:3b
```

The topic-to-video CLI and local Studio preparation workflow also generate `story_qa.json` automatically. The report is included in the final project ZIP.

## What is checked

Deterministic checks cover hook presence, dialogue and scene coverage, story beats, repeated dialogue and rough spoken-duration plausibility. The optional local Ollama story-editor review scores hook, clarity, causality, character motivation, emotional arc, scene/dialogue match, payoff and originality. It returns strengths, evidence-linked issues, rewrite directions and human-review items.

## Limitations

The deterministic score is a structural heuristic, not a literary-quality score. The LLM review is subjective and can miss cultural nuance, factual inaccuracies, harmful implications or weak subtext. A model score must never be treated as a factuality or publication certificate. Read the Hindi/Hinglish script, verify claims and judge whether the ending genuinely pays off the opening.

If the local Ollama server or critic model is unavailable, deterministic checks still run and the report records the model review as unavailable.
