from PIL import Image

from studio.caption_styles import draw_caption


def test_platform_safe_zone_keeps_caption_inside_reels_bottom_margin():
    image = Image.new("RGBA", (720, 1280), "#101827")
    draw_caption(image, "यह एक परीक्षण कैप्शन है", {
        "caption_style": "classic_box", "caption_position": "bottom",
        "platform_safe_zone": True,
    })
    # Caption pixels must finish above the 35% bottom UI overlay reserve.
    pixels = image.convert("RGB")
    non_background = [
        (x, y) for y in range(1280) for x in range(720)
        if pixels.getpixel((x, y)) != (16, 24, 39)
    ]
    assert non_background
    assert max(y for _, y in non_background) <= 1280 * 0.65
