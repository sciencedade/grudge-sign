# Changelog

All notable changes to **GrudgeSign** are documented here.

## [1.0.0] - 2026-12-05

### Added
- **ESP32-S3 Firmware (`firmware/`)**: Non-blocking `RuleEngine` (`MATRIX` + `AUTO_ESCALATE`), `ServoChoreo` (6 motion tempers with MOSFET power cut), `HLK-LD2410C` mmWave radar binary frame parser, `AM312` PIR deep-sleep optional mod (`esp32s3_pir_battery`), `GxEPD2` 2.9" fast partial refresh + hidden anti-ghosting full refresh while folded, PackBits RLE + IEEE CRC32 NDJSON protocol.
- **WebSerial Studio (`studio/`)**: Interactive 3D 180° flip-sign simulator (zero hardware required), WebAudio piezo synth, 5 bilingual preset packs, `296×128` pixel editor with Atkinson dithering, share-poster PNG export, and live serial console.
- **Python CLI (`tools/cli/`)**: `grudge-cli` with Pillow card renderer and chunked serial upload.
- **3D-Printable CAD (`hardware/cad/`)**: Parametric `build123d` models (`base_housing`, `rear_cover`, `flip_plaque`, `desk_stand`, `door_hook_mount`, `grudge_sign_assembly`) exported as STEP + watertight STL.
