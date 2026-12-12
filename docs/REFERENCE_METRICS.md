# Reference Measurements

Measured with FFmpeg/FFprobe on the 12 user-supplied reference MP4s (not committed).
Numbering follows the order the files were supplied in, which matched STYLE-01 to STYLE-12.
"Hard cuts" counts frames with a scene-change score above 0.25, so soft transitions are
missed. Loudness is integrated LUFS. The audio was measured, not listened to.

| Ref | Duration (s) | FPS | Hard cuts | Loudness (LUFS) |
| --- | --- | --- | --- | --- |
| 01 | 53.2 | 30 | 7 | -14.1 |
| 02 | 64.4 | 30 | 3 | -14.1 |
| 03 | 39.7 | 30 | 24 | -14.1 |
| 04 | 35.8 | 30 | 0 | -14.3 |
| 05 | 42.6 | 30 | 0 | -14.0 |
| 06 | 57.9 | 24 | 10 | -14.2 |
| 07 | 75.1 | 30 | 8 | -14.1 |
| 08 | 90.8 | 30 | 4 | -14.1 |
| 09 | 53.3 | 30 | 7 | -14.3 |
| 10 | 52.5 | 30 | 12 | -14.1 |
| 11 | 93.3 | 30 | 27 | -14.1 |
| 12 | 59.7 | 24 | 2 | -14.2 |

## Targets for new videos
- 9:16, at least 720x1280, 24 or 30 fps.
- About -14 LUFS for the final mix, matching all twelve references.
- Move the camera and the layers continuously; many references use few hard cuts.
