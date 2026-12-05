"""Full labeled CAD assembly for GrudgeSign (open 180-deg showcase pose)."""

import os
from build123d import Axis, Box, Color, Location
from cadpy.assembly import AssemblyHelper, label_shape
import params as P
from base_housing import make_base_housing
from rear_cover import make_rear_cover
from flip_plaque import make_flip_plaque
from desk_stand import make_desk_stand


def build_assembly(plaque_angle_deg: float = 180.0):
    """Build labeled assembly at plaque_angle_deg (0=ambush closed, 180=open upright)."""
    asm = AssemblyHelper("grudge_sign_assembly")

    # 1. Fixed root: base housing (Braun warm light-gray matte PLA)
    housing = asm.add(make_base_housing(), "base_housing", color=Color(0.68, 0.66, 0.62))

    # 2. Rear cover mounted flush on Y=0 (charcoal)
    rear = asm.add(make_rear_cover(), "rear_cover", color=Color(0.22, 0.22, 0.24))
    asm.face_to_face(
        asm.rigid_frame(housing, "rear_plane", Location((0, 0, 0))),
        asm.rigid_frame(rear, "front_plane", Location((0, 0, 0))),
        offset=0.0,
    )

    # 3. Desk stand mounted onto rear dovetail rail (signature Teenage Engineering orange)
    stand = asm.add(make_desk_stand(), "desk_stand", color=Color(0.95, 0.34, 0.18))
    asm.face_to_face(
        asm.rigid_frame(rear, "dovetail_datum", Location((0, -P.REAR_COVER_THICKNESS, 0))),
        asm.rigid_frame(stand, "slot_datum", Location((0, -P.REAR_COVER_THICKNESS, 0))),
        offset=0.0,
    )

    # 4. Flip plaque attached with RevoluteJoint along X at (Y=24, Z=66)
    plaque = asm.add(make_flip_plaque(), "flip_plaque", color=Color(0.26, 0.27, 0.29))
    housing_hinge = asm.revolute_frame(
        housing,
        "hinge_axis",
        Axis((0, P.HINGE_Y, P.HINGE_Z), (1, 0, 0)),
        angular_range=(0.0, 180.0),
    )
    plaque_hinge = asm.rigid_frame(
        plaque,
        "plaque_axis",
        Axis((0, 0, 0), (1, 0, 0)).location,
    )
    asm.revolute(housing_hinge, plaque_hinge, angle=plaque_angle_deg)

    # 5. Documented purchased component envelopes for clearance & visual review
    esp32_env = label_shape(Box(69.0, 7.0, 25.4), "esp32_s3_devkitc1", "envelope", color=Color(0.12, 0.45, 0.25))
    esp32_occ = asm.add(esp32_env, "esp32_s3_devkitc1")
    esp32_occ.move(Location((0, 12.0, 40.0)))

    radar_env = label_shape(Box(22.0, 7.0, 16.0), "ld2410c_radar", "envelope", color=Color(0.15, 0.35, 0.72))
    radar_occ = asm.add(radar_env, "ld2410c_radar")
    radar_occ.move(Location((0, 22.0, P.RADAR_CENTER_Z)))

    servo_env = label_shape(Box(12.2, 22.8, 16.0), "mg90s_servo", "envelope", color=Color(0.95, 0.32, 0.18))
    servo_occ = asm.add(servo_env, "mg90s_servo")
    servo_occ.move(
        Location((-P.HOUSING_WIDTH / 2 + P.TOWER_WIDTH / 2, P.HINGE_Y - 11.5, P.HINGE_Z - 5.0))
    )

    epd_env = label_shape(Box(89.0, 3.6, 37.5), "waveshare_29_eink", "envelope", color=Color(0.95, 0.93, 0.88))
    epd_occ = asm.add(epd_env, "waveshare_29_eink")
    if abs(plaque_angle_deg - 180.0) < 1.0:
        epd_occ.move(Location((0, P.HINGE_Y - P.PLAQUE_RADIAL_OFFSET - 2.0, P.HINGE_Z + P.PLAQUE_HEIGHT / 2)))
    else:
        epd_occ.move(Location((0, P.HINGE_Y + P.PLAQUE_RADIAL_OFFSET + 2.0, P.HINGE_Z - P.PLAQUE_HEIGHT / 2)))

    return asm.build()


def gen_step():
    angle = float(os.environ.get("GRUDGE_PLAQUE_ANGLE", "180.0"))
    return build_assembly(angle)
