# Bill of Materials (BOM), Wiring & 3D Print Assembly Guide

> **Estimated Total Cost**: ~¥118 CNY / ~$17 USD (single unit using off-the-shelf modules, zero SMD soldering required).

---

## 1. Complete Itemized BOM

| # | Component | Specification / Model | Qty | Est. Cost (CNY / USD) | Notes |
|---|-----------|-----------------------|-----|------------------------|-------|
| 1 | MCU Board | **ESP32-S3-DevKitC-1** (N8R2 or N16R8) | 1 | ¥24 / $3.40 | Native USB-C CDC, 8MB+ Flash for LittleFS cards |
| 2 | E-Ink Display | **Waveshare 2.9" E-Paper Module (V2)** (`296×128`, B/W, GDEY029T94, SPI) | 1 | ¥48 / $6.80 | ~0.4s fast partial refresh, 3.3V logic |
| 3 | mmWave Radar | **HLK-LD2410C** 24GHz Presence Radar Module (with 5-pin cable) | 1 | ¥13 / $1.80 | Mounted in unobstructed lower chin behind 1.4mm PLA |
| 4 | Micro Servo | **MG90S** (180° metal-gear) or **MG92B** | 1 | ¥10 / $1.40 | Metal gear handles `SLAM` / `JITTER` tempers cleanly |
| 5 | Power MOSFET | **AO3400** (N-MOS) or **SI2301** (P-MOS) module / SOT-23 breakout | 1 | ¥2 / $0.30 | Cuts servo idle current & prevents boot twitch |
| 6 | Decoupling Caps | `1000 µF / 10V` electrolytic + `100 nF (0.1 µF)` ceramic | 1+1 | ¥1 / $0.15 | **Mandatory** across 5V servo bus to prevent brownouts |
| 7 | Tactile Switches | `6×6×7 mm` 2/4-pin momentary push buttons | 2 | ¥1 / $0.15 | `BTN_STATE` (cycle state) & `BTN_ACTION` (flip/forgive) |
| 8 | Passive Buzzer | `12×9.5 mm` 5V/3.3V **passive** piezo buzzer (NOT active!) | 1 | ¥2 / $0.25 | Driven by LEDC PWM on GPIO13 |
| 9 | Fasteners | `M3×8 mm` ×4, `M3×14 mm` ×1 (right hinge pivot), `M2.5×4 mm` ×4, `M2×6 mm` ×2 | 1 set | ¥3 / $0.45 | Self-tapping into PLA pilot holes |
| 10 | 3D Printed Parts | ~85 cm³ Bone Matte / Graphite PLA+ (`65.2%` smaller V2 Pocket-Monolith) | 5 parts | ¥8 / $1.10 | Housing, Rear Cover, Slim Flip Plaque, Compact Desk Stand, Door Hook |
| 11 | Mounting & Cable | Thin `USB-C` right-angle cable (2m) + `3M VHB` tape (for door mount) | 1 | ¥4 / $0.60 | Power + WebSerial studio editing |

---

## 2. Verified Safe GPIO Pinout Table

![GrudgeSign Wiring Diagram](images/wiring_diagram.svg)

| Subsystem | Signal | ESP32-S3 GPIO | Direction | Notes |
|-----------|--------|---------------|-----------|-------|
| **2.9" E-Ink (SPI)** | `VCC` / `GND` | `3V3` / `GND` | Power | Waveshare V2 supports 3.3V directly |
| | `DIN (MOSI)` | `GPIO11` | Out | SPI2 MOSI |
| | `CLK (SCK)` | `GPIO12` | Out | SPI2 SCK |
| | `CS` | `GPIO10` | Out | Chip Select |
| | `DC` | `GPIO9` | Out | Data / Command |
| | `RST` | `GPIO8` | Out | Reset |
| | `BUSY` | `GPIO7` | In | Busy input |
| **HLK-LD2410C Radar** | `VCC` / `GND` | `5V VBUS` / `GND` | Power | Requires 5V supply (~80 mA) |
| | `TX` | `GPIO18` (`RX1`) | In | Radar TX -> ESP32 RX |
| | `RX` | `GPIO17` (`TX1`) | Out | Radar RX <- ESP32 TX |
| | `OUT` | `GPIO16` | In | Fallback presence digital pin |
| **MG90S Servo** | `VCC+` | `5V VBUS` | Power | **Never use 3V3!** Put `1000µF + 0.1µF` across 5V-GND |
| | `GND` | via MOSFET Drain/Source | Power | Low-side `AO3400` switch (or direct GND if omitted) |
| | `PWM` | `GPIO15` | Out | 50 Hz LEDC (`500–2500 µs`) |
| | `PWR_EN` | `GPIO14` | Out | Gate of AO3400 + 10kΩ pull-down to GND |
| **Buttons** | `BTN_STATE` | `GPIO5` | In | Active LOW to GND (`INPUT_PULLUP`) |
| | `BTN_ACTION` | `GPIO6` | In | Active LOW to GND (`INPUT_PULLUP`) |
| **Passive Buzzer** | `Piezo+` | `GPIO13` | Out | LEDC PWM tone; `Piezo-` -> `GND` |
| **Optional PIR Mod** | `AM312 OUT` | `GPIO4` | In | RTC wakeup GPIO (`esp32s3_pir_battery` env) |

> [!WARNING]
> **Avoid Servo Brownout Resets**: An MG90S stalls at ~0.8–1.2A during a `SLAM` reversal. Always power it from the **5V VBUS rail**, solder a **1000 µF electrolytic + 0.1 µF ceramic capacitor** directly across the servo power leads, and keep a solid common GND across ESP32-S3, radar, and servo.

---

## 3. 3D Printing Parameters (FDM / 0.4 mm Nozzle · V2 Pocket-Monolith)

SolidWorks 2022 V2 watertight STLs live in `hardware/solidworks/exports/stl/` (`01_Base_Housing.STL` .. `05_Door_Hook_Mount.STL`, `84,912 mm³` total, 0 interferences verified), alongside `hardware/solidworks/exports/GrudgeSign_V2_Full_Assembly.step`. See [v2-pocket-monolith.md](v2-pocket-monolith.md) for full V1 vs V2 dimensional gains.

| Part File (`hardware/solidworks/exports/stl/`) | Orientation | Layer Height | Perimeters | Infill | Supports |
|----------------------------------------------|-------------|--------------|------------|--------|----------|
| `01_Base_Housing.STL` | Front face (`Z=21.5`) down on bed | 0.20 mm | 4 walls | 20% Gyroid | Minimal (tree supports for servo bore only) |
| `02_Rear_Cover.STL` | Flat inner face (`Z=0`) on bed | 0.20 mm | 4 walls | 25% | None |
| `03_Flip_Plaque.STL` | Matte backplate (`Z=+15.2`) down | 0.16 mm | 4 walls | 20% | None |
| `04_Desk_Stand.STL` | Compact foot (`Y=0`) flat on bed | 0.20 mm | 4 walls | 25% | None |
| `05_Door_Hook_Mount.STL` | Flat rear back on bed | 0.20 mm | 4 walls | 30% | None |

### SolidWorks 2022 V2 Internal Assembly & Section Reference

| Internal Exploded View | `X = 0` Section Cutaway |
| :---: | :---: |
| ![SolidWorks V2 Internal Exploded View](images/sw_v2_03_internal_exploded.png) | ![SolidWorks V2 Section Cutaway](images/sw_v2_04_section_cutaway.png) |

---

## 4. Step-by-Step Assembly & Servo Zeroing

1. **Flash & Zero Servo First**: Before screwing on the servo horn, flash `esp32s3_radar` firmware and connect via WebSerial Studio. Set `Resting Pose = AMBUSH` (plaque closed `0°`) so the MG90S centers accurately at `0°`.
2. **Mount E-Ink into `03_Flip_Plaque`**: Route the 8-pin JST-PH cable around the right knuckle notch, seat the Waveshare 2.9" PCB onto the 4 corner pocket pads, and secure with 4× `M2.5×4 mm` screws.
3. **Install Servo & Hinge**: Seat the `MG90S` into the upper-left grip pocket of `01_Base_Housing` with 2× `M2×6 mm` screws; seat the trimmed single-arm servo horn at `0°` into the left knuckle slot. Thread 1× `M3×14 mm` screw through the minimal `5.6 mm` right ear counterbore into the right plaque knuckle.
4. **Seat Radar, Switches & MCU**: Press the `HLK-LD2410C` into the lower-left grip pocket behind the `1.2 mm` front RF window. Slide the two `6×6 mm` switches behind the radar (`-X` side wall holes), seat the `12 mm` buzzer facing the rear grille, and tuck the ESP32-S3 onto the center standoffs with dual USB-C ports aligned to the right-wall cutout.
5. **Close & Mount**: Fasten `02_Rear_Cover` with 4× `M3×8 mm` screws. Slide `04_Desk_Stand` (`64 × 42 mm`) onto the rear dovetail rail for desk placement, or swap to `05_Door_Hook_Mount` with `3M VHB` tape / keyhole screws for door mounting.
