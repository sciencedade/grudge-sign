"""Shared NDJSON serial transport, PackBits RLE codec, and IEEE CRC32."""

from __future__ import annotations

import base64
import json
import time
import zlib
from typing import Any, Protocol

EPD_WIDTH = 296
EPD_HEIGHT = 128
EPD_STRIDE = EPD_WIDTH // 8  # 37
RAW_BITMAP_BYTES = EPD_STRIDE * EPD_HEIGHT  # 4736


def ieee_crc32(data: bytes) -> int:
    """Compute standard IEEE 802.3 CRC32."""
    return zlib.crc32(data) & 0xFFFFFFFF


def ieee_crc32_hex(data: bytes) -> str:
    """Compute 8-char lowercase hex IEEE CRC32."""
    return f"{ieee_crc32(data):08x}"


def rle_encode(raw: bytes) -> bytes:
    """PackBits-style RLE matching firmware/lib/grudge_core/bitmap_codec.cpp."""
    if not raw:
        return b""
    out = bytearray()
    i = 0
    n = len(raw)
    while i < n:
        run = 1
        while i + run < n and run < 130 and raw[i + run] == raw[i]:
            run += 1
        if run >= 3:
            out.append(0x80 | (run - 3))
            out.append(raw[i])
            i += run
        else:
            lit_start = i
            lit_len = 0
            while i < n and lit_len < 128:
                ahead = 1
                while i + ahead < n and ahead < 3 and raw[i + ahead] == raw[i]:
                    ahead += 1
                if ahead >= 3:
                    break
                i += 1
                lit_len += 1
            out.append(lit_len - 1)
            out.extend(raw[lit_start : lit_start + lit_len])
    return bytes(out)


def rle_decode(encoded: bytes, max_out_len: int = RAW_BITMAP_BYTES) -> bytes:
    """Decode PackBits-style RLE stream with strict bounds checking."""
    out = bytearray()
    i = 0
    n = len(encoded)
    while i < n:
        ctrl = encoded[i]
        i += 1
        if ctrl & 0x80:
            count = (ctrl & 0x7F) + 3
            if i >= n:
                raise ValueError("Truncated RLE repeat byte")
            val = encoded[i]
            i += 1
            if len(out) + count > max_out_len:
                raise ValueError("RLE decoded output exceeds max_out_len")
            out.extend([val] * count)
        else:
            count = ctrl + 1
            if i + count > n:
                raise ValueError("Truncated RLE literal run")
            if len(out) + count > max_out_len:
                raise ValueError("RLE decoded output exceeds max_out_len")
            out.extend(encoded[i : i + count])
            i += count
    return bytes(out)


class SerialLineTransport(Protocol):
    """Minimal line-oriented serial transport interface."""

    def send_command(self, cmd: str, payload: dict[str, Any] | None = None) -> dict[str, Any]: ...


class PySerialTransport:
    """Real USB CDC serial transport using pyserial."""

    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 3.0) -> None:
        import serial  # type: ignore

        self._ser = serial.Serial(port, baudrate=baudrate, timeout=timeout)
        self._next_id = 1
        time.sleep(0.1)

    def close(self) -> None:
        self._ser.close()

    def send_command(self, cmd: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        req_id = self._next_id
        self._next_id += 1
        msg: dict[str, Any] = {"id": req_id, "cmd": cmd}
        if payload:
            msg.update(payload)
        line = json.dumps(msg, ensure_ascii=False) + "\n"
        self._ser.write(line.encode("utf-8"))
        self._ser.flush()

        deadline = time.monotonic() + 4.0
        while time.monotonic() < deadline:
            raw = self._ser.readline()
            if not raw:
                continue
            text = raw.decode("utf-8", errors="replace").strip()
            if not text:
                continue
            try:
                obj = json.loads(text)
            except json.JSONDecodeError:
                continue
            if obj.get("id") == req_id:
                if not obj.get("ok"):
                    raise RuntimeError(f"{obj.get('error')}: {obj.get('message')}")
                return obj
        raise TimeoutError(f"Timed out waiting for response to {cmd}")


class MockTransport:
    """In-memory device mock for offline testing and `--mock` CLI demos."""

    def __init__(self) -> None:
        self.state = "BUSY"
        self.grudge_count = 0
        self.plaque_open = False
        self.config: dict[str, Any] = {
            "mode": "MATRIX",
            "restingPose": "AMBUSH",
            "triggerDistanceCm": 120,
            "dwellMs": 1200,
        }
        self.cards: dict[str, bytes] = {}
        self._active_upload: dict[str, Any] | None = None

    def send_command(self, cmd: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        p = payload or {}
        if cmd == "ping":
            return {"ok": True, "cmd": "ping", "version": "1.0.0", "board": "mock-esp32s3"}
        if cmd == "status":
            return {
                "ok": True,
                "cmd": "status",
                "state": self.state,
                "grudgeCount": self.grudge_count,
                "plaqueOpen": self.plaque_open,
            }
        if cmd == "set_state":
            self.state = str(p["state"])
            return {"ok": True, "cmd": "set_state", "state": self.state}
        if cmd == "forgive":
            self.grudge_count = 0
            return {"ok": True, "cmd": "forgive", "grudgeCount": 0}
        if cmd == "flip":
            self.plaque_open = bool(p["open"])
            return {"ok": True, "cmd": "flip", "plaqueOpen": self.plaque_open}
        if cmd == "sync_time":
            return {"ok": True, "cmd": "sync_time", "epochSec": p.get("epochSec")}
        if cmd == "get_config":
            return {"ok": True, "cmd": "get_config", "config": self.config}
        if cmd == "set_config":
            self.config.update(p.get("config", {}))
            return {"ok": True, "cmd": "set_config", "config": self.config}
        if cmd == "card_begin":
            self._active_upload = {
                "slot": p["slot"],
                "crc32": p["crc32"],
                "rleLen": p["rleLen"],
                "buf": bytearray(),
            }
            return {"ok": True, "cmd": "card_begin", "slot": p["slot"]}
        if cmd == "card_chunk":
            assert self._active_upload is not None
            self._active_upload["buf"].extend(base64.b64decode(p["data"]))
            return {"ok": True, "cmd": "card_chunk"}
        if cmd == "card_commit":
            assert self._active_upload is not None
            rle = bytes(self._active_upload["buf"])
            raw = rle_decode(rle, RAW_BITMAP_BYTES)
            actual_crc = ieee_crc32_hex(raw)
            if actual_crc != self._active_upload["crc32"]:
                raise RuntimeError("CRC_MISMATCH")
            self.cards[self._active_upload["slot"]] = rle
            self._active_upload = None
            return {"ok": True, "cmd": "card_commit", "crc32": actual_crc}
        if cmd == "list_cards":
            return {"ok": True, "cmd": "list_cards", "cards": sorted(self.cards.keys())}
        raise ValueError(f"Unknown mock command: {cmd}")


def push_card_bitmap(
    transport: SerialLineTransport,
    slot: str,
    raw_bitmap: bytes,
    show_grudge_badge: bool = True,
) -> dict[str, Any]:
    """Compress raw 4736-byte bitmap and upload it in chunks with CRC32 verification."""
    if len(raw_bitmap) != RAW_BITMAP_BYTES:
        raise ValueError(f"Expected {RAW_BITMAP_BYTES} bytes, got {len(raw_bitmap)}")
    rle = rle_encode(raw_bitmap)
    crc = ieee_crc32_hex(raw_bitmap)
    transport.send_command(
        "card_begin",
        {
            "slot": slot,
            "rawLen": RAW_BITMAP_BYTES,
            "rleLen": len(rle),
            "crc32": crc,
            "showGrudgeBadge": show_grudge_badge,
        },
    )
    chunk_size = 384
    seq = 0
    for off in range(0, len(rle), chunk_size):
        chunk = rle[off : off + chunk_size]
        transport.send_command(
            "card_chunk",
            {
                "slot": slot,
                "seq": seq,
                "data": base64.b64encode(chunk).decode("ascii"),
            },
        )
        seq += 1
    return transport.send_command("card_commit", {"slot": slot})
