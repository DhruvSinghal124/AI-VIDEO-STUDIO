# Animation Bible

## Observed motion vocabulary
- STYLE-01: lamp sway, memory bubbles, page flips, paper scraps and glow; characters mostly still.
- STYLE-02: slow puppet sway/float, bird glide, particles, feet-washing close-up.
- STYLE-03: expressive body action, clapping/laughter, moving camera and scooter; high 3D complexity.
- STYLE-04: layered facade parallax, drifting kites/paper planes, small silhouette motion.
- STYLE-05: subtle breathing/head tilt, steam, falling leaves, smoke, flying photographs, word reveals.
- STYLE-06: snake sway/mouth opening, pawn bob/slide, dice tumble, expression swaps.
- STYLE-07: infographic values/subtitles change; character mostly stable.
- STYLE-08: blink/rest, raised finger/wink, rotating wheels, smoke puffs, explanatory insets.
- STYLE-09: shopkeeper pop-ups/expressions, phone UI and status labels change.
- STYLE-10: chariot/horse and character pose changes; fine timing unverified.
- STYLE-11: founder/scooter/location changes, hotel UI/QR interactions; sampled-frame motion only.
- STYLE-12: character close-ups/reactions, phone/message UI and road cutaways; fine timing unverified.

## Animation principles
- Plan anticipation, action, follow-through and secondary motion.
- Use holds deliberately; avoid random motion on every object.
- Maintain consistent screen direction and spatial continuity.
- Use parallax only when layers have coherent depth.
- Make text animation readable and synchronized to final narration.
- For character motion, preserve body proportions and costume across keyframes.
- Every shot needs a clear visual action, a meaningful hold, or a motivated camera move.

## Current code support
The current renderer supports numeric keyframes on primitive and image objects, with linear/ease-in/ease-out/ease-in-out interpolation. It does not yet support a character rig, bones, facial rigging, lip-sync, skeletal animation, particles, physics, or true camera depth. Do not claim those are implemented.
