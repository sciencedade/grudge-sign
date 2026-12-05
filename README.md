<p align="center">
  <img src="docs/images/hero_banner.svg" alt="GrudgeSign Hero Banner" width="100%" />
</p>

<div align="center">

# GrudgeSign · 记仇翻牌

**An open-source 180° electromechanical E-Ink anti-social door & desk plaque with 24 GHz mmWave radar, expressive servo choreography, a daily grudge engine, and zero-install WebSerial Studio.**

[English](README.md) · [简体中文](README.zh-CN.md)

[![Tests](https://img.shields.io/badge/Tests-C%2B%2B17_%7C_Vitest_%7C_Pytest-10B981?style=flat-square)](docs/github-workflows/ci.yml)
[![Live WebSerial Studio](https://img.shields.io/badge/Live_3D_Studio-Try_In_Browser-FF4D2E?style=flat-square&logo=googlechrome&logoColor=white)](https://sciencedade.github.io/grudge-sign/)
[![License: MIT](https://img.shields.io/badge/License-MIT-171717.svg?style=flat-square)](LICENSE)
[![ESP32-S3](https://img.shields.io/badge/MCU-ESP32--S3-0EA5E9?style=flat-square)](firmware/platformio.ini)
[![BOM Cost](https://img.shields.io/badge/BOM-~%2417_(¥120)-10B981?style=flat-square)](docs/bom-and-wiring.md)

### 👉 [**Launch Interactive 3D Virtual Flip Simulator & Card Studio (Zero Hardware Needed!)**](https://sciencedade.github.io/grudge-sign/)

</div>

---

## Why GrudgeSign?

Put it on your **office desk** or hang it on your **dorm / studio door**.

- **Ambush 180° Flip Choreography**: By default, the plaque rests face-down (`0°`), showing a minimalist matte backplate. When someone approaches and lingers in front of the **24 GHz mmWave radar**, a metal-gear servo snaps or eases the 2.9" E-Ink wing `180°` upright to reveal your mood (`可撸 Pettable` / `在忙 Busy` / `别烦 DND` / `已死 Dead`). When they leave, it folds shut and silently performs full-screen E-Ink anti-ghosting refreshes face-down so visitors never see an ugly E-Ink flash.
- **Daily Grudge Engine ("记仇小本本")**: Corridor passersby are ignored via configurable **distance gating** and **dwell filtering** (`1.2 s` default). Real interruptions increment today's grudge counter, progressively mutating the E-Ink sub-caption, kaomoji, servo temper (`GENTLE → BRISK → SLAM → JITTER → FLOP_DEAD`), and passive piezo melody—even forcing **`已死 (DEAD)`** when your patience runs out. Resets automatically at midnight.
- **Zero-Install WebSerial Studio + Python CLI**: Plug in via USB-C in Chrome/Edge to edit arbitrary CJK/English cards, dither images with Atkinson 1-bit dithering, tweak grudge thresholds, export shareable posters, or use `grudge-cli` from the terminal.

---

## SolidWorks 2022 Realistic Assembly & V2 Pocket-Monolith Redesign

Modeled part-by-part in **SolidWorks 2022** with datasheet-accurate multi-body electronics (`ESP32-S3-DevKitC-1`, `HLK-LD2410C`, `MG90S` metal-gear servo + horn, `Waveshare 2.9" E-Ink V2`, side tactile switches, `12 mm` buzzer, `1000 µF` capacitor, `AO3400` MOSFET, `M2`/`M2.5×4`/`M3×8`/`M3×14` fasteners) and verified with **0 interferences** across `Open_180`, `Closed_0`, and `Door_Mount` assemblies via SolidWorks `InterferenceDetectionManager`.

Compared to V1 (`152 × 83 × 30 mm`), **V2 Pocket-Monolith** shrinks the chassis to **`126 × 57 × 21.5 mm`** (`38.4 mm` center height, `5.6 mm` minimal right ear, `1.8 mm` ultra-slim E-Ink wing bezels), cutting total 3D-printable plastic volume by **65.2%** (`244,300 → 84,912 mm³`) while dramatically raising visual screen-to-body ratio (**[V1 vs V2 Redesign Notes](docs/v2-pocket-monolith.md)**).

| 180° Deployed Assembly (V2 Iso) | 0° Closed Ambush Pose | Front Elevation (High Screen Ratio) |
| :---: | :---: | :---: |
| ![SolidWorks V2 180° Open](docs/images/sw_v2_01_open_iso.png) | ![SolidWorks V2 0° Closed](docs/images/sw_v2_02_closed_iso.png) | ![SolidWorks V2 Front Elevation](docs/images/sw_v2_06_front_elevation_open.png) |

| Internal Exploded View | `X = 0` Section Cutaway | Rear Door-Hook Dovetail |
| :---: | :---: | :---: |
| ![SolidWorks V2 Internal Exploded](docs/images/sw_v2_03_internal_exploded.png) | ![SolidWorks V2 Section Cutaway](docs/images/sw_v2_04_section_cutaway.png) | ![SolidWorks V2 Door Mount Rear](docs/images/sw_v2_05_door_mount_rear.png) |

![V1 vs V2 Size & Screen Ratio Comparison](docs/images/v1_vs_v2_comparison.png)

- **Radar Under Left Grip (Zero Chin Bloat)**: `HLK-LD2410C` moves into the lower-left grip (`X = -60.6..-38.6 mm`) behind a `1.2 mm` PLA RF window—100% laterally offset from the closed `0°` E-Ink wing (`X = -36.7..+56.9 mm`) so 24 GHz waves remain completely unobstructed.
- **Universal Dovetail Mount**: Slide onto the compact `64 × 42 mm` matte-graphite `04_Desk_Stand` or swap in seconds to `05_Door_Hook_Mount` (3M VHB + keyhole slots + lanyard eyelet).
- **Wireless Door-Battery Edition (`hardware/solidworks_battery/`)**: Want zero cables on a door for **~60–220 days** per charge? Build the `AM312 PIR + 103450 2000mAh LiPo` edition (`126 × 57 × 29.5 mm`, integral `1.5 mm` anti-puncture partition, `~53 µA` deep sleep, `4× Ø5×1.5 mm` hidden N35 door-slam magnets) — **[Full Battery Guide & CAD](docs/door-battery-mod.md)**.
- **Full Native SolidWorks + Neutral Exports (`hardware/solidworks/`)**: Includes 18 `.SLDPRT` parts, 4 `.SLDASM` assemblies, AP214 `.STEP` ([GrudgeSign_V2_Full_Assembly.step](hardware/solidworks/exports/GrudgeSign_V2_Full_Assembly.step)), 5 watertight `.STL` files (`84,912 mm³` total), and reproducible COM automation scripts.

---

## Architecture & Wiring

![System Architecture Flow](docs/images/architecture_flow.svg)

<details>
<summary><b>Click to view Full ESP32-S3 Wiring Schematic & Safe Pinout (BOM ~$17)</b></summary>

![Wiring Schematic](docs/images/wiring_diagram.svg)

Full itemized shopping list, decoupling capacitor notes (`1000 µF` anti-brownout), and assembly guide: **[docs/bom-and-wiring.md](docs/bom-and-wiring.md)**.
Want wireless battery life on a door? See the **AM312 PIR + LiPo Deep-Sleep Mod**: **[docs/door-battery-mod.md](docs/door-battery-mod.md)**.

</details>

---

## 5 Built-In Bilingual Persona Packs

1. **Anti-Social Classic (`社恐默认套餐`)**: `可撸 → 在忙 → 别烦 → 已死`
2. **Dev Crunch Survival (`程序员保命套餐`)**: `需求可谈 → 在修 Bug → 别动鼠标 → 已删库跑路`
3. **Cat Boss Edition (`猫主子营业套餐`)**: `准许吸猫 → 正在舔毛 → 哈气警告 → 本喵已死勿cue`
4. **Finals Week Dorm (`宿舍考试周套餐`)**: `可带饭 → 极限预习 → 禁止外放 → 复习已死`
5. **WFH On-Air Studio (`远程居家办公套餐`)**: `未开麦 → 正在开会 → 勿入书房 → 今日闭麦`

---

## Quickstart

### 1. Try Immediately in Your Browser (No Hardware)
Open **[GrudgeSign Live Studio](https://sciencedade.github.io/grudge-sign/)** or run locally:
```bash
cd studio
npm install
npm run dev
```

### 2. Flash ESP32-S3 Firmware
```bash
cd firmware
# Standard USB-C + HLK-LD2410C 24GHz mmWave Radar build:
pio run -e esp32s3_radar -t upload

# Optional wireless AM312 PIR + LiPo Deep-Sleep build:
pio run -e esp32s3_pir_battery -t upload
```

### 3. Control from Terminal via Python CLI (`grudge-cli`)
```bash
cd tools/cli
pip install -e .
grudge-cli --port COM5 status
grudge-cli --port COM5 push-card DO_NOT_DISTURB_2 --title "别烦" --subtitle "正在改Bug" --kaomoji "(╬ಠ益ಠ)"
grudge-cli --mock status   # Offline simulation without hardware
```

---

## Repository Structure

```text
grudge-sign/
├── firmware/           # PlatformIO ESP32-S3 firmware + portable C++17 grudge_core & tests
├── studio/             # Vite + React + TS WebSerial Studio & 3D Virtual Flip Simulator
├── tools/cli/          # Python grudge-cli companion & Pillow 296x128 renderer
├── hardware/
│   ├── solidworks/         # SolidWorks 2022 USB Radar V2 Pocket-Monolith CAD, STEP, STLs & renders
│   ├── solidworks_battery/ # SolidWorks 2022 Wireless Battery Edition CAD (103450 + AM312 + magnets)
│   ├── cad/                # Parametric build123d CAD sources, validated STEP & watertight STLs
│   └── wiring/             # SVG schematic generator script
└── docs/               # Protocol spec, BOM & wiring, battery mod, architecture & assets
```

---

## Roadmap & Contributing

- [x] `v1.0`: 180° Flip CAD (STEP/STL), ESP32-S3 Firmware, WebSerial Studio + 3D Sim, Python CLI
- [ ] `v1.1`: Optional Wi-Fi NTP + Webhook notification (Feishu / Discord / Slack alert on tier 3 grudge)
- [ ] `v1.2`: Community Card Pack gallery & KiCad carrier PCB

Made a funny card pack? **[Submit a Card Pack Issue](.github/ISSUE_TEMPLATE/card_pack_submission.yml)** or read **[CONTRIBUTING.md](CONTRIBUTING.md)**.

## License

[MIT](LICENSE) © GrudgeSign Contributors
