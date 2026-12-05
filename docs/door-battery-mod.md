# Optional Wireless Door-Battery Mod (`AM312 PIR + LiPo Deep Sleep`)

Want to stick GrudgeSign onto a bedroom, dorm, or office door **with zero trailing USB-C cable**? Because the standard `HLK-LD2410C` 24GHz radar draws ~80 mA continuously, GrudgeSign provides a clean `ProximitySensor` firmware abstraction and a dedicated battery build environment: **`[env:esp32s3_pir_battery]`**.

---

## 1. Additional Hardware Required

| Part | Spec | Purpose |
|------|------|---------|
| **AM312 Mini PIR Sensor** | 3.3V ultra-low quiescent (~15 µA), Ø10 mm lens | Wakes ESP32-S3 from deep sleep via `ext0` on `GPIO4` |
| **LiPo / 18650 Battery** | 3.7V 2000–3000 mAh with NTC protection | Fits neatly behind or inside an enlarged door spacer |
| **TP4056 + 5V 2A Boost** | Integrated USB-C charger + 5V step-up (e.g. IP5306 / SX1308) | Supplies clean 5V to MG90S servo during active flips |

---

## 2. Wiring Delta vs Standard Build

1. **Omit** the `HLK-LD2410C` module.
2. Connect the **AM312 PIR**:
   - `VCC` → `3V3`
   - `GND` → `GND`
   - `OUT` → **`GPIO4`** (RTC-capable pin supporting `esp_sleep_enable_ext0_wakeup`)
3. Drill or step-bore a `Ø10.2 mm` hole in the center of the lower front radar chin (`X=0, Z=11`) so the AM312 Fresnel dome peeks cleanly outward.
4. Connect battery + 5V boost output to the `5V` rail (keeping the `1000 µF` decoupling cap and `AO3400` MOSFET `GPIO14` gate — critical for battery life so servo idle current is `0 mA`!).

---

## 3. Build & Flash Battery Firmware

```bash
cd firmware
pio run -e esp32s3_pir_battery -t upload
```

### How Power Saving Works
- **Idle (`0°` Ambush)**: ESP32-S3 sleeps in `esp_deep_sleep` (~40 µA), E-Ink draws `0 µA`, servo MOSFET is `OFF` (`0 µA`), and AM312 draws ~15 µA.
- **Trigger**: Motion pulls `GPIO4` HIGH -> ESP32 wakes in ~180 ms -> flips plaque `180°` -> increments daily grudge counter in LittleFS -> waits `closeDelayMs` -> folds plaque back to `0°` -> cuts MOSFET -> returns to deep sleep.
- **USB Editing**: Plugging a USB-C cable into the ESP32-S3 keeps `Serial` active so deep sleep pauses automatically while you edit cards or rules in WebSerial Studio!
