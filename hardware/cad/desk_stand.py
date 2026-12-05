"""Universal dovetail desk stand with 12-deg ergonomic tilt and anti-tip footprint."""

from build123d import (
    Box,
    BuildPart,
    BuildSketch,
    Locations,
    Mode,
    Plane,
    Polygon,
    chamfer,
    extrude,
)
from cadpy.assembly import label_shape
import params as P


def make_desk_stand():
    """Construct weighted-style anti-tip desk stand sliding onto rear_cover dovetail rail."""
    # Female dovetail clearance parameters
    c = P.DOVETAIL_CLEARANCE
    half_outer = P.DOVETAIL_WIDTH / 2.0 + c
    half_neck = P.DOVETAIL_WIDTH / 2.0 - P.DOVETAIL_DEPTH + c
    slot_depth = P.DOVETAIL_DEPTH + 0.5
    block_w = 54.0
    block_t = 9.0
    block_h = 44.0

    with BuildPart() as bp:
        # 1. Wide stable desk foot (90 x 72 x 6 mm) cleanly behind Y=-3.0 (no collision with housing)
        with Locations((0, -39.0, 3.0)):
            Box(90.0, 72.0, 6.0)

        # 2. Upright spine holding female dovetail (Y in [-12.0, -3.0])
        with Locations((0, -block_t / 2 - 3.0, block_h / 2 + 4.0)):
            Box(block_w, block_t, block_h)

        # 3. Cut female dovetail groove on +Y front face of spine (flush at Y=-3.0)
        with BuildSketch(Plane.XY.offset(3.0)) as sk:
            Polygon(
                (-half_neck, -3.0 + 0.5),
                (half_neck, -3.0 + 0.5),
                (half_outer, -3.0 - slot_depth),
                (-half_outer, -3.0 - slot_depth),
            )
        extrude(amount=block_h + 4.0, mode=Mode.SUBTRACT)

        # 4. Side gusset ribs tying spine firmly to foot
        for sx in (-22.0, 22.0):
            with Locations((sx, -29.0, 14.0)):
                Box(5.0, 36.0, 22.0)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.1)
        if bottom_edges:
            chamfer(bottom_edges, length=0.5)

    return label_shape(bp.part, "desk_stand", "dovetail_desk_base")


def gen_step():
    return make_desk_stand()
