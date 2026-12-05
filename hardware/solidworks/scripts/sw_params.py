"""Master datasheet-accurate parameters (mm) for SolidWorks 2022 GrudgeSign CAD.

SolidWorks Native Coordinate System:
  +X : Right
  +Y : Up (Desk rests on Y = 0)
  +Z : Front (Visitor stands at +Z looking toward -Z; rear cover mates at Z = 0)
"""

# ---------------------------------------------------------------------------
# 1. Base Housing (01_Base_Housing)
# ---------------------------------------------------------------------------
HOUSING_W = 152.0             # X in [-76.0, +76.0]
HOUSING_CENTER_H = 64.0       # Y in [0.0, 64.0]
HOUSING_TOWER_H = 83.0        # Left & right towers Y in [0.0, 83.0] (encloses MG90S 32.5mm ears)
HOUSING_D = 30.0              # Z in [0.0, 30.0]
WALL_T = 2.4
TOWER_W = 27.0                # X in [-76, -49] and [+49, +76]; center gap = 98.0 mm
CENTER_GAP_W = HOUSING_W - 2 * TOWER_W  # 98.0 mm

# Hinge Axis along X
HINGE_Y = 69.5
HINGE_Z = 21.5
KNUCKLE_R = 4.8
AXIAL_CLEAR = 0.7

# Rear Cover Bosses (4x M3 bosses at Z=0, inside corners of housing, clear of ESP32)
REAR_BOSS_XY = [(-66.5, 6.5), (66.5, 6.5), (-66.5, 59.0), (66.5, 59.0)]
M3_PILOT_R = 1.3              # Ø2.6 mm pilot
M3_CLEAR_R = 1.75             # Ø3.5 mm clearance (bolt shank Ø2.5 -> zero interference)

# ---------------------------------------------------------------------------
# 2. Rear Cover & Universal 45-deg Dovetail (02_Rear_Cover, 04_Desk_Stand, 05_Door_Hook)
# ---------------------------------------------------------------------------
REAR_COVER_T = 3.0            # Z in [-3.0, 0.0]
DOVETAIL_W = 42.0
DOVETAIL_D = 4.5              # Z in [-7.5, -3.0]
DOVETAIL_H = 38.0             # Y in [12.0, 50.0]
DOVETAIL_Y0 = 12.0
DOVETAIL_CLEAR = 0.25

# ---------------------------------------------------------------------------
# 3. Flip Plaque & Waveshare 2.9" E-Ink V2 (03_Flip_Plaque, 09_Waveshare_29_EInk_V2)
# ---------------------------------------------------------------------------
PLAQUE_W = CENTER_GAP_W - 2 * AXIAL_CLEAR  # 96.6 mm
PLAQUE_H = 46.5
PLAQUE_T = 8.4
PLAQUE_Z_OFF = 9.5            # Local Z in [+9.5, +17.9], Y in [-46.5, 0.0]
                              # At 0 deg closed: Z in [31.0, 39.4] (1.0mm clear of housing front Z=30)
                              #                  Y in [23.0, 69.5] (2.0mm clear above radar chin Y<=21)
                              # At 180 deg open: Z in [3.6, 12.0] (3.6mm clear of Z=0 door wall)
                              #                  Y in [69.5, 116.0]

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
# 4.1 HLK-LD2410C 24GHz Radar: centered in lower front chin behind 1.4mm window (Z=28.6..30.0)
RADAR_W = 22.0
RADAR_H = 16.0
RADAR_POS = (0.0, 12.0, 27.2)  # PCB front face at Z=28.4 (0.2mm behind Z=28.6 inner wall)

# 4.2 ESP32-S3-DevKitC-1: 69.0 x 25.4 mm, USB-C receptacle right edge at X = +73.4
ESP32_L = 69.0
ESP32_W = 25.4
ESP32_POS = (38.9, 38.5, 14.5)  # X in [4.4, 73.4], Y in [25.8, 51.2], Z_pcb in [14.5, 16.1]

# 4.3 MG90S Servo inside Left Hinge Tower: spline centered at (Y=69.5, Z=21.5)
SERVO_POS = (-50.0, HINGE_Y, HINGE_Z)

# 4.4 Dual 6x6 Tactile Switches on top of Right Hinge Tower (Y=83.0 top surface)
SW1_POS = (57.5, 77.7, 15.0)
SW2_POS = (67.5, 77.7, 15.0)

# 4.5 Passive Piezo Buzzer Ø12 x 9.5mm in lower right tower facing +X acoustic grille
BUZZER_POS = (73.4, 18.0, 14.0)

# 4.6 1000uF 10V Electrolytic Decoupling Capacitor (Ø10 x 17mm) in lower-left bay
CAP_POS = (-38.0, 12.0, 14.0)

# 4.7 AO3400 MOSFET Power Gate Module (18 x 14mm) in mid-left bay
MOSFET_POS = (-33.0, 38.0, 14.0)
