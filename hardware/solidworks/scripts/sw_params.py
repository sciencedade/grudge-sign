"""Master datasheet-accurate parameters (mm) for SolidWorks 2022 GrudgeSign V2 (Pocket-Monolith).

SolidWorks Native Coordinate System:
  +X : Right
  +Y : Up (Desk rests on Y = 0)
  +Z : Front (Visitor stands at +Z looking toward -Z; rear cover mates at Z = 0)
"""

# ---------------------------------------------------------------------------
# 1. Base Housing (01_Base_Housing) — Slim Asymmetric Pocket-Monolith
# ---------------------------------------------------------------------------
HOUSING_W = 126.0             # X in [-63.0, +63.0] (-26 mm narrower than V1)
HOUSING_CENTER_H = 38.4       # Y in [0.0, 38.4]     (strictly clears R5.9 servo turret Y>=38.6)
HOUSING_LEFT_H = 57.0         # Left servo/radar grip Y in [0.0, 57.0], X in [-63.0, -37.2]
HOUSING_RIGHT_H = 49.0        # Minimal right hinge ear Y in [0.0, 49.0], X in [+57.4, +63.0]
HOUSING_D = 21.5              # Z in [0.0, 21.5]     (-8.5 mm thinner than V1)
WALL_T = 2.0
LEFT_COL_X_MAX = -37.2        # Left column width = 25.8 mm
RIGHT_EAR_X_MIN = 57.4        # Right ear width   = 5.6 mm
CENTER_GAP_W = RIGHT_EAR_X_MIN - LEFT_COL_X_MAX  # 94.6 mm

# Hinge Axis along X
HINGE_Y = 44.5
HINGE_Z = 13.5
KNUCKLE_R = 4.2
AXIAL_CLEAR = 0.5

# Rear Cover Bosses (4x M3 bosses inside housing corners, Z in [0, 6.8], clear of all PCB/servo)
REAR_BOSS_XY = [(-41.5, 5.5), (-33.5, 34.4), (54.5, 3.7), (54.5, 35.0)]
M3_PILOT_R = 1.3              # Ø2.6 mm pilot
M3_CLEAR_R = 1.75             # Ø3.5 mm clearance (shank Ø2.5 -> zero interference)

# ---------------------------------------------------------------------------
# 2. Rear Cover & Compact 45-deg Dovetail (02_Rear_Cover, 04_Desk_Stand, 05_Door_Hook)
# ---------------------------------------------------------------------------
REAR_COVER_T = 2.5            # Z in [-2.5, 0.0]
DOVETAIL_W = 36.0
DOVETAIL_D = 4.0              # Z in [-6.5, -2.5]
DOVETAIL_H = 26.0             # Y in [7.0, 33.0]
DOVETAIL_Y0 = 7.0
DOVETAIL_CLEAR = 0.25

# ---------------------------------------------------------------------------
# 3. Flip Plaque & Waveshare 2.9" E-Ink V2 (03_Flip_Plaque, 09_Waveshare_29_EInk_V2)
# ---------------------------------------------------------------------------
PLAQUE_X = (LEFT_COL_X_MAX + RIGHT_EAR_X_MIN) / 2.0  # +10.1 mm
PLAQUE_W = CENTER_GAP_W - 2 * AXIAL_CLEAR             # 93.6 mm (razor-slim bezel over 89.5mm PCB)
PLAQUE_H = 41.6                                       # 1.8 mm bezel over 38.0mm PCB
PLAQUE_T = 6.2
PLAQUE_Z_OFF = 9.0            # Local Z in [+9.0, +15.2], Y in [-41.6, 0.0]
                              # At 0 deg closed: Z in [22.5, 28.7] (1.0 mm clear of Z=21.5 front)
                              #                  Y in [2.9, 44.5]  (strictly right of X=-36.7 -> 100% clear of radar)
                              # At 180 deg open: Z in [-1.7, +4.5] (overhangs rear edge nicely on 64x42 stand)
                              #                  Y in [44.5, 86.1]

EPD_PCB_W = 89.5              # Waveshare 2.9" V2 exact PCB outline: 89.5 x 38.0 mm
EPD_PCB_H = 38.0
EPD_PCB_T = 1.6
EPD_GLASS_W = 79.0            # Exact EPD glass: 79.0 x 36.7 x 1.0 mm
EPD_GLASS_H = 36.7
EPD_GLASS_T = 1.0
EPD_ACTIVE_W = 66.9           # Active display area: 66.89 x 29.05 mm
EPD_ACTIVE_H = 29.05
EPD_MOUNT_DX = 42.25          # 4x M2.5 mounting holes
EPD_MOUNT_DY = 16.5

# ---------------------------------------------------------------------------
# 4. Internal Electronics Placements (Assembly World Coordinates in mm)
# ---------------------------------------------------------------------------
# 4.1 HLK-LD2410C 24GHz Radar in lower-left grip behind 1.2mm RF window (Z=20.3..21.5)
RADAR_W = 22.0
RADAR_H = 16.0
RADAR_POS = (-49.6, 11.0, 18.8)  # X in [-60.6, -38.6], Y in [3.0, 19.0], Z in [15.8, 20.15]

# 4.2 ESP32-S3-DevKitC-1 (69.0 x 25.4 mm), USB-C flush at right X = +60.0 (wall X=60.2..63.0)
ESP32_L = 69.0
ESP32_W = 25.4
ESP32_POS = (25.5, 20.0, 12.5)   # X in [-9.0, +60.0], Y in [7.3, 32.7], Z in [4.5, 17.5]

# 4.3 MG90S Servo inside upper-left grip: spline centered at (Y=44.5, Z=13.5)
SERVO_POS = (-38.0, HINGE_Y, HINGE_Z)

# 4.4 Dual 6x6 Tactile Switches side-mounted on -X edge behind radar (rot_z +90 deg)
SW1_POS = (-57.2, 7.5, 8.5)      # Stem protrudes X = -64.2..-60.8 (wall -63.0)
SW2_POS = (-57.2, 16.0, 8.5)

# 4.5 Passive Piezo Buzzer Ø12 x 9.5mm in mid-left bay facing -Z rear grille (rot_y +90 deg)
BUZZER_POS = (-21.0, 26.5, 0.5)  # X in [-27.0, -15.0], Y in [20.5, 32.5], Z in [0.5, 10.0]

# 4.6 1000uF 10V Electrolytic Decoupling Capacitor (Ø10 x 17mm) in lower-center bay
CAP_POS = (-31.5, 9.5, 10.0)     # X in [-31.5, -14.5], Y in [4.5, 14.5], Z in [5.0, 15.0]

# 4.7 AO3400 MOSFET Power Gate Module (18 x 14mm) ahead of buzzer in mid-left bay
MOSFET_POS = (-21.0, 26.5, 13.5)  # X in [-30.0, -12.0], Y in [19.5, 33.5], Z in [13.5, 17.6]
