"""Windows-friendly hardware and local-service diagnostics for AI Video Studio."""

from __future__ import annotations

import ctypes
import importlib.util
import json
import platform
import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


def _command_version(command: str, args: list[str] | None = None, timeout: int = 8) -> dict[str, Any]:
    executable = shutil.which(command)
    if not executable:
        return {"available": False, "path": None, "version": None}
    try:
        completed = subprocess.run(
            [executable, *(args or ["--version"])],
            capture_output=True, text=True, timeout=timeout, check=False,
        )
        output = (completed.stdout or completed.stderr).strip().splitlines()
        return {
            "available": completed.returncode == 0,
            "path": executable,
            "version": output[0][:240] if output else None,
            "return_code": completed.returncode,
        }
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"available": False, "path": executable, "error": str(exc)}


def _memory_info() -> dict[str, Any]:
    if platform.system() == "Windows":
        class MemoryStatus(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        status = MemoryStatus()
        status.dwLength = ctypes.sizeof(MemoryStatus)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return {
                "total_gb": round(status.ullTotalPhys / (1024 ** 3), 2),
                "available_gb": round(status.ullAvailPhys / (1024 ** 3), 2),
                "used_percent": int(status.dwMemoryLoad),
            }
    try:
        import psutil
        memory = psutil.virtual_memory()
        return {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "used_percent": int(memory.percent),
        }
    except ImportError:
        return {"available": False, "detail": "Install psutil for RAM details on this OS."}


def _nvidia_info() -> dict[str, Any]:
    result = _command_version(
        "nvidia-smi",
        ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
    )
    if not result.get("available"):
        return {"available": False, "detail": "NVIDIA GPU telemetry not found; CPU rendering remains available."}
    result["gpus"] = result.get("version")
    return result


def _service_health(url: str, endpoint: str) -> dict[str, Any]:
    try:
        request = urllib.request.Request(url.rstrip("/") + endpoint, method="GET")
        with urllib.request.urlopen(request, timeout=3) as response:
            payload = response.read(512_000).decode("utf-8", errors="replace")
            return {"available": True, "http_status": response.status, "response_preview": payload[:500]}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"available": False, "error": str(exc)[:300]}


def collect_hardware_report(*, comfyui_url: str = "http://127.0.0.1:8188") -> dict[str, Any]:
    """Collect OS, CPU, memory, disk, GPU, dependencies and local AI service status."""
    disk = shutil.disk_usage(Path.cwd())
    package_names = [
        "PIL", "faster_whisper", "edge_tts", "gradio", "torch",
        "pocket_tts", "googleapiclient", "google_auth_oauthlib",
    ]
    packages = {name: importlib.util.find_spec(name) is not None for name in package_names}
    commands = {
        "ffmpeg": _command_version("ffmpeg"),
        "ffprobe": _command_version("ffprobe"),
        "ollama": _command_version("ollama"),
        "blender": _command_version("blender", ["blender", "--version"]),
        "nvidia": _nvidia_info(),
    }
    ollama = _service_health("http://127.0.0.1:11434", "/api/tags")
    comfyui = _service_health(comfyui_url, "/system_stats") if comfyui_url else {"available": False}
    try:
        import torch
        cuda = {
            "available": bool(torch.cuda.is_available()),
            "version": torch.version.cuda,
            "device_count": torch.cuda.device_count(),
            "devices": [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())],
        }
    except (ImportError, RuntimeError, OSError) as exc:
        cuda = {"available": False, "detail": str(exc)[:300]}

    required = {
        "python_3_10_plus": tuple(platform.python_version_tuple()[:2]) >= ("3", "10"),
        "ffmpeg": commands["ffmpeg"]["available"],
        "ffprobe": commands["ffprobe"]["available"],
        "pillow": packages["PIL"],
    }
    warnings = []
    if platform.system() != "Windows":
        warnings.append("This report was not collected on Windows; run it on the target Windows laptop.")
    if not commands["nvidia"]["available"]:
        warnings.append("No NVIDIA telemetry detected. Use CPU mode or install a compatible NVIDIA driver/CUDA stack.")
    if not packages["faster_whisper"]:
        warnings.append("faster-whisper is not installed; install the audio extra for speech alignment.")
    if not packages["edge_tts"] and not packages["pocket_tts"]:
        warnings.append("No supported TTS engine is installed; install the voice extra or pocket extra.")
    if not ollama["available"]:
        warnings.append("Ollama API is not reachable; local LLM story and vision reviews will be unavailable.")
    return {
        "status": "READY_FOR_SMOKE_TEST" if all(required.values()) else "SETUP_REQUIRED",
        "system": {
            "os": platform.system(),
            "os_release": platform.release(),
            "architecture": platform.machine(),
            "python": platform.python_version(),
            "cpu": platform.processor() or "Unknown",
            "logical_cpu_count": __import__("os").cpu_count(),
            "memory": _memory_info(),
            "disk_free_gb": round(disk.free / (1024 ** 3), 2),
        },
        "required_checks": required,
        "packages": packages,
        "commands": commands,
        "cuda": cuda,
        "services": {"ollama": ollama, "comfyui": comfyui},
        "warnings": warnings,
        "privacy_note": "No file contents, credentials, usernames or environment variables are collected.",
        "next_step": "Run scripts/verify_windows.ps1 from the repository root to test rendering, audio, captions and final QC.",
    }


def write_hardware_report(report: dict[str, Any], output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output
