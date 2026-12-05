"""Base housing for GrudgeSign (ESP32-S3, LD2410C radar chin, MG90S tower, buttons, buzzer)."""

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    Cylinder,
    Locations,
    Mode,
    Plane,
    chamfer,
    fillet,
)
from cadpy.assembly import label_shape
import params as P


def make_base_housing():
    """Construct the main 3D-printable base housing solid."""
    with BuildPart() as bp:
        # 1. Center main body
        with Locations((0, P.HOUSING_DEPTH / 2, P.HOUSING_CENTER_HEIGHT / 2)):
            Box(P.HOUSING_WIDTH, P.HOUSING_DEPTH, P.HOUSING_CENTER_HEIGHT)

        # 2. Left & right hinge towers rising above center top to Z=72
        tower_extra_h = P.HOUSING_TOWER_HEIGHT - P.HOUSING_CENTER_HEIGHT
        tower_cx = P.HOUSING_WIDTH / 2 - P.TOWER_WIDTH / 2
        with Locations(
            (-tower_cx, P.HOUSING_DEPTH / 2, P.HOUSING_CENTER_HEIGHT + tower_extra_h / 2),
            (tower_cx, P.HOUSING_DEPTH / 2, P.HOUSING_CENTER_HEIGHT + tower_extra_h / 2),
        ):
            Box(P.TOWER_WIDTH, P.HOUSING_DEPTH, tower_extra_h)

        # 3. Main internal electronics cavity open from rear (Y=0) leaving 2.4mm front/top/bottom walls
        inner_w = P.CENTER_GAP_WIDTH - 4.0  # 93 mm
        inner_h = P.HOUSING_CENTER_HEIGHT - 2 * P.WALL_THICKNESS  # 56.2 mm
        inner_d = P.HOUSING_DEPTH - P.WALL_THICKNESS  # open at Y=0, ends at Y=25.6
        with Locations((0, inner_d / 2 - 0.5, P.HOUSING_CENTER_HEIGHT / 2)):
            Box(inner_w, inner_d + 1.0, inner_h, mode=Mode.SUBTRACT)

        # 4. Unobstructed lower radar chin pocket (1.4mm thin front RF window Y=26.6..28.0)
        radar_pocket_d = P.HOUSING_DEPTH - P.RADAR_CHIN_WALL  # up to Y=26.6
        with Locations((0, radar_pocket_d / 2 - 0.5, P.RADAR_CENTER_Z)):
            Box(P.RADAR_POCKET_W, radar_pocket_d + 1.0, P.RADAR_POCKET_H, mode=Mode.SUBTRACT)
        # Subtle 0.4mm front radar window framing groove (keeps 1.0mm solid RF window, marks sensor zone)
        with Locations((0, P.HOUSING_DEPTH - 0.1, P.RADAR_CENTER_Z)):
            Box(P.RADAR_POCKET_W + 4.0, 0.8, P.RADAR_POCKET_H + 3.0, mode=Mode.SUBTRACT)
        with Locations((0, P.HOUSING_DEPTH - 0.2, P.RADAR_CENTER_Z)):
            Box(P.RADAR_POCKET_W + 2.0, 0.8, P.RADAR_POCKET_H + 1.0)

        # 5. Left tower MG90S servo pocket (accessible cleanly from rear Y=0, enclosed top at Z=75.5)
        servo_cx = -P.HOUSING_WIDTH / 2 + P.TOWER_WIDTH / 2
        with Locations((servo_cx, 11.8, P.HINGE_Z - 5.0)):
            Box(P.SERVO_BODY_W + 1.2, 25.6, 17.5, mode=Mode.SUBTRACT)
        with Locations((-P.CENTER_GAP_WIDTH / 2 - 3.0, P.HINGE_Y, P.HINGE_Z)):
            Cylinder(
                radius=P.SERVO_BORE_D / 2,
                height=14.0,
                rotation=(0, 90, 0),
                mode=Mode.SUBTRACT,
            )

        # 6. Right tower: M3 passive pivot bore + wire slot + 2 top tactile buttons + buzzer cavity
        with Locations((P.CENTER_GAP_WIDTH / 2 + 2.0, P.HINGE_Y, P.HINGE_Z)):
            Cylinder(
                radius=P.M3_CLEARANCE_D / 2,
                height=18.0,
                rotation=(0, 90, 0),
                mode=Mode.SUBTRACT,
            )
        # Wire pass-through slot below right hinge
        with Locations((P.CENTER_GAP_WIDTH / 2 + 1.0, P.HINGE_Y - 8.0, P.HINGE_Z - 10.0)):
            Cylinder(
                radius=3.2,
                height=16.0,
                rotation=(0, 90, 0),
                mode=Mode.SUBTRACT,
            )
        # Right tower internal cavity open from rear
        with Locations((tower_cx, (P.HOUSING_DEPTH - P.WALL_THICKNESS) / 2 - 0.5, 42.0)):
            Box(P.TOWER_WIDTH - 6.0, P.HOUSING_DEPTH - P.WALL_THICKNESS + 1.0, 44.0, mode=Mode.SUBTRACT)

        # 2x Top tactile button holes on right tower top (Z=72)
        with Locations((tower_cx - 4.5, 12.0, P.HOUSING_TOWER_HEIGHT), (tower_cx + 4.5, 12.0, P.HOUSING_TOWER_HEIGHT)):
            Cylinder(radius=1.8, height=10.0, mode=Mode.SUBTRACT)

        # Passive buzzer acoustic grille on right side wall (X=+73)
        for dz in (-3.0, 0.0, 3.0):
            with Locations((P.HOUSING_WIDTH / 2, 14.0, 32.0 + dz)):
                Box(8.0, 8.0, 1.4, mode=Mode.SUBTRACT)

        # 7. USB-C port cutout on right side wall (X=+73, Z=12) for flat desk/door routing
        with Locations((P.HOUSING_WIDTH / 2, 12.5, 12.0)):
            Box(12.0, 13.0, 7.6, mode=Mode.SUBTRACT)

        # 8. Add 4x internal M3 screw bosses flush with rear plane Y=0
        for bx, bz in P.REAR_BOSS_POSITIONS:
            with Locations((bx, 6.0, bz)):
                Cylinder(radius=3.8, height=12.0, rotation=(90, 0, 0))
            with Locations((bx, 5.0, bz)):
                Cylinder(
                    radius=P.M3_PILOT_D / 2,
                    height=12.0,
                    rotation=(90, 0, 0),
                    mode=Mode.SUBTRACT,
                )

        # 9. Bottom elephant's-foot chamfer (0.5mm)
        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.1)
        if bottom_edges:
            chamfer(bottom_edges, length=P.BOTTOM_CHAMFER)

    return label_shape(bp.part, "base_housing", "main_enclosure")


def gen_step():
    return make_base_housing()
