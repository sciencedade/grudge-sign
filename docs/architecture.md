# GrudgeSign System Architecture

![Architecture Flow](images/architecture_flow.svg)

---

## 1. Firmware Architecture (`firmware/`)

The firmware separates deterministic business logic (`firmware/lib/grudge_core/`) from ESP32-S3 hardware drivers (`firmware/src/`) so the core state machine, servo motion planner, PackBits RLE codec, and NDJSON parser compile and pass unit tests natively on any host (`ziglang c++ -std=c++17` / `pio test -e native`).

### 1.1 Anti-False-Trigger Proximity Pipeline
Raw presence frames from `Ld2410Sensor` (`256000` baud non-blocking state machine) or `PirSensor` pass through four deterministic filters in `RuleEngine::update()`:
1. **Distance Gate (`triggerDistanceCm`)**: Ignores corridor passersby outside the configured radius.
2. **Dwell Timer (`dwellMs`)**: Visitor must remain within range continuously (default `1200 ms`) before counting as an interruption.
3. **Cooldown Gate (`cooldownMs`)**: Prevents double-counting momentary radar jitter.
4. **Linger Penalty (`lingerPenaltyMs`)**: If someone keeps standing in front of the door without leaving, each penalty interval adds another `+1` grudge and escalates the plaque live.

### 1.2 Hidden E-Ink Anti-Ghosting Cycle
2.9" fast partial-refresh E-Ink screens (`GDEY029T94` / Waveshare V2) update in ~0.4s without flashing, but accumulate minor ghosting after 5–8 partial updates. Because GrudgeSign defaults to **Ambush Pose (`0°` folded)**, `EpdManager::performHiddenAntiGhostRefreshIfNeeded()` waits until the visitor leaves and the plaque folds closed (`0°`), then silently performs a full refresh face-down against the housing—visitors never see the full-screen flash!

### 1.3 Anti-Brownout Servo Choreography
`ServoChoreo` generates smoothstep-interpolated keyframe trajectories clamped strictly to `[0°, 180°]` across six personality tempers (`GENTLE`, `BRISK`, `SLAM`, `JITTER`, `PEEK`, `FLOP_DEAD`). After the last keyframe settles, `ServoDriver` holds torque for `400 ms` and pulls `SERVO_PWR_EN` (`GPIO14`) `LOW` to cut MOSFET power—eliminating servo buzz and thermal drift.

---

## 2. Mechanical CAD Architecture (`hardware/cad/`)

- **Coordinate Frame**: `X=0` centered laterally, `Y=0` rear mating plane, `Z=0` bottom desk plane.
- **Unobstructed 24GHz RF Chin**: The HLK-LD2410C sits in the lower chin (`Z=2..20 mm`) behind a `1.4 mm` PLA front wall—completely below the closed `flip_plaque` (`Z=20..66 mm`), so the E-Ink PCB's copper ground plane never attenuates 24GHz radar beams.
- **Universal Dovetail Rail**: Both `desk_stand` and `door_hook_mount` share the identical rear dovetail profile (`42 mm` wide, `45°` bevel, `0.3 mm` FDM clearance) on `rear_cover`, allowing tool-free switching between desk and door mounting.
