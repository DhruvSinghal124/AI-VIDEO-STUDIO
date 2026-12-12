import pytest

from studio.comfyui import _local_base_url, build_workflow


def test_comfyui_workflow_uses_low_vram_dimensions_and_checkpoint():
    workflow = build_workflow("sd15.safetensors", "A quiet Indian hostel corridor", seed=7)
    assert workflow["1"]["inputs"]["ckpt_name"] == "sd15.safetensors"
    assert workflow["4"]["inputs"] == {"width": 512, "height": 768, "batch_size": 1}
    assert workflow["5"]["inputs"]["steps"] == 14
    assert workflow["7"]["class_type"] == "SaveImage"


@pytest.mark.parametrize("url", ["https://example.com", "http://192.168.1.10:8188", "ftp://localhost"])
def test_comfyui_rejects_non_loopback_urls(url):
    with pytest.raises(ValueError, match="loopback"):
        _local_base_url(url)


def test_comfyui_requires_checkpoint_and_prompt():
    with pytest.raises(ValueError, match="checkpoint and prompt"):
        build_workflow("", "scene")
