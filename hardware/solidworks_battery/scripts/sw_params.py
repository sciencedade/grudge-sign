"""Master datasheet-accurate parameters (mm) for SolidWorks 2022 GrudgeSign V2 Wireless Battery Edition.

SolidWorks Native Coordinate System:
  +X : Right
  +Y : Up (Desk rests on Y = 0)
  +Z : Front (Visitor stands at +Z; rear cover mates at Z = 0)

Z-Stack Layout (Dual-Bay Anti-Puncture Architecture):
  - Rear Power Bay:     Z in [0.0, 11.5]   (103450 LiPo, TP4056, SX1308 Boost, Buzzer, SS12D00 Switch)
  - Solid Partition:    Z in [11.5, 13.0]  (1.5 mm anti-puncture wall shielding LiPo from MCU pins)
  - Front Logic Bay:    Z in [13.0, 27.3]  (ESP32-S3, AM312 PIR, MG90S Servo, Cap, MOSFET, Switches)
  - Front Skin+Magnets: Z in [27.3, 29.5]  (2x Ø5x1.5mm hidden magnets + Ø10.6 PIR lens bore)
"""

# ---------------------------------------------------------------------------
# 1. Base Housing (01_Base_Housing) — Slim V2 Footprint, 29.5 mm Dual-Bay Depth
# ---------------------------------------------------------------------------
HOUSING_W = 126.0             # X in [-63.0, +63.0]
HOUSING_CENTER_H = 38.4       # Y in [0.0, 38.4]
HOUSING_LEFT_H = 57.0         # Left Servo/PIR/Charger grip Y in [0.0, 57.0], X in [-63.0, -37.2]
HOUSING_RIGHT_H = 49.0        # Minimal right hinge ear Y in [0.0, 49.0], X in [+57.4, +63.0]
HOUSING_D = 29.5              # Z in [0.0, 29.5]
WALL_T = 2.0
FRONT_WALL_T = 2.2            # Z in [27.3, 29.5]
PARTITION_Z0 = 11.5           # Rear Power Bay ceiling Z = 11.5
PARTITION_Z1 = 13.0           # Front Logic Bay floor Z = 13.0 (1.5 mm anti-puncture divider)

LEFT_COL_X_MAX = -37.2
RIGHT_EAR_X_MIN = 57.4
CENTER_GAP_W = RIGHT_EAR_X_MIN - LEFT_COL_X_MAX  # 94.6 mm

# Hinge Axis along X (shifted +8.0 mm forward vs USB Radar V2)
HINGE_Y = 44.5
HINGE_Z = 21.5
KNUCKLE_R = 4.2
AXIAL_CLEAR = 0.5

# Rear Cover Bosses (4x M3 bosses in Rear Power Bay corners Z in [0, 6.8])
REAR_BOSS_XY = [(-56.0, 5.5), (-41.5, 52.0), (54.5, 3.7), (54.5, 35.0)]
M3_PILOT_R = 1.3
M3_CLEAR_R = 1.75

# ---------------------------------------------------------------------------
# 2. Rear Cover & Compact 45-deg Dovetail
# ---------------------------------------------------------------------------
REAR_COVER_T = 2.5            # Z in [-2.5, 0.0]
DOVETAIL_W = 36.0
DOVETAIL_D = 4.0              # Z in [-6.5, -2.5]
DOVETAIL_H = 26.0             # Y in [7.0, 33.0]
DOVETAIL_Y0 = 7.0
DOVETAIL_CLEAR = 0.25

# ---------------------------------------------------------------------------
# 3. Flip Plaque, Waveshare 2.9" E-Ink V2 & Hidden Magnet Latches
# ---------------------------------------------------------------------------
PLAQUE_X = (LEFT_COL_X_MAX + RIGHT_EAR_X_MIN) / 2.0  # +10.1 mm
PLAQUE_W = CENTER_GAP_W - 2 * AXIAL_CLEAR             # 93.6 mm
PLAQUE_H = 41.6
PLAQUE_T = 6.2
PLAQUE_Z_OFF = 9.0            # At 0 deg closed: Z_world in [30.5, 36.7] (1.0 mm clear of Z=29.5 front)
                              # At 180 deg open: Z_world in [6.3, 12.5]

EPD_PCB_W = 89.5
EPD_PCB_H = 38.0
EPD_PCB_T = 1.6
EPD_GLASS_W = 79.0
EPD_GLASS_H = 36.7
EPD_GLASS_T = 1.0
EPD_ACTIVE_W = 66.9
EPD_ACTIVE_H = 29.05
EPD_MOUNT_DX = 42.25
EPD_MOUNT_DY = 16.5

# 4x Hidden Ø5.0 x 1.5 mm N35 Neodymium Door-Slam Latch Magnets
MAGNET_LOCAL_XY = [(-24.0, -34.0), (24.0, -34.0)]  # World X = -13.9, +34.1; Y = 10.5 at 0 deg

# ---------------------------------------------------------------------------
# 4. Front Logic Bay Electronics (Z in [13.0, 27.3])
# ---------------------------------------------------------------------------
# 4.1 AM312 Mini PIR Sensor in lower-left grip (PCB Z in [21.0, 22.2], dome to Z=30.7)
PIR_POS = (-49.6, 11.0, 21.0)

# 4.2 ESP32-S3-DevKitC-1 (69.0 x 25.4 mm), dual USB-C flush at +X = 60.0
ESP32_POS = (25.5, 20.0, 22.0)   # Pins Z in [14.0, 22.0] (> 1.0mm above Z=13.0 partition)

# 4.3 MG90S Servo inside upper-left grip: spline at (Y=44.5, Z=21.5)
SERVO_POS = (-38.0, HINGE_Y, HINGE_Z)

# 4.4 Dual 6x6 Tactile Switches on -X edge behind PIR (rot_z +90 deg)
SW1_POS = (-57.2, 7.5, 16.5)
SW2_POS = (-57.2, 16.0, 16.5)

# 4.5 1000uF 10V Electrolytic Decoupling Cap in lower-center front bay
CAP_POS = (-31.5, 9.5, 20.5)     # X in [-31.5, -14.5], Y in [4.5, 14.5], Z in [15.5, 25.5]

# 4.6 AO3400 MOSFET Power Gate Module in mid-left front bay
MOSFET_POS = (-21.0, 26.5, 21.5)  # X in [-30.0, -12.0], Y in [19.5, 33.5], Z in [21.5, 25.6]

# ---------------------------------------------------------------------------
# 5. Rear Power Bay Electronics (Z in [0.0, 11.5])
# ---------------------------------------------------------------------------
# 5.1 103450 3.7V 2000mAh LiPo Pouch (50.0 x 34.0 x 9.6 mm) behind solid partition
BATT_POS = (24.0, 19.2, 1.0)     # X in [-1.0, 49.0], Y in [2.2, 36.2], Z in [1.0, 10.6]

# 5.2 TP4056 USB-C LiPo Charger Module (26.0 x 17.0 x 4.4 mm), USB-C on -X edge
CHARGER_POS = (-47.5, 27.5, 3.0)  # X in [-60.5, -34.5], Y in [19.0, 36.0], Z in [3.0, 7.4]

# 5.3 SX1308 5V 2A Gated Boost Module (28.0 x 17.0 x 6.2 mm)
BOOST_POS = (-17.0, 11.0, 2.0)   # X in [-31.0, -3.0], Y in [2.5, 19.5], Z in [2.0, 8.2]

# 5.4 Passive Piezo Buzzer facing -Z rear grille slots (rot_y +90 deg)
BUZZER_POS = (-17.0, 28.5, 0.5)  # X in [-23.0, -11.0], Y in [22.5, 34.5], Z in [0.5, 10.0]

# 5.5 SS12D00 Master Power Slide Switch protruding out -X edge (Y=47.0, Z=6.5)
PWR_SW_POS = (-60.5, 47.0, 6.5)
