# GrudgeSign V2 Wireless Battery Edition (`AM312 PIR + 103450 LiPo Deep Sleep + Magnetic Latch`)

Want to mount GrudgeSign onto a bedroom, dorm, or office door with **zero USB-C power cable** and **months of standby battery life**?  
Unlike the continuous `~80 mA` 24GHz mmWave radar (`HLK-LD2410C`), the **Wireless Battery Edition** ships complete **SolidWorks 2022 Dual-Bay Anti-Puncture CAD** (`hardware/solidworks_battery/`), **hidden N35 door-slam magnetic latches**, an ultra-low quiescent dual-rail power architecture (`~53 µA` deep sleep), and dedicated PlatformIO firmware (`[env:esp32s3_pir_battery]`).

---

## 1. SolidWorks 2022 Dual-Bay Anti-Puncture CAD & Renders

Same compact `126 × 57 mm` (`38.4 mm` center, `1.8 mm` narrow E-Ink bezel) Pocket-Monolith frontal footprint, deepened cleanly to `29.5 mm` (`HINGE_Z = 21.5 mm`) so battery and logic stay physically isolated by an integral **`1.5 mm` solid PLA partition** (`Z = 11.5..13.0 mm`):

| 180° Deployed Assembly (Iso) | 0° Closed Ambush Pose | `X = 0` Dual-Bay Cross-Section |
| :---: | :---: | :---: |
| ![Battery Edition 180 Open](images/sw_batt_01_open_iso.png) | ![Battery Edition 0 Closed](images/sw_batt_02_closed_iso.png) | ![Battery Edition Dual-Bay Cutaway](images/sw_batt_04_section_cutaway.png) |

| Front Elevation (`Ø10 mm` AM312 Fresnel Dome) | Internal Exploded (103450 + TP4056 + SX1308 + PIR) | Rear Door-Hook Dovetail |
| :---: | :---: | :---: |
| ![Battery Edition Front PIR](images/sw_batt_06_front_pir.png) | ![Battery Edition Exploded](images/sw_batt_03_internal_exploded.png) | ![Battery Edition Door Rear](images/sw_batt_05_door_mount_rear.png) |

- **Integral `1.5 mm` Anti-Puncture Partition**: The `103450` LiPo pouch (`Z = 1.0..10.6 mm`) sits inside the dedicated rear power compartment behind `Z = 11.5..13.0 mm` solid plastic—completely shielded from the front `ESP32-S3` pin headers (`Z >= 14.0 mm`).
- **4× Hidden `Ø5 × 1.5 mm` N35 Door-Slam Magnetic Latches**: 2 discs embedded behind the `0.6 mm` front skin (`X = -13.9, +34.1 mm, Y = 10.5 mm`) pair with 2 discs seated behind the E-Ink PCB inside the plaque, preventing door-slam rattles while drawing `0 mA` (well below MG90S torque so opening stays effortless).
- **Verified Zero Interferences & Watertight STLs**: All 23 `.SLDPRT` parts and 4 `.SLDASM` assemblies passed SolidWorks `InterferenceDetectionManager` (**0 interferences**). Printable watertight `.STL` files live in [hardware/solidworks_battery/exports/stl/](../hardware/solidworks_battery/exports/stl) alongside [GrudgeSign_V2_Battery_Full_Assembly.step](../hardware/solidworks_battery/exports/GrudgeSign_V2_Battery_Full_Assembly.step).

---

## 2. Dual-Rail Ultra-Low-Iq Power Schematic & BOM Delta

![Wireless Battery Edition Dual-Rail Schematic](images/wiring_battery_edition.svg)

| # | Component | Specification / Model | Qty | Est. Cost | Placement |
|---|-----------|-----------------------|-----|-----------|-----------|
| 1 | **LiPo Pouch Cell** | `103450` 3.7V `2000 mAh` with NTC/protection | 1 | ¥22 / $3.00 | Rear power bay (`Z = 1.0..10.6 mm`) |
| 2 | **PIR Sensor** | **AM312** Mini PIR (`3.3V`, `~15 µA`, `Ø10 mm` dome) | 1 | ¥4 / $0.60 | Lower-left front bay (`GPIO4` `ext0`) |
| 3 | **USB-C Charger** | **TP4056 + DW01** 1A LiPo Charger (`26 × 17 × 4.4 mm`) | 1 | ¥2 / $0.30 | Rear left bay, USB-C flush at `-X` edge |
| 4 | **3.3V Logic LDO** | **HT7333-A** (`Iq = 4 µA`, SOT-89) + `10 µF` MLCC | 1 | ¥1 / $0.15 | Feeds ESP32-S3 **`3V3`** pin directly |
| 5 | **5V Servo Boost** | **SX1308** 5V 2A Boost (`28 × 17 × 6.2 mm`) + `1000 µF` cap | 1 | ¥3 / $0.45 | Gated via `GPIO14` `EN` / `AO3400` (`0 µA` idle) |
| 6 | **Master Switch** | **SS12D00** 3-pin slide switch (`1P2T`) | 1 | ¥0.5 / $0.10 | `-X` upper side wall slot |
| 7 | **VBAT ADC Divider** | `2× 220 kΩ` (1%) + `100 nF` ceramic cap | 1 set | ¥0.5 / $0.10 | `VBAT` → **`GPIO1`** (`ADC1_CH0`, `< 9 µA`) |
| 8 | **Door-Slam Magnets** | `Ø5.0 × 1.5 mm` N35 Neodymium discs | 4 | ¥2 / $0.30 | 2× housing front pockets + 2× plaque pockets |

---

## 3. Quiescent Power Budget & Runtime Math (`~53 µA` Sleep)

| Subsystem | Sleep State (`0°` Ambush) | Active Flip (`~4s` cycle) | Notes |
|-----------|---------------------------|---------------------------|-------|
| **ESP32-S3** (`esp_deep_sleep`) | `~34 µA` | `~65 mA` (avg) | `gpio_hold_en()` locks `GPIO14` LOW during sleep |
| **HT7333-A 3.3V LDO** | `~4 µA` | `~0.1 mA` | Bypasses leaky DevKitC onboard `AMS1117` (`~5 mA` saved!) |
| **AM312 Mini PIR (`GPIO4`)** | `~15 µA` | `~50 µA` | Continuous `ext0` rising-edge human presence watch |
| **VBAT 440kΩ Divider** | `< 9 µA` | `< 9 µA` | Shuts off servo below `3.35 V` (`criticalLow`) |
| **SX1308 Boost + MG90S + E-Ink** | `~0 µA` | `~320 mA` peak (`1.5s`) | E-Ink holds pixels forever with `0 µA`; boost/MOSFET off |
| **Total Quiescent Sleep** | **`~53 µA`** | — | **~160–220 days** @ 15 triggers/day · **~70–100 days** @ 40/day |

---

## 4. Build, Flash & Firmware Highlights

```bash
cd firmware
pio run -e esp32s3_pir_battery -t upload
```

- **Instant `ext0` Wake (`~180 ms`)**: [PirSensor::wokeFromMotion()](../firmware/src/sensors/pir_sensor.cpp) skips the full E-Ink flash on motion wakeups so the screen updates & flips immediately.
- **Brownout-Safe `3.35 V` Cutoff**: [BatteryMonitor](../firmware/src/power/battery_monitor.cpp) samples `GPIO1` (`2× 220 kΩ` divider) at boot; if `< 3.35 V`, it locks `GPIO14` LOW (`gpio_deep_sleep_hold_en`) so servo stalls can never corrupt LittleFS.
- **USB Editing Stay-Awake**: Plugging USB-C into the ESP32-S3 pauses deep sleep automatically while `Serial` is active so you can flash new cards/rules from WebSerial Studio and inspect live `batteryMv` / `batteryPct` telemetry.
