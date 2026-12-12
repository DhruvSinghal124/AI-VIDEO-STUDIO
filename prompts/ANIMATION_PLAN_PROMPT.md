# Animation Plan Prompt

Convert an approved storyboard into an animation plan for the current renderer.

For each scene:
- exact start/end time
- background colour or image
- image and shape objects with local asset paths
- initial and final positions, sizes, opacity and rotation
- normalized keyframe times from 0 to 1
- easing choice and reason
- meaningful character/object motion
- camera-like movement only when it supports the story
- transition continuity and screen direction
- caption cues and intended narration timing

Use only renderer-supported objects: text, rect, ellipse, line and image. Do not invent unsupported rigging, lip-sync, particles, camera depth or 3D. Flag any shot that needs a separate animation application.
