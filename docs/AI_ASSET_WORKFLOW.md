# AI Asset and Animation Workflow

The current engine renders original visual assets; it does not generate them. Assets may be drawn, photographed, or generated with a separately available AI image tool. Use only tools the user can access without unapproved charges.

## 1. Character asset pack
For each recurring character, create a consistent design sheet with front/side/three-quarter views, expressions, poses, clothing and prop continuity. Save original transparent PNG layers where possible. Record the exact asset filename in the character bible.

## 2. Environment asset pack
Create a clean 9:16 environment plate with clear foreground/midground/background separation. Avoid text, captions, logos and watermarks inside generated art; captions and UI should be added as editable overlays. Keep camera angle and lighting consistent.

## 3. Layering
Separate background, architecture, props, characters, foreground occluders and effects into independent transparent PNGs. Name assets predictably and keep them under the per-video project's `assets/` folder. Never overwrite the source reference MP4.

## 4. Animate
Use storyboard image objects with `path`, `x`, `y`, `w`, `h`, `fit`, `opacity` and `rotation`. Add numeric keyframes for movement. Use a separate image object for each layer. Keep motion modest and intentional until the scene has been reviewed.

## 5. Compose
Use Pillow/FFmpeg renderer for current supported 2D image/shape layers, text, keyframes, SRT captions, narration and optional music. For complex 2.5D, 3D, rigged character motion, camera depth or lip-sync, use a dedicated animation tool and export intermediate clips for final FFmpeg assembly.

## 6. Quality checks
Inspect the final video at full speed and frame-by-frame at difficult transitions. Check Devanagari shaping, face consistency, layer edges, parallax, motion, voice, captions and audio mix. A generated still image with a zoom is not a substitute for animation.
