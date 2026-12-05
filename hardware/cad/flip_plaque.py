"""180-deg Flip Plaque holding the Waveshare 2.9-inch E-Ink V2 display and MG90S servo horn."""

from build123d import (
    Box,
    BuildPart,
    Cylinder,
    Locations,
    Mode,
)
from cadpy.assembly import label_shape
import params as P


def make_flip_plaque():
    """
    Part-local coordinates:
    - Origin (0,0,0) lies directly on the X-axis hinge centerline.
    - Plaque body spans X in [-48,+48], Y in [+5,+13], Z in [-46,0].
      * In 0-deg closed pose (mounted at Y=24, Z=66):
        E-Ink display face sits at Y=+5 (facing -Y inward, protected) and matte backplate at Y=+13 (outward).
      * In 180-deg open pose (rotated 180 deg around X):
        E-Ink display face sits at world Y=19 facing +Y toward the visitor!
    """
    y_center = P.PLAQUE_RADIAL_OFFSET + P.PLAQUE_THICKNESS / 2.0  # +9.0
    z_center = -P.PLAQUE_HEIGHT / 2.0  # -23.0

    with BuildPart() as bp:
        # 1. Main plaque rectangular body
        with Locations((0, y_center, z_center)):
            Box(P.PLAQUE_WIDTH, P.PLAQUE_THICKNESS, P.PLAQUE_HEIGHT)

        # 2. Left & right hinge knuckles centered on (Y=0, Z=0) + rigid neck web to plaque body
        knuckle_len = 14.0
        left_kx = -P.PLAQUE_WIDTH / 2 + knuckle_len / 2
        right_kx = P.PLAQUE_WIDTH / 2 - knuckle_len / 2
        with Locations((left_kx, 0, 0), (right_kx, 0, 0)):
            Cylinder(radius=P.KNUCKLE_RADIUS, height=knuckle_len, rotation=(0, 90, 0))

        # Structural gusset neck joining knuckles (Y=0,Z=0) to plaque top (Y=+5..+13, Z=-4..0)
        with Locations((left_kx, (P.PLAQUE_RADIAL_OFFSET + 2.0) / 2, -2.5),
                       (right_kx, (P.PLAQUE_RADIAL_OFFSET + 2.0) / 2, -2.5)):
            Box(knuckle_len, P.PLAQUE_RADIAL_OFFSET + 3.0, 6.0)

        # 3. Left knuckle: MG90S single-arm servo horn recess + M2.5 center spline bore
        with Locations((-P.PLAQUE_WIDTH / 2 + 1.2, 0, 0)):
            Cylinder(radius=2.6, height=4.0, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
        with Locations((-P.PLAQUE_WIDTH / 2 + 1.1, 0, -6.5)):
            Box(2.4, 5.0, 17.0, mode=Mode.SUBTRACT)

        # 4. Right knuckle: M3 passive pivot bore + ribbon wire relief slot
        with Locations((P.PLAQUE_WIDTH / 2 - 5.0, 0, 0)):
            Cylinder(
                radius=P.M3_CLEARANCE_D / 2,
                height=16.0,
                rotation=(0, 90, 0),
                mode=Mode.SUBTRACT,
            )
        with Locations((right_kx, 3.0, -5.0)):
            Box(6.0, 5.0, 6.0, mode=Mode.SUBTRACT)

        # 5. Waveshare 2.9" E-Ink V2 PCB pocket & active glass window on the Y=+5 face
        # PCB recess (90.5 x 39.0 x 4.2 mm) from Y=5.0..9.2
        with Locations((0, P.PLAQUE_RADIAL_OFFSET + P.EPD_PCB_DEPTH / 2 - 0.5, z_center)):
            Box(P.EPD_PCB_W, P.EPD_PCB_DEPTH + 1.0, P.EPD_PCB_H, mode=Mode.SUBTRACT)

        # 4x M2.5 mounting pilot holes inside PCB pocket
        for sx in (-1, 1):
            for sz in (-1, 1):
                with Locations((sx * P.EPD_MOUNT_DX, P.PLAQUE_RADIAL_OFFSET + 4.5, z_center + sz * P.EPD_MOUNT_DY)):
                    Cylinder(
                        radius=P.M25_PILOT_D / 2,
                        height=6.0,
                        rotation=(90, 0, 0),
                        mode=Mode.SUBTRACT,
                    )

        # Bezel step / ribbon exit notch on right side of PCB pocket
        with Locations((P.EPD_PCB_W / 2 - 2.0, P.PLAQUE_RADIAL_OFFSET + 3.0, z_center)):
            Box(10.0, 4.0, 18.0, mode=Mode.SUBTRACT)

    return label_shape(bp.part, "flip_plaque", "eink_flip_wing")


def gen_step():
    return make_flip_plaque()
