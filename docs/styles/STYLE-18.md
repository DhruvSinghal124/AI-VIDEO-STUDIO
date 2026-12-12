# STYLE-18 — 16-Bit Pixel-Art Mythology

**Source:** User-supplied `07_Pixel_Art_SKILL.md`.

**Visual identity:** Original retro pixel-art storytelling with readable sprites, tiled Indian environments, expressive poses and deliberately stepped animation. Do not pixelate photographs.

**Palette and canvas:** Unified 24–32-colour palette with indigo, dusk violet, terracotta, saffron, pale gold and muted green ramps. Build at 360×640 and upscale exactly 3× with nearest-neighbour to 1080×1920. Snap sprite/camera coordinates to the pixel grid.

**Character continuity:** Sprite bases at 32×48 or 48×64; preserve crown, garment colours, face direction and signature attributes. Prepare idle, blink, walk, turn, gesture and action strips.

**Animation:** 6/10/15 fps sprite animation on a 30 fps export. Use integer translations and stepped easing; animate environment tile variants. No subpixel shimmer or arbitrary smooth rotation.

**Captions and sound:** Render captions after upscaling with a Devanagari-capable font; never break conjuncts/matras for the pixel effect. Use original chiptune-inspired score with gentle upper frequencies and restrained impacts; no arcade coin sounds for sacred events.

**Reject:** Mixed pixel sizes, blurry scaling, changing sprite outlines, tile seams, broken Hindi and generic game HUDs.

**Implementation status:** Deterministic sprite/tile renderer profile. Not a filter preset.
