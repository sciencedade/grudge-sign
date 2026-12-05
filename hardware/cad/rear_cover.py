"""Rear cover plate with integrated universal dovetail slide rail for desk stand & door mount."""

from build123d import (
    Box,
    BuildPart,
    BuildSketch,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Polygon,
    extrude,
)
from cadpy.assembly import label_shape
import params as P


def make_rear_cover():
    """Construct rear cover closing Y=0..3mm with male dovetail rail at Y=-7.5..-3mm."""
    with BuildPart() as bp:
        # 1. Main rear plate: Y in [-3.0, 0.0]
        with Locations((0, -P.REAR_COVER_THICKNESS / 2, P.HOUSING_CENTER_HEIGHT / 2)):
            Box(P.HOUSING_WIDTH, P.REAR_COVER_THICKNESS, P.HOUSING_CENTER_HEIGHT)

        # 2. Integrated male dovetail slide rail on rear face (extruded vertically in +Z)
        half_outer = P.DOVETAIL_WIDTH / 2.0
        half_neck = half_outer - P.DOVETAIL_DEPTH  # 45-deg bevel
        rail_y_back = -P.REAR_COVER_THICKNESS
        rail_y_front = rail_y_back - P.DOVETAIL_DEPTH

        with BuildSketch(
            Plane.XY.offset(P.DOVETAIL_CENTER_Z - P.DOVETAIL_HEIGHT / 2)
        ) as sk:
            Polygon(
                (-half_neck, rail_y_back),
                (half_neck, rail_y_back),
                (half_outer, rail_y_front),
                (-half_outer, rail_y_front),
            )
        extrude(amount=P.DOVETAIL_HEIGHT)

        # 3. 4x M3 clearance holes matching base_housing bosses
        for bx, bz in P.REAR_BOSS_POSITIONS:
            with Locations((bx, -P.REAR_COVER_THICKNESS / 2, bz)):
                Cylinder(
                    radius=P.M3_CLEARANCE_D / 2,
                    height=P.REAR_COVER_THICKNESS + 2.0,
                    rotation=(90, 0, 0),
                    mode=Mode.SUBTRACT,
                )

    return label_shape(bp.part, "rear_cover", "backplate_with_dovetail")


def gen_step():
    return make_rear_cover()
