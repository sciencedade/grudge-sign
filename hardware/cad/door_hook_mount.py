"""Universal dovetail door-hook / VHB wall mount bracket."""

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


def make_door_hook_mount():
    """Construct flat door-hanging bracket with VHB pad, keyhole slots, and top eyelet."""
    c = P.DOVETAIL_CLEARANCE
    half_outer = P.DOVETAIL_WIDTH / 2.0 + c
    half_neck = P.DOVETAIL_WIDTH / 2.0 - P.DOVETAIL_DEPTH + c
    slot_depth = P.DOVETAIL_DEPTH + 0.5

    plate_w = 64.0
    plate_h = 58.0
    plate_t = 9.0

    with BuildPart() as bp:
        # 1. Main bracket plate cleanly behind rear_cover (Y in [-12.0, -3.0])
        with Locations((0, -plate_t / 2 - 3.0, P.DOVETAIL_CENTER_Z + 4.0)):
            Box(plate_w, plate_t, plate_h)

        # 2. Cut female dovetail groove on +Y side (flush at Y=-3.0)
        with BuildSketch(Plane.XY.offset(P.DOVETAIL_CENTER_Z - P.DOVETAIL_HEIGHT / 2 - 2.0)) as sk:
            Polygon(
                (-half_neck, -3.0 + 0.5),
                (half_neck, -3.0 + 0.5),
                (half_outer, -3.0 - slot_depth),
                (-half_outer, -3.0 - slot_depth),
            )
        extrude(amount=P.DOVETAIL_HEIGHT + 4.0, mode=Mode.SUBTRACT)

        # 3. Upper lanyard / over-door hook eyelet at top (Z = 60..66)
        with Locations((0, -plate_t / 2 - 3.0, P.DOVETAIL_CENTER_Z + plate_h / 2 + 1.0)):
            Cylinder(radius=4.5, height=plate_t, rotation=(90, 0, 0), mode=Mode.SUBTRACT)

        # 4. Dual M4 keyhole hanger holes on left/right wings
        for sx in (-25.0, 25.0):
            with Locations((sx, -plate_t / 2 - 3.0, P.DOVETAIL_CENTER_Z + 12.0)):
                Cylinder(radius=2.3, height=plate_t + 2.0, rotation=(90, 0, 0), mode=Mode.SUBTRACT)
            with Locations((sx, -plate_t / 2 - 3.0, P.DOVETAIL_CENTER_Z + 6.0)):
                Cylinder(radius=4.2, height=plate_t + 2.0, rotation=(90, 0, 0), mode=Mode.SUBTRACT)

    return label_shape(bp.part, "door_hook_mount", "dovetail_door_hanger")


def gen_step():
    return make_door_hook_mount()
