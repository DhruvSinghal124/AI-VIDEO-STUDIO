# Automatic reference style routing

`aivs auto` can use `--visual-style auto` to choose one of the 24 documented reference-derived profiles from the topic and generated story plan.

The first router is deterministic and reproducible. It scores topic/title/hook/description/story-beat cues, then maps the selected profile to one of the eight currently executable procedural 2D presets. It records the profile ID/name, renderer mapping, score and capability caveat in the project plan.

**Important:** a style-profile match is not equivalent to a production renderer for that style. Profiles whose references use cinematic 3D, painterly diffusion or complex layered scenes currently map to a simplified 2D fallback. The router does not yet generate high-fidelity character/scene artwork. A later image-generation backend must create consistent character sheets, backgrounds and shot assets, then be tested against reference-specific quality gates. Do not market the fallback as 3D or diffusion-quality output.

The router uses high-level visual direction only. It must not copy reference characters, exact compositions, dialogue, logos or shot sequences. Raw user reference MP4s remain local and are not uploaded to GitHub.
