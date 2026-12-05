"""Tests for GrudgeSign Python CLI & canonical cross-language RLE/CRC32 parity."""

from __future__ import annotations

from pathlib import Path
from grudge_cli.cli import main
from grudge_cli.protocol import (
    RAW_BITMAP_BYTES,
    MockTransport,
    ieee_crc32_hex,
    push_card_bitmap,
    rle_decode,
    rle_encode,
)
from grudge_cli.renderer import image_to_epd_bitmap, render_text_card


def test_canonical_rle_and_crc32_parity() -> None:
    raw = bytes.fromhex("ffffffffff00aa5500000000")
    expected_rle = bytes.fromhex("82ff0200aa558100")
    rle = rle_encode(raw)
    assert rle == expected_rle
    assert rle_decode(rle, 64) == raw
    assert ieee_crc32_hex(raw) == "91c08b2a"


def test_renderer_and_mock_upload(tmp_path: Path) -> None:
    img = render_text_card("别烦", "正在改Bug", "(╬ಠ益ಠ)")
    assert img.size == (296, 128)
    raw = image_to_epd_bitmap(img)
    assert len(raw) == RAW_BITMAP_BYTES

    mock = MockTransport()
    res = push_card_bitmap(mock, "DO_NOT_DISTURB_2", raw)
    assert res["ok"] is True
    assert "DO_NOT_DISTURB_2" in mock.cards

    preview = tmp_path / "preview.png"
    rc = main(
        [
            "--mock",
            "push-card",
            "BUSY_1",
            "--title",
            "在忙",
            "--out-preview",
            str(preview),
        ]
    )
    assert rc == 0
    assert preview.exists()
    assert preview.stat().st_size > 100
