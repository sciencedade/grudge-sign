"""Build all 23 SolidWorks 2022 .SLDPRT files for V2 Wireless Battery Edition."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import parts_electronics as pe
import parts_enclosure as penc
import sw_utils as swu

ROOT = SCRIPTS_DIR.parent
PARTS_DIR = ROOT / "parts"
STL_DIR = ROOT / "exports" / "stl"


def build_all_parts(start_idx: int = 1) -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    STL_DIR.mkdir(parents=True, exist_ok=True)

    sw_app = swu.connect_solidworks(visible=True, batch_mode=True)
    try:
        sw_app.CloseAllDocuments(True)
        steps = [
            (1, lambda: penc.build_part_01_base_housing(sw_app, PARTS_DIR, STL_DIR)),
            (2, lambda: penc.build_part_02_rear_cover(sw_app, PARTS_DIR, STL_DIR)),
            (3, lambda: penc.build_part_03_flip_plaque(sw_app, PARTS_DIR, STL_DIR)),
            (4, lambda: penc.build_part_04_desk_stand(sw_app, PARTS_DIR, STL_DIR)),
            (5, lambda: penc.build_part_05_door_hook(sw_app, PARTS_DIR, STL_DIR)),
            (6, lambda: pe.build_part_06_esp32(sw_app, PARTS_DIR)),
            (8, lambda: pe.build_part_08_mg90s(sw_app, PARTS_DIR)),
            (9, lambda: pe.build_part_09_eink(sw_app, PARTS_DIR)),
            (10, lambda: pe.build_part_10_switch(sw_app, PARTS_DIR)),
            (11, lambda: pe.build_part_11_buzzer(sw_app, PARTS_DIR)),
            (12, lambda: pe.build_part_12_cap(sw_app, PARTS_DIR)),
            (13, lambda: pe.build_part_13_mosfet(sw_app, PARTS_DIR)),
            (14, lambda: pe.build_fastener(sw_app, PARTS_DIR, "14_M3x8_SHCS.SLDPRT", 5.5, 3.0, 2.5, 8.0, (52, 56, 62))),
            (15, lambda: pe.build_fastener(sw_app, PARTS_DIR, "15_M3x14_Hinge_Bolt.SLDPRT", 5.5, 3.0, 2.5, 14.0, (196, 200, 206))),
            (16, lambda: pe.build_fastener(sw_app, PARTS_DIR, "16_M25x4_Bolt.SLDPRT", 4.2, 1.0, 2.0, 4.0, (196, 200, 206))),
            (17, lambda: pe.build_fastener(sw_app, PARTS_DIR, "17_M2x6_Servo_Screw.SLDPRT", 3.8, 1.8, 1.7, 6.0, (52, 56, 62))),
            (18, lambda: pe.build_part_18_servo_horn(sw_app, PARTS_DIR)),
            (19, lambda: pe.build_part_19_am312_pir(sw_app, PARTS_DIR)),
            (20, lambda: pe.build_part_20_lipo_103450(sw_app, PARTS_DIR)),
            (21, lambda: pe.build_part_21_tp4056(sw_app, PARTS_DIR)),
            (22, lambda: pe.build_part_22_sx1308(sw_app, PARTS_DIR)),
            (23, lambda: pe.build_part_23_slide_switch(sw_app, PARTS_DIR)),
            (24, lambda: pe.build_part_24_magnet(sw_app, PARTS_DIR)),
        ]
        only_set = None
        if "--only" in sys.argv:
            raw = sys.argv[sys.argv.index("--only") + 1]
            only_set = {int(x) for x in raw.split(",")}
        for idx, fn in steps:
            if (only_set is not None and idx in only_set) or (only_set is None and idx >= start_idx):
                fn()
        print("ALL V2 BATTERY EDITION SOLIDWORKS PARTS BUILT SUCCESSFULLY!")
    finally:
        swu.restore_solidworks(sw_app)


if __name__ == "__main__":
    start = int(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 1
    build_all_parts(start)
