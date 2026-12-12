from PIL import Image

from studio.character_assets import create_character_assets


def test_character_asset_generator_creates_transparent_reusable_parts(tmp_path):
    assets = create_character_assets(tmp_path, "character_female")
    assert {"body", "left_upper", "left_forearm", "right_upper", "right_forearm", "mouth_closed", "mouth_open", "blink", "visemes", "expressions"} <= assets.keys()
    for key in ("body", "left_upper", "left_forearm", "right_upper", "right_forearm", "mouth_closed", "mouth_open", "blink"):
        image = Image.open(assets[key])
        assert image.mode == "RGBA"
        assert image.getchannel("A").getbbox() is not None
    assert set(assets["visemes"]) == set("ABCDEFGHX")
    assert set(assets["expressions"]) == {"neutral", "warm", "sad", "suspense", "excited", "angry", "comedic"}
    for path in assets["expressions"].values():
        image = Image.open(path)
        assert image.mode == "RGBA"
        assert image.getchannel("A").getbbox() is not None


def test_character_asset_generator_rejects_unknown_role(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="Unknown character role"):
        create_character_assets(tmp_path, "alien")
