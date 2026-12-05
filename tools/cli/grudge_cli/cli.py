"""Command-line interface for GrudgeSign ESP32-S3 hardware."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Sequence
from PIL import Image

from .protocol import (
    MockTransport,
    PySerialTransport,
    SerialLineTransport,
    push_card_bitmap,
)
from .renderer import image_to_epd_bitmap, render_text_card


def _connect(args: argparse.Namespace) -> SerialLineTransport:
    if args.mock:
        return MockTransport()
    if not args.port:
        raise SystemExit("Error: pass --port COMx (or --mock for offline simulation)")
    return PySerialTransport(args.port, baudrate=args.baud)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="grudge-cli", description="GrudgeSign USB companion CLI")
    p.add_argument("--port", help="Serial port (e.g. COM5 or /dev/ttyACM0)")
    p.add_argument("--baud", type=int, default=115200, help="Baud rate (default 115200)")
    p.add_argument("--mock", action="store_true", help="Use in-memory mock device")

    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("status", help="Query current device status")

    st = sub.add_parser("set-state", help="Set owner state")
    st.add_argument("state", choices=["PETTABLE", "BUSY", "DO_NOT_DISTURB", "DEAD"])

    sub.add_parser("forgive", help="Reset today's grudge counter to 0")

    fl = sub.add_parser("flip", help="Manually open or close plaque")
    fl.add_argument("pose", choices=["open", "close"])

    sub.add_parser("sync-time", help="Sync host UTC clock to device")

    pc = sub.add_parser("push-config", help="Push RuleConfig JSON file to device")
    pc.add_argument("config_json", type=Path)

    card = sub.add_parser("push-card", help="Render text/image and push to a card slot")
    card.add_argument("slot", help="Slot name, e.g. BUSY_2")
    card.add_argument("--title", default="别烦", help="Headline text")
    card.add_argument("--subtitle", default="", help="Subtitle text")
    card.add_argument("--kaomoji", default="", help="Kaomoji stamp")
    card.add_argument("--image", type=Path, help="Optional image file instead of text")
    card.add_argument("--invert", action="store_true", help="Black background, white text")
    card.add_argument("--no-badge", action="store_true", help="Disable live grudge badge overlay")
    card.add_argument("--out-preview", type=Path, help="Save 296x128 preview PNG locally")

    return p


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    transport = _connect(args)
    try:
        if args.command == "status":
            res = transport.send_command("status")
        elif args.command == "set-state":
            res = transport.send_command("set_state", {"state": args.state})
        elif args.command == "forgive":
            res = transport.send_command("forgive")
        elif args.command == "flip":
            res = transport.send_command("flip", {"open": args.pose == "open"})
        elif args.command == "sync-time":
            tz_min = -time.timezone // 60
            res = transport.send_command(
                "sync_time", {"epochSec": int(time.time()), "tzOffsetMin": int(tz_min)}
            )
        elif args.command == "push-config":
            cfg = json.loads(args.config_json.read_text(encoding="utf-8"))
            res = transport.send_command("set_config", {"config": cfg})
        elif args.command == "push-card":
            if args.image:
                img = Image.open(args.image)
                raw = image_to_epd_bitmap(img, dither=True)
            else:
                img = render_text_card(
                    args.title, args.subtitle, args.kaomoji, invert=args.invert
                )
                raw = image_to_epd_bitmap(img, dither=False)
            if args.out_preview:
                img.save(args.out_preview)
            res = push_card_bitmap(
                transport, args.slot, raw, show_grudge_badge=not args.no_badge
            )
        else:
            parser.error(f"Unknown command {args.command}")
            return 2

        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    finally:
        close_fn = getattr(transport, "close", None)
        if callable(close_fn):
            close_fn()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
