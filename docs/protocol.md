# GrudgeSign USB Serial Protocol Specification (`v1.0`)

All communication between the ESP32-S3 firmware (`firmware/`), WebSerial Studio (`studio/`), and Python CLI (`tools/cli/`) uses **NDJSON (Newline-Delimited JSON)** over USB CDC serial at `115200` baud (`8N1`, `\n` line terminator, max line length `2048` bytes).

---

## 1. Framing & Error Resilience

- Every request is a single-line JSON object terminated by `\n`.
- An optional integer or string `"id"` field is echoed back in the corresponding `"ok"` / `"error"` response so callers can correlate concurrent or queued requests.
- Asynchronous device events omit `"id"` and carry `"evt": "<name>"`.
- Firmware rejects malformed JSON, NaN/Inf numbers, out-of-range parameters, or lines exceeding `2048` bytes, discarding until the next `\n` without blocking.

---

## 2. Commands (Host -> Device)

| `cmd` | Payload Fields | Response / Effect |
|-------|----------------|-------------------|
| `ping` | — | `{"ok":true,"cmd":"ping","version":"1.0.0","board":"esp32s3"}` |
| `status` | — | Full device snapshot (`state`, `mode`, `restingPose`, `grudgeCount`, `effectiveState`, `grudgeTier`, `plaqueOpen`, `distanceCm`, `muted`, `date`, `uptimeMs`, `partialRefreshCount`) |
| `set_state` | `"state": "PETTABLE"\|"BUSY"\|"DO_NOT_DISTURB"\|"DEAD"` | Updates owner's selected state and refreshes active card |
| `forgive` | — | Resets today's `grudgeCount` to `0`, resets tier, plays gentle acknowledge tone |
| `flip` | `"open": bool`, `"temper"?: TemperName` | Manually opens (`180°`) or closes (`0°`) the plaque |
| `sync_time` | `"epochSec": int`, `"tzOffsetMin"?: int` | Syncs device wall clock for midnight grudge rollover |
| `get_config` | — | Returns complete `RuleConfig` JSON |
| `set_config` | `"config": RuleConfig` | Validates, applies, and persists `RuleConfig` to LittleFS |
| `card_begin` | `"slot": string`, `"rawLen": 4736`, `"rleLen": int`, `"crc32": "HEX8"`, `"showGrudgeBadge"?: bool` | Allocates chunk upload session for card slot (e.g. `"BUSY_2"`) |
| `card_chunk` | `"slot": string`, `"seq": int`, `"data": "<base64>"` | Appends decoded RLE bytes (<= 512 raw RLE bytes per chunk) |
| `card_commit` | `"slot": string` | Verifies length + IEEE CRC32 against uncompressed `4736`-byte bitmap, writes to `/cards/<slot>.rle` |
| `list_cards` | — | Returns array of stored card slots and sizes |
| `delete_card` | `"slot": string` | Deletes custom card bitmap (reverts slot to built-in fallback) |
| `sim_approach` | `"present": bool`, `"distanceCm": int` | Optional hardware test command to inject a simulated radar frame |

---

## 3. Asynchronous Events (Device -> Host)

- **`telemetry`** (periodic ~5 Hz when connected or on change):
  ```json
  {"evt":"telemetry","distanceCm":48,"present":true,"dwellProgress":0.65,"plaqueOpen":true,"grudgeCount":3,"state":"BUSY","effectiveState":"BUSY","grudgeTier":2}
  ```
- **`grudge`** (emitted whenever a disturbance increments today's grudge counter):
  ```json
  {"evt":"grudge","grudgeCount":4,"grudgeTier":2,"effectiveState":"DO_NOT_DISTURB","temper":"SLAM","timestamp":1796452800}
  ```

---

## 4. `296×128` 1-Bit Monochrome Bitmap Codec (RLE + IEEE CRC32)

All three implementations (`firmware/lib/grudge_core/bitmap_codec.cpp`, `studio/src/protocol/bitmapCodec.ts`, `tools/cli/grudge_cli/protocol.py`) MUST implement the exact same binary encoding.

### 4.1 Raw Pixel Buffer Format
- Dimensions: `WIDTH = 296`, `HEIGHT = 128`
- Byte stride: `296 / 8 = 37` bytes/row
- Total uncompressed bytes: `37 * 128 = 4736` bytes (`RAW_BITMAP_BYTES`)
- Bit ordering: Row-major (`y = 0..127`), left-to-right (`x = 0..295`), **MSB-first** within each byte (`bit = 7 - (x & 7)`).
- Polarity (matching GxEPD2): `1` = white paper, `0` = black ink.

### 4.2 PackBits-Style Byte-Run RLE
Encode a byte stream `src[0..N-1]`:
- If at least `3` consecutive identical bytes start at `i`:
  - Emit control byte `0x80 | (runLen - 3)` where `3 <= runLen <= 130`, followed by `1` data byte `src[i]`.
- Otherwise collect up to `128` bytes into a literal run (stopping before any run of `>= 3` identical bytes):
  - Emit control byte `(litLen - 1)` (`0x00..0x7F`) where `1 <= litLen <= 128`, followed by `litLen` literal bytes.

Decoding checks bounds strictly: decoded length MUST equal `4736` bytes.

### 4.3 IEEE 802.3 CRC32
- Standard reflected polynomial `0xEDB88320`, initial `0xFFFFFFFF`, final XOR `0xFFFFFFFF`, computed over the **uncompressed** `4736`-byte raw buffer (or any test byte array) and formatted as 8 lowercase hex characters (`"%08x"`).

### 4.4 Canonical Cross-Language Test Vector
- Input bytes (hex, length `12`):
  `ff ff ff ff ff 00 aa 55 00 00 00 00`
- Expected PackBits RLE bytes (hex, length `8`):
  `82 ff 02 00 aa 55 81 00`
  - Run of 5 × `0xff` → `0x80 + (5 - 3) = 0x82`, `0xff`
  - Literal of 3 bytes `[0x00, 0xaa, 0x55]` → `3 - 1 = 0x02`, `0x00`, `0xaa`, `0x55`
  - Run of 4 × `0x00` → `0x80 + (4 - 3) = 0x81`, `0x00`
- Expected IEEE CRC32 of the `12`-byte input: `91c08b2a` (verified identically by unit tests in C++, TypeScript, and Python).

Let's verify that exact CRC32 value programmatically when running our tests so all three suites lock to the identical integer!
