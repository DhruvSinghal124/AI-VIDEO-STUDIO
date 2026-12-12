# Windows Hardware and Full-Pipeline Verification

## 1. Install the project

From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[voice,audio,dev]"
```

Alternatively, the verification script can install these extras with `-InstallDependencies`.

## 2. Inspect the machine

```powershell
aivs hardware-check --out outputs/windows_hardware_report.json
```

The report includes Windows release and architecture, Python version, CPU name/logical core count, physical/available RAM, free disk space, FFmpeg/ffprobe, NVIDIA driver/GPU telemetry when available, installed optional packages, CUDA availability, Ollama API health and ComfyUI API health. It does not collect usernames, file contents, credentials or environment variables.

## 3. Run the full pipeline

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\verify_windows.ps1
```

To install the project extras as part of the same run:

```powershell
.\scripts\verify_windows.ps1 -InstallDependencies
```

To test a CUDA execution path (only after CUDA is installed and verified):

```powershell
.\scripts\verify_windows.ps1 -Device cuda
```

To run only the silent render and media checks:

```powershell
.\scripts\verify_windows.ps1 -SkipFullPipeline
```

## 4. What the script verifies

1. Collects hardware and local service diagnostics.
2. Validates the sample storyboard JSON.
3. Renders a silent storyboard MP4.
4. Runs deep technical QC for dimensions, frame rate, decode integrity, black/frozen frames and related checks.
5. Runs the full Hindi production path using Edge TTS, faster-whisper tiny-model alignment, captions, audio/video rendering and final MP4 export.
6. Runs deep final QC and checks that an audio stream exists.

The default full pipeline uses CPU for compatibility. It requires internet for Edge TTS and the initial Whisper model download. It may take several minutes on the first run. The summary is written to `outputs/windows_verification_summary.json`; detailed hardware and QC reports are saved alongside it.

## Execution boundary

GitHub Actions validates the code and its Linux render/QC smoke tests. It cannot establish the GPU, drivers, RAM, local services or performance of a particular Windows laptop. The PowerShell script must be run on the target machine; attach its JSON summary and hardware report for diagnosis. Do not mark local hardware verification complete until those reports show successful stages.
