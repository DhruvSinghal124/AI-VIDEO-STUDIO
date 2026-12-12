# Windows 11 Setup

This is the recommended local setup for the Windows + FFmpeg workflow.

## Requirements
- Python 3.10 or newer (Python 3.12 is a good choice).
- FFmpeg and FFprobe on PATH.
- Git.
- Optional: Microsoft Edge TTS adapter for Hindi narration; requires internet access and is not guaranteed to remain available.

## Install
Open PowerShell in the cloned repository:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,voice]"
ffmpeg -version
ffprobe -version
aivs --help
```

If PowerShell blocks activation, use:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## First test
```powershell
aivs validate-story examples/storyboard_demo.json
aivs render examples/storyboard_demo.json --out outputs/demo.mp4
aivs inspect outputs/demo.mp4
aivs qc outputs/demo.mp4 --width 720 --height 1280
```

To inspect a reference:
```powershell
aivs inspect references/VIDEO_01.mp4 --out work/VIDEO_01_metadata.json
aivs contact-sheet references/VIDEO_01.mp4 --out work/VIDEO_01_contact_sheet.jpg --frames 16
```

## Hindi font note
For Devanagari rendering, install or point to a font with Hindi glyph coverage (for example Nirmala UI or Mangal on Windows). Pass its path using `--font` to the render command. Always inspect glyph shaping and matras in the exported MP4; font availability alone does not guarantee correct shaping.

## GPU note
The current renderer uses Pillow for frames and FFmpeg for encoding. It does not require CUDA. An NVIDIA GPU may accelerate supported FFmpeg encoders, but hardware encoding is not enabled by default. A 4 GB laptop GPU should not be assumed capable of high-resolution video diffusion.
