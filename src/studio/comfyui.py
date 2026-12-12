"""Local ComfyUI API adapter for optional prompt-to-background image generation.

It talks only to a loopback ComfyUI server. No cloud API or paid service is used.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


def _local_base_url(value: str) -> str:
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("ComfyUI must use a loopback URL such as http://127.0.0.1:8188.")
    return value.rstrip("/")


def build_workflow(
    checkpoint: str,
    prompt: str,
    *,
    seed: int = 12345,
    width: int = 512,
    height: int = 768,
    steps: int = 14,
    cfg: float = 5.5,
) -> dict[str, Any]:
    """Build a small SD1.5-friendly text-to-image ComfyUI API workflow."""
    if not checkpoint.strip() or not prompt.strip():
        raise ValueError("ComfyUI checkpoint and prompt are required.")
    if width < 256 or height < 256 or steps < 1 or steps > 40 or not 1 <= cfg <= 12:
        raise ValueError("Invalid ComfyUI generation settings.")
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": checkpoint}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {
            "text": "text, watermark, logo, letters, captions, blurry, low quality, distorted",
            "clip": ["1", 1],
        }},
        "4": {"class_type": "EmptyLatentImage", "inputs": {
            "width": width, "height": height, "batch_size": 1,
        }},
        "5": {"class_type": "KSampler", "inputs": {
            "seed": int(seed), "steps": steps, "cfg": cfg, "sampler_name": "euler",
            "scheduler": "normal", "denoise": 1.0, "model": ["1", 0],
            "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0],
        }},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {
            "filename_prefix": "aivs/scene_background", "images": ["6", 0],
        }},
    }


def generate_scene_background(
    prompt: str,
    output_path: str | Path,
    *,
    base_url: str = "http://127.0.0.1:8188",
    checkpoint: str | None = None,
    seed: int = 12345,
    timeout: int = 600,
) -> Path:
    """Queue a scene background, wait for ComfyUI, then save the returned image locally."""
    base = _local_base_url(base_url)
    if not checkpoint:
        with urllib.request.urlopen(f"{base}/models/checkpoints", timeout=15) as response:
            checkpoints = json.loads(response.read().decode("utf-8"))
        if not checkpoints:
            raise RuntimeError("ComfyUI has no checkpoint models installed.")
        checkpoint = str(checkpoints[0])
    workflow = build_workflow(checkpoint, prompt, seed=seed)
    request = urllib.request.Request(
        f"{base}/prompt",
        data=json.dumps({"prompt": workflow}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        queued = json.loads(response.read().decode("utf-8"))
    prompt_id = queued.get("prompt_id")
    if not prompt_id:
        raise RuntimeError(f"ComfyUI rejected the workflow: {queued}")
    deadline = time.monotonic() + timeout
    images = []
    while time.monotonic() < deadline:
        with urllib.request.urlopen(f"{base}/history/{prompt_id}", timeout=15) as response:
            history = json.loads(response.read().decode("utf-8"))
        record = history.get(prompt_id, {})
        for node in record.get("outputs", {}).values():
            images.extend(node.get("images", []))
        if images:
            break
        if record.get("status", {}).get("status_str") == "error":
            raise RuntimeError(f"ComfyUI generation failed: {record.get('status')}")
        time.sleep(2)
    if not images:
        raise TimeoutError(f"ComfyUI did not finish prompt {prompt_id} within {timeout}s.")
    image_info = images[0]
    query = urllib.parse.urlencode({
        "filename": image_info["filename"],
        "subfolder": image_info.get("subfolder", ""),
        "type": image_info.get("type", "output"),
    })
    with urllib.request.urlopen(f"{base}/view?{query}", timeout=60) as response:
        image_bytes = response.read()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(image_bytes)
    return output
