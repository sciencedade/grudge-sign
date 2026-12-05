"""Shared parametric dimensions (mm) for GrudgeSign 180-deg Flip-Plaque CAD."""

# Coordinate Convention:
# - X: lateral width, centered at X=0
# - Y: depth, rear housing back face at Y=0, visitor faces toward -Y (housing front at +Y)
# - Z: vertical height, housing bottom rests at Z=0

# Base Housing
HOUSING_WIDTH = 146.0
HOUSING_CENTER_HEIGHT = 61.0
HOUSING_TOWER_HEIGHT = 75.5
HOUSING_DEPTH = 28.0
WALL_THICKNESS = 2.4
BOTTOM_CHAMFER = 0.5
OUTER_FILLET = 1.6

TOWER_WIDTH = 24.5  # X in [-73, -48.5] and [+48.5, +73]
CENTER_GAP_WIDTH = HOUSING_WIDTH - 2 * TOWER_WIDTH  # 97.0 mm

# Hinge Axis
HINGE_Y = 24.0
HINGE_Z = 66.0
KNUCKLE_RADIUS = 4.5
AXIAL_CLEARANCE = 0.5

# Flip Plaque (96 x 46 x 8 mm, spans radial offset +5..+13 mm from hinge axis)
PLAQUE_WIDTH = CENTER_GAP_WIDTH - 2 * AXIAL_CLEARANCE  # 96.0 mm
PLAQUE_HEIGHT = 46.0
PLAQUE_THICKNESS = 8.0
PLAQUE_RADIAL_OFFSET = 5.0  # In 0-deg closed pose: Y in [29, 37], Z in [20, 66]

# Waveshare 2.9" E-Ink V2 PCB + Active Display Window
EPD_PCB_W = 90.5
EPD_PCB_H = 39.0
EPD_PCB_DEPTH = 4.2
EPD_WIN_W = 68.0
EPD_WIN_H = 30.0
EPD_MOUNT_DX = 42.2  # +/- from center
EPD_MOUNT_DY = 16.5  # +/- from center

# HLK-LD2410C Radar Chin (unobstructed lower front zone Z in [2, 20])
RADAR_CHIN_WALL = 1.4  # Thin RF window at front Y = 26.6..28.0
RADAR_POCKET_W = 23.0
RADAR_POCKET_H = 16.6
RADAR_CENTER_Z = 11.0

# MG90S Metal-Gear Micro Servo (Left Hinge Tower)
SERVO_BODY_L = 23.2
SERVO_BODY_W = 12.6
SERVO_BODY_H = 22.8
SERVO_BORE_D = 7.0

# M3 / M2.5 FDM Fasteners
M3_CLEARANCE_D = 3.4
M3_PILOT_D = 2.6
M25_PILOT_D = 2.1

# Rear Cover & Universal Dovetail Rail
REAR_COVER_THICKNESS = 3.0
DOVETAIL_WIDTH = 42.0
DOVETAIL_DEPTH = 4.5
DOVETAIL_HEIGHT = 38.0
DOVETAIL_CENTER_Z = 30.5
DOVETAIL_CLEARANCE = 0.3

# Corner Boss Positions (X, Z) on rear mounting plane Y=0
REAR_BOSS_POSITIONS = [
    (-62.0, 9.0),
    (62.0, 9.0),
    (-62.0, 53.0),
    (62.0, 53.0),
]
