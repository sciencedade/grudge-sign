"""Pillow 296x128 1-bit monochrome card renderer for GrudgeSign CLI."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from .protocol import EPD_HEIGHT, EPD_STRIDE, EPD_WIDTH, RAW_BITMAP_BYTES


def _load_font(size: int, font_path: str | None = None) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        font_path,
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for cand in candidates:
        if cand and Path(cand).exists():
            try:
                return ImageFont.truetype(cand, size)
            except OSError:
                continue
    return ImageFont.load_default()


def render_text_card(
    title: str,
    subtitle: str = "",
    kaomoji: str = "",
    invert: bool = False,
    font_path: str | None = None,
) -> Image.Image:
    """Render a crisp 296x128 1-bit Pillow image."""
    bg = 0 if invert else 255
    fg = 255 if invert else 0
    img = Image.new("L", (EPD_WIDTH, EPD_HEIGHT), color=bg)
    draw = ImageDraw.Draw(img)

    draw.rectangle([4, 4, EPD_WIDTH - 5, EPD_HEIGHT - 5], outline=fg, width=2)
    draw.rectangle([8, 8, EPD_WIDTH - 9, EPD_HEIGHT - 9], outline=fg, width=1)

    title_font = _load_font(34 if len(title) <= 4 else 24, font_path)
    sub_font = _load_font(14, font_path)
    kao_font = _load_font(16, font_path)

    draw.text((16, 28), title, fill=fg, font=title_font)
    if kaomoji:
        draw.text((196, 38), kaomoji, fill=fg, font=kao_font)
    draw.line([(16, 78), (EPD_WIDTH - 16, 78)], fill=fg, width=1)
    if subtitle:
        draw.text((16, 88), subtitle, fill=fg, font=sub_font)
    return img


def image_to_epd_bitmap(img: Image.Image, dither: bool = False) -> bytes:
    """Pack an image into 4736 MSB-first 1-bit bytes (1=white, 0=black)."""
    resized = img.convert("L").resize((EPD_WIDTH, EPD_HEIGHT), Image.Resampling.LANCZOS)
    if dither:
        mono = resized.convert("1", dither=Image.Dither.FLOYDSTEINBERG)
    else:
        mono = resized.point(lambda p: 255 if p >= 145 else 0, mode="1")

    pixels = mono.load()
    buf = bytearray(RAW_BITMAP_BYTES)
    for y in range(EPD_HEIGHT):
        for x in range(EPD_WIDTH):
            if pixels[x, y] != 0:
                buf[y * EPD_STRIDE + (x >> 3)] |= 0x80 >> (x & 7)
    return bytes(buf)
