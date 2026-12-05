"""Build SolidWorks 2022 datasheet-accurate multi-body electronics & fasteners (parts 06..17)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import sw_params as P
import sw_utils as swu


def _color(bodies: list[Any], rgb: tuple[int, int, int], metallic: bool = False) -> None:
    for b in bodies:
        swu.set_body_appearance(b, rgb, transparency=0.0, metallic=metallic)


def build_part_06_esp32(sw_app: Any, out_dir: Path) -> Path:
    """ESP32-S3-DevKitC-1 (69.0 x 25.4 mm), USB-C receptacles pointing +X, RF can on -X."""
    print("[6/17] Building 06_ESP32_S3_DevKitC1.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]

        # 1) Matte black PCB: X in [-34.5, +34.5], Y in [-12.7, +12.7], Z in [0.0, 1.6]
        _, pcb = swu.draw_rect_extrude(doc, front, -34.5, -12.7, 34.5, 12.7, 1.6, merge=False)
        _color(pcb, (28, 30, 34))

        p_top = swu.create_offset_plane(doc, front, 1.6, "Plane_PCB_Top")
        # 2) ESP32-S3-WROOM-1 RF Module + PCB antenna overhang on -X
        _, wroom_pcb = swu.draw_rect_extrude(doc, p_top.Name, -34.5, -9.0, -9.0, 9.0, 0.8, merge=False)
        _color(wroom_pcb, (22, 24, 28))
        p_wroom = swu.create_offset_plane(doc, front, 2.4, "Plane_WROOM_Can")
        _, shield = swu.draw_rect_extrude(doc, p_wroom.Name, -27.5, -8.5, -9.5, 8.5, 2.6, merge=False)
        _color(shield, (206, 210, 216), metallic=True)

        # 3) Dual USB-C receptacles on +X edge (Native USB + UART bridge)
        for uy in (-6.0, 6.0):
            _, usb = swu.draw_rect_extrude(doc, p_top.Name, 26.8, uy - 4.45, 34.5, uy + 4.45, 3.2, merge=False)
            _color(usb, (198, 202, 208), metallic=True)

        # 4) BOOT & RST micro tactile switches + CP2102 IC + AMS1117 regulator
        for by in (-10.2, 10.2):
            _, swb = swu.draw_rect_extrude(doc, p_top.Name, 17.0, by - 1.8, 21.5, by + 1.8, 1.5, merge=False)
            _color(swb, (190, 194, 200), metallic=True)
        _, ic1 = swu.draw_rect_extrude(doc, p_top.Name, 4.0, -2.5, 9.0, 2.5, 1.1, merge=False)
        _, ic2 = swu.draw_rect_extrude(doc, p_top.Name, 12.0, -2.5, 18.0, 2.5, 1.4, merge=False)
        _color(ic1 + ic2, (20, 20, 22))

        # 5) Dual 22-pin header rows on -Z underside (Z in [-2.5, 0.0] plastic + [-8.5, -2.5] gold pins)
        for py in (-11.43, 11.43):
            _, hdr = swu.draw_rect_extrude(doc, front, -26.5, py - 1.25, 28.5, py + 1.25, 2.5, flip=True, merge=False)
            _color(hdr, (32, 34, 38))
        p_pin_base = swu.create_offset_plane(doc, front, -2.5, "Plane_Pin_Base")
        before_pins = {b.Name for b in (doc.GetBodies2(swu.SW_BODY_SOLID, True) or ())}
        doc.ClearSelection2(True)
        swu.select_by_id(doc, p_pin_base.Name, "PLANE")
        sm = doc.SketchManager
        sm.InsertSketch(True)
        with swu.sketch_guard(doc):
            for i in range(22):
                px = -25.4 + i * 2.54
                for py in (-11.43, 11.43):
                    sm.CreateCornerRectangle(
                        swu.mm(px - 0.32), swu.mm(py - 0.32), 0.0,
                        swu.mm(px + 0.32), swu.mm(py + 0.32), 0.0,
                    )
        sm.InsertSketch(True)
        sk_pins = [
            f for f in doc.FeatureManager.GetFeatures(True)
            if swu._val(f.GetTypeName2) in ("ProfileFeature", "3DProfileFeature")
        ][-1]
        swu.extrude_sketch(doc, sk_pins, 5.5, flip=True, merge=False)
        pin_bodies = [
            b for b in (doc.GetBodies2(swu.SW_BODY_SOLID, True) or ())
            if b.Name not in before_pins
        ]
        _color(pin_bodies, (218, 178, 72), metallic=True)

        swu.rebuild_and_check(doc)
        out = swu.save_doc(doc, out_dir / "06_ESP32_S3_DevKitC1.SLDPRT")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_07_radar(sw_app: Any, out_dir: Path) -> Path:
    """HLK-LD2410C 24GHz mmWave Radar (22.0 x 16.0 mm) with 4x copper patch antennas on +Z."""
    print("[7/17] Building 07_HLK_LD2410C_Radar.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]

        # 1) Dark blue PCB: Z in [0.0, 1.2]
        _, pcb = swu.draw_rect_extrude(doc, front, -11.0, -8.0, 11.0, 8.0, 1.2, merge=False)
        _color(pcb, (24, 62, 132))

        # 2) 4x Copper 24GHz microstrip patch antenna pads on front +Z face (Z in [1.2, 1.35])
        p_front = swu.create_offset_plane(doc, front, 1.2, "Plane_Radar_Front")
        for px in (-6.2, -2.1, 2.1, 6.2):
            _, patch = swu.draw_rect_extrude(doc, p_front.Name, px - 1.5, -5.0, px + 1.5, 5.0, 0.15, merge=False)
            _color(patch, (224, 176, 64), metallic=True)

        # 3) Rear RF shield can + 5-pin 1.27mm header on -Z face
        _, can = swu.draw_rect_extrude(doc, front, -7.5, -5.5, 4.5, 5.5, 2.2, flip=True, merge=False)
        _color(can, (206, 210, 216), metallic=True)
        _, hdr = swu.draw_rect_extrude(doc, front, 6.5, -5.5, 9.8, 5.5, 3.0, flip=True, merge=False)
        _color(hdr, (240, 240, 236))

        swu.rebuild_and_check(doc)
        out = swu.save_doc(doc, out_dir / "07_HLK_LD2410C_Radar.SLDPRT")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_08_mg90s(sw_app: Any, out_dir: Path) -> Path:
    """
    MG90S Metal-Gear Micro Servo (non-overlapping multi-body):
    Local origin at case front face (X=0) centered on spline axis:
      - Rear body:   X in [-22.5, -7.5], Y in [-17.0, +5.8], Z in [-6.1, +6.1]
      - Flange ears: X in [-7.5, -5.0], Y in [-21.85, +10.65], Z in [-6.1, +6.1]
      - Front case:  X in [-5.0, 0.0],  Y in [-17.0, +5.8], Z in [-6.1, +6.1]
      - Gear turret: X in [0.0, +1.0],  Ø11.8 mm
      - Brass spline: X in [+1.0, +5.0], Ø4.9 mm
    """
    print("[8/18] Building 08_MG90S_Servo.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        right = planes["right"]["name"]

        # 1) Rear body: X in [-22.5, -7.5]
        p_m75 = swu.create_offset_plane(doc, right, -7.5, "Plane_Servo_Rear")
        _, body_rear = swu.draw_rect_extrude(doc, p_m75.Name, -6.1, -17.0, 6.1, 5.8, 15.0, flip=True, merge=False)
        _color(body_rear, (30, 56, 102))

        # 2) Mounting flange ears: X in [-7.5, -5.0], Y in [-21.85, +10.65]
        p_fl = swu.create_offset_plane(doc, right, -5.0, "Plane_Servo_Flange")
        _, flange = swu.draw_rect_extrude(doc, p_fl.Name, -6.1, -21.85, 6.1, 10.65, 2.5, flip=True, merge=False)
        _color(flange, (34, 62, 112))
        swu.draw_circle_cut(doc, p_fl.Name, 0.0, -19.55, 1.1, 3.0, flip_dir=False)
        swu.draw_circle_cut(doc, p_fl.Name, 0.0, 8.35, 1.1, 3.0, flip_dir=False)

        # 3) Front case ahead of flange: X in [-5.0, 0.0]
        _, body_front = swu.draw_rect_extrude(doc, right, -6.1, -17.0, 6.1, 5.8, 5.0, flip=True, merge=False)
        _color(body_front, (30, 56, 102))

        # 4) Gear turret: X in [0.0, +1.0], Ø11.8 mm (clear inside housing Ø12.6 bore)
        _, turret = swu.draw_circle_extrude(doc, right, 0.0, 0.0, 5.9, 1.0, flip=False, merge=False)
        _color(turret, (36, 66, 118))

        # 5) Brass metal output spline: X in [+1.0, +5.0], Ø4.9 mm
        p_tur = swu.create_offset_plane(doc, right, 1.0, "Plane_Servo_Spline")
        _, spline = swu.draw_circle_extrude(doc, p_tur.Name, 0.0, 0.0, 2.45, 4.0, flip=False, merge=False)
        _color(spline, (218, 178, 72), metallic=True)

        swu.rebuild_and_check(doc)
        out = swu.save_doc(doc, out_dir / "08_MG90S_Servo.SLDPRT")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_18_servo_horn(sw_app: Any, out_dir: Path) -> Path:
    """White nylon MG90S single-arm servo horn (rotates with Flip Plaque!)."""
    print("[18/18] Building 18_MG90S_Servo_Horn.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        right = swu.get_std_planes(doc)["right"]["name"]
        # Hub + arm pointing into Flip Plaque neck (+Z_local in [0, +11.0], Y_local in [-4.6, 0.0]) so 0..180 deg clears base housing
        swu.draw_circle_extrude(doc, right, 0.0, 0.0, 2.4, 1.8, flip=False, merge=True)
        swu.draw_rect_extrude(doc, right, -11.0, -4.6, 0.0, 0.0, 1.8, flip=False, merge=True)
        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (242, 240, 234), transparency=0.0, metallic=False)
        return swu.save_doc(doc, out_dir / "18_MG90S_Servo_Horn.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_09_eink(sw_app: Any, out_dir: Path) -> Path:
    """
    Waveshare 2.9" E-Ink V2 Module (89.5 x 38.0 mm PCB, 79.0 x 36.7 glass, 66.9 x 29.05 paper).
    Local origin at center of PCB front face (Z=0):
      - PCB: Z in [0.0, 1.6]
      - Glass frame: Z in [-1.0, 0.0]
      - Warm E-Ink paper active window: Z in [-1.1, -1.0] (faces -Z)
    """
    print("[9/17] Building 09_Waveshare_29_EInk_V2.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]

        # 1) Waveshare Blue PCB: Z in [0.0, 1.6]
        _, pcb = swu.draw_rect_extrude(doc, front, -44.75, -19.0, 44.75, 19.0, 1.6, merge=False)
        _color(pcb, (24, 76, 152))
        for sx in (-1, 1):
            for sy in (-1, 1):
                swu.draw_circle_cut(doc, front, sx * P.EPD_MOUNT_DX, sy * P.EPD_MOUNT_DY, 1.35, 3.0, flip_dir=True)

        # 2) Glass panel outer bezel: Z in [-1.0, 0.0]
        _, glass = swu.draw_rect_extrude(doc, front, -39.5, -18.35, 39.5, 18.35, 1.0, flip=True, merge=False)
        _color(glass, (42, 44, 48))

        # 3) Active warm paper-white E-Ink screen face: Z in [-1.1, -1.0]
        p_glass = swu.create_offset_plane(doc, front, -1.0, "Plane_EPD_Face")
        _, paper = swu.draw_rect_extrude(doc, p_glass.Name, -33.45, -14.5, 33.45, 14.5, 0.1, flip=True, merge=False)
        _color(paper, (242, 238, 228))

        # 4) Rear 8-pin JST-PH connector & amber FPC flex tail on +Z side (Z in [1.6, 4.6])
        p_rear = swu.create_offset_plane(doc, front, 1.6, "Plane_EPD_Rear")
        _, jst = swu.draw_rect_extrude(doc, p_rear.Name, 36.0, -7.5, 42.5, 7.5, 2.2, merge=False)
        _color(jst, (242, 240, 236))
        _, fpc = swu.draw_rect_extrude(doc, p_rear.Name, 28.0, -5.0, 36.0, 5.0, 0.3, merge=False)
        _color(fpc, (214, 134, 34))

        swu.rebuild_and_check(doc)
        out = swu.save_doc(doc, out_dir / "09_Waveshare_29_EInk_V2.SLDPRT")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_10_switch(sw_app: Any, out_dir: Path) -> Path:
    """6x6x7mm Tactile Push Switch (plunger faces +Y)."""
    print("[10/17] Building 10_Tactile_Switch_6x6.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        top = swu.get_std_planes(doc)["top"]["name"]
        _, body = swu.draw_rect_extrude(doc, top, -3.0, -3.0, 3.0, 3.0, 3.2, merge=False)
        _color(body, (38, 40, 44))
        p32 = swu.create_offset_plane(doc, top, 3.2, "Plane_SW_Cap")
        _, cap = swu.draw_rect_extrude(doc, p32.Name, -2.9, -2.9, 2.9, 2.9, 0.4, merge=False)
        _color(cap, (198, 202, 208), metallic=True)
        p36 = swu.create_offset_plane(doc, top, 3.6, "Plane_SW_Stem")
        _, stem = swu.draw_circle_extrude(doc, p36.Name, 0.0, 0.0, 1.75, 3.4, merge=False)
        _color(stem, (28, 28, 30))
        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "10_Tactile_Switch_6x6.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_11_buzzer(sw_app: Any, out_dir: Path) -> Path:
    """12mm Passive Piezo Buzzer (Ø12.0 x 9.5mm, axis along +X)."""
    print("[11/17] Building 11_Piezo_Buzzer_12mm.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        right = swu.get_std_planes(doc)["right"]["name"]
        _, shell = swu.draw_circle_extrude(doc, right, 0.0, 0.0, 6.0, 9.5, flip=True, merge=False)
        _color(shell, (32, 34, 38))
        swu.draw_circle_cut(doc, right, 0.0, 0.0, 1.6, 2.0, flip_dir=False)
        p_in = swu.create_offset_plane(doc, right, -2.0, "Plane_Piezo_Disc")
        _, disc = swu.draw_circle_extrude(doc, p_in.Name, 0.0, 0.0, 1.5, 0.2, flip=False, merge=False)
        _color(disc, (218, 178, 72), metallic=True)
        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "11_Piezo_Buzzer_12mm.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_12_cap(sw_app: Any, out_dir: Path) -> Path:
    """1000uF 10V Electrolytic Capacitor (Ø10.0 x 17.0mm lying along +X)."""
    print("[12/17] Building 12_Cap_1000uF_10V.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        right = swu.get_std_planes(doc)["right"]["name"]
        _, sleeve = swu.draw_circle_extrude(doc, right, 0.0, 0.0, 5.0, 16.5, merge=False)
        _color(sleeve, (26, 48, 96))
        p_top = swu.create_offset_plane(doc, right, 16.5, "Plane_Cap_Alu")
        _, alu = swu.draw_circle_extrude(doc, p_top.Name, 0.0, 0.0, 4.7, 0.5, merge=False)
        _color(alu, (214, 218, 224), metallic=True)
        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "12_Cap_1000uF_10V.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_13_mosfet(sw_app: Any, out_dir: Path) -> Path:
    """AO3400 MOSFET Switch Module (18.0 x 14.0 x 1.6mm)."""
    print("[13/17] Building 13_AO3400_MOSFET_Module.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        _, pcb = swu.draw_rect_extrude(doc, front, -9.0, -7.0, 9.0, 7.0, 1.6, merge=False)
        _color(pcb, (30, 118, 62))
        p_top = swu.create_offset_plane(doc, front, 1.6, "Plane_FET_Top")
        _, fet = swu.draw_rect_extrude(doc, p_top.Name, -1.5, -1.0, 1.5, 1.0, 1.1, merge=False)
        _color(fet, (22, 22, 24))
        _, hdr = swu.draw_rect_extrude(doc, p_top.Name, -6.5, -4.0, -4.0, 4.0, 2.5, merge=False)
        _color(hdr, (218, 178, 72), metallic=True)
        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "13_AO3400_MOSFET_Module.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_fastener(
    sw_app: Any, out_dir: Path, filename: str, head_d: float, head_h: float, shank_d: float, shank_l: float, rgb: tuple[int, int, int]
) -> Path:
    """Socket Head Cap Screw along +Z (head Z in [0, head_h], shank Z in [-shank_l, 0])."""
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        swu.draw_circle_extrude(doc, front, 0.0, 0.0, head_d / 2.0, head_h, flip=False, merge=True)
        swu.draw_circle_extrude(doc, front, 0.0, 0.0, shank_d / 2.0, shank_l, flip=True, merge=True)
        p_top = swu.create_offset_plane(doc, front, head_h, "Plane_Bolt_Top")
        swu.draw_circle_cut(doc, p_top.Name, 0.0, 0.0, head_d * 0.25, head_h * 0.5, flip_dir=False)
        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, rgb, transparency=0.0, metallic=True)
        return swu.save_doc(doc, out_dir / filename)
    finally:
        swu.close_doc(sw_app, doc)
