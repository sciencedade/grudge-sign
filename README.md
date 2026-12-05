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

## SolidWorks 2022 Realistic Assembly & CAD Renders

Modeled part-by-part in **SolidWorks 2022** with datasheet-accurate multi-body electronics (`ESP32-S3-DevKitC-1`, `HLK-LD2410C`, `MG90S` metal-gear servo + horn, `Waveshare 2.9" E-Ink V2`, tactile switches, `12 mm` buzzer, `1000 µF` capacitor, `AO3400` MOSFET, `M2`/`M2.5`/`M3` fasteners) and verified with **0 interferences** across `Open_180`, `Closed_0`, and `Door_Mount` assemblies via SolidWorks `InterferenceDetectionManager`.

| 180° Deployed Assembly (Isometric) | 0° Closed Ambush Pose | Internal Exploded View |
| :---: | :---: | :---: |
| ![SolidWorks 180° Open Assembly](docs/images/sw_01_open_iso.png) | ![SolidWorks 0° Closed Assembly](docs/images/sw_02_closed_iso.png) | ![SolidWorks Internal Exploded View](docs/images/sw_03_internal_exploded.png) |

| Section Cutaway (`X = 0` Radar Chin & Bay) | Rear Door-Hook Dovetail Assembly |
| :---: | :---: |
| ![SolidWorks Section Cutaway](docs/images/sw_04_section_cutaway.png) | ![SolidWorks Door Mount Rear View](docs/images/sw_05_door_mount_rear.png) |

- **Unobstructed 24 GHz RF Chin**: `HLK-LD2410C` sits inside the lower front chin (`Z = 2..20 mm`) behind a `1.4 mm` PLA window—completely clear of the E-Ink PCB's copper ground plane.
- **Universal Dovetail Mount**: Slide onto `04_Desk_Stand` (`12°` desk stand) or swap in seconds to `05_Door_Hook_Mount` (3M VHB + keyhole slots + lanyard eyelet) for doors.
- **Full Native SolidWorks + Neutral Exports (`hardware/solidworks/`)**: Includes 18 `.SLDPRT` parts, 4 `.SLDASM` assemblies, AP214 `.STEP` ([GrudgeSign_Full_Assembly.step](hardware/solidworks/exports/GrudgeSign_Full_Assembly.step)), 5 watertight `.STL` files (`200×200 mm` FDM bed ready, `0.2 mm` layer), and reproducible COM automation scripts.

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
│   ├── solidworks/     # SolidWorks 2022 multi-body .SLDPRT/.SLDASM, AP214 .STEP, STLs & COM scripts
│   ├── cad/            # Parametric build123d CAD sources, validated STEP & watertight STLs
│   └── wiring/         # Diagram generator script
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
