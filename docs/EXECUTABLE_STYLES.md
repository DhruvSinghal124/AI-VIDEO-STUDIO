# Executable visual style presets

The topic workflow accepts `--visual-style`. The following presets currently map to real
Pillow-renderer scene palettes and caption styles:

| Preset | Visual direction | Captions |
|---|---|---|
| `suspense` | Night File dark mystery | punch |
| `storybook` | Warm illustrated storybook palette | clean |
| `paper_atlas` | Paper/map history palette | minimal |
| `cutout_puppet` | Paper puppet stage palette | comic |
| `cel_epic` | Dramatic cel-shaded palette | neon |
| `chibi` | Bright friendly cartoon palette | comic |
| `pixel_art` | Retro game palette | terminal |
| `clean_tech` | Modern explainer palette | clean |

Example:

```powershell
aivs auto "A hostel mystery" --out outputs/hostel.mp4 --visual-style cutout_puppet
```

These presets are executable color/caption treatments for the current deterministic 2D
renderer. They are not claims of full 3D, painterly diffusion, or pixel-perfect rendering.
Other reference profiles remain art-direction guidance until a dedicated renderer and
golden-frame tests exist.
