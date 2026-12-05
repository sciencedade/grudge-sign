"""Build SolidWorks 2022 multi-body electronics, battery modules, magnets & fasteners (parts 06..24)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import sw_params as P
import sw_utils as swu


def _color(bodies: list[Any], rgb: tuple[int, int, int], metallic: bool = False) -> None:
    for b in bodies:
        swu.set_body_appearance(b, rgb, transparency=0.0, metallic=metallic)


def build_part_06_esp32(sw_app: Any, out_dir: Path) -> Path:
    print("[6/23] Building 06_ESP32_S3_DevKitC1.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        _, pcb = swu.draw_rect_extrude(doc, front, -34.5, -12.7, 34.5, 12.7, 1.6, merge=False)
        _color(pcb, (28, 30, 34))

        p_top = swu.create_offset_plane(doc, front, 1.6, "Plane_PCB_Top")
        _, wroom_pcb = swu.draw_rect_extrude(doc, p_top.Name, -34.5, -9.0, -9.0, 9.0, 0.8, merge=False)
        _color(wroom_pcb, (22, 24, 28))
        p_wroom = swu.create_offset_plane(doc, front, 2.4, "Plane_WROOM_Can")
        _, shield = swu.draw_rect_extrude(doc, p_wroom.Name, -27.5, -8.5, -9.5, 8.5, 2.6, merge=False)
        _color(shield, (206, 210, 216), metallic=True)

        for uy in (-6.0, 6.0):
            _, usb = swu.draw_rect_extrude(doc, p_top.Name, 26.8, uy - 4.45, 34.5, uy + 4.45, 3.2, merge=False)
            _color(usb, (198, 202, 208), metallic=True)

        for by in (-10.2, 10.2):
            _, swb = swu.draw_rect_extrude(doc, p_top.Name, 17.0, by - 1.8, 21.5, by + 1.8, 1.5, merge=False)
            _color(swb, (190, 194, 200), metallic=True)
        _, ic1 = swu.draw_rect_extrude(doc, p_top.Name, 4.0, -2.5, 9.0, 2.5, 1.1, merge=False)
        _, ic2 = swu.draw_rect_extrude(doc, p_top.Name, 12.0, -2.5, 18.0, 2.5, 1.4, merge=False)
        _color(ic1 + ic2, (20, 20, 22))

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
        return swu.save_doc(doc, out_dir / "06_ESP32_S3_DevKitC1.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_08_mg90s(sw_app: Any, out_dir: Path) -> Path:
    print("[8/23] Building 08_MG90S_Servo.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        right = swu.get_std_planes(doc)["right"]["name"]
        p_m75 = swu.create_offset_plane(doc, right, -7.5, "Plane_Servo_Rear")
        _, body_rear = swu.draw_rect_extrude(doc, p_m75.Name, -6.1, -17.0, 6.1, 5.8, 15.0, flip=True, merge=False)
        _color(body_rear, (30, 56, 102))

        p_fl = swu.create_offset_plane(doc, right, -5.0, "Plane_Servo_Flange")
        _, flange = swu.draw_rect_extrude(doc, p_fl.Name, -6.1, -21.85, 6.1, 10.65, 2.5, flip=True, merge=False)
        _color(flange, (34, 62, 112))
        swu.draw_circle_cut(doc, p_fl.Name, 0.0, -19.55, 1.1, 3.0, flip_dir=False)
        swu.draw_circle_cut(doc, p_fl.Name, 0.0, 8.35, 1.1, 3.0, flip_dir=False)

        _, body_front = swu.draw_rect_extrude(doc, right, -6.1, -17.0, 6.1, 5.8, 5.0, flip=True, merge=False)
        _color(body_front, (30, 56, 102))

        _, turret = swu.draw_circle_extrude(doc, right, 0.0, 0.0, 5.9, 1.0, flip=False, merge=False)
        _color(turret, (36, 66, 118))

        p_tur = swu.create_offset_plane(doc, right, 1.0, "Plane_Servo_Spline")
        _, spline = swu.draw_circle_extrude(doc, p_tur.Name, 0.0, 0.0, 2.45, 4.0, flip=False, merge=False)
        _color(spline, (218, 178, 72), metallic=True)

        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "08_MG90S_Servo.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_18_servo_horn(sw_app: Any, out_dir: Path) -> Path:
    print("[18/23] Building 18_MG90S_Servo_Horn.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        right = swu.get_std_planes(doc)["right"]["name"]
        swu.draw_circle_extrude(doc, right, 0.0, 0.0, 2.4, 1.8, flip=False, merge=True)
        swu.draw_rect_extrude(doc, right, -8.4, -3.6, 0.0, 0.0, 1.8, flip=False, merge=True)
        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (242, 240, 234), transparency=0.0, metallic=False)
        return swu.save_doc(doc, out_dir / "18_MG90S_Servo_Horn.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_09_eink(sw_app: Any, out_dir: Path) -> Path:
    print("[9/23] Building 09_Waveshare_29_EInk_V2.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        _, pcb = swu.draw_rect_extrude(doc, front, -44.75, -19.0, 44.75, 19.0, 1.6, merge=False)
        _color(pcb, (24, 76, 152))
        for sx in (-1, 1):
            for sy in (-1, 1):
                swu.draw_circle_cut(doc, front, sx * P.EPD_MOUNT_DX, sy * P.EPD_MOUNT_DY, 1.35, 3.0, flip_dir=True)

        _, glass = swu.draw_rect_extrude(doc, front, -39.5, -18.35, 39.5, 18.35, 1.0, flip=True, merge=False)
        _color(glass, (42, 44, 48))

        p_glass = swu.create_offset_plane(doc, front, -1.0, "Plane_EPD_Face")
        _, paper = swu.draw_rect_extrude(doc, p_glass.Name, -33.45, -14.5, 33.45, 14.5, 0.1, flip=True, merge=False)
        _color(paper, (242, 238, 228))

        p_rear = swu.create_offset_plane(doc, front, 1.6, "Plane_EPD_Rear")
        _, jst = swu.draw_rect_extrude(doc, p_rear.Name, 36.0, -7.5, 42.5, 7.5, 2.2, merge=False)
        _color(jst, (242, 240, 236))
        _, fpc = swu.draw_rect_extrude(doc, p_rear.Name, 28.0, -5.0, 36.0, 5.0, 0.3, merge=False)
        _color(fpc, (214, 134, 34))

        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "09_Waveshare_29_EInk_V2.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_10_switch(sw_app: Any, out_dir: Path) -> Path:
    print("[10/23] Building 10_Tactile_Switch_6x6.SLDPRT ...")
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
    print("[11/23] Building 11_Piezo_Buzzer_12mm.SLDPRT ...")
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
    print("[12/23] Building 12_Cap_1000uF_10V.SLDPRT ...")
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
    print("[13/23] Building 13_AO3400_MOSFET_Module.SLDPRT ...")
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


# ---------------------------------------------------------------------------
# Wireless Battery Edition Dedicated Multi-Body Components (19..24)
# ---------------------------------------------------------------------------

def build_part_19_am312_pir(sw_app: Any, out_dir: Path) -> Path:
    """AM312 Mini Pyroelectric PIR Sensor (12.5x12.5mm PCB, Ø10mm Fresnel lens, 3 rear pins)."""
    print("[19/23] Building 19_AM312_PIR_Sensor.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        # 1) Green PCB: Z in [0.0, 1.2]
        _, pcb = swu.draw_rect_extrude(doc, front, -6.25, -6.25, 6.25, 6.25, 1.2, merge=False)
        _color(pcb, (28, 114, 62))
        # 2) Silver sensor barrel + white Fresnel dome: Z in [1.2, 9.7]
        p12 = swu.create_offset_plane(doc, front, 1.2, "Plane_PIR_Neck")
        _, neck = swu.draw_circle_extrude(doc, p12.Name, 0.0, 0.0, 4.7, 3.0, merge=False)
        _color(neck, (200, 204, 210), metallic=True)
        p42 = swu.create_offset_plane(doc, front, 4.2, "Plane_PIR_Dome")
        _, dome = swu.draw_circle_extrude(doc, p42.Name, 0.0, 0.0, 5.0, 5.5, merge=False)
        _color(dome, (246, 246, 244))
        # 3) Rear 3-pin header on -Z face (Z in [-4.0, 0.0])
        for px in (-2.54, 0.0, 2.54):
            _, pin = swu.draw_rect_extrude(doc, front, px - 0.35, -0.35, px + 0.35, 0.35, 4.0, flip=True, merge=False)
            _color(pin, (218, 178, 72), metallic=True)
        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "19_AM312_PIR_Sensor.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_20_lipo_103450(sw_app: Any, out_dir: Path) -> Path:
    """103450 3.7V 2000mAh LiPo Pouch Cell (50.0 x 34.0 x 9.6 mm) + Kapton BMS strip."""
    print("[20/23] Building 20_LiPo_103450_2000mAh.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        # Aluminum pouch body: X in [-24.0, +25.0] (49mm), Y in [-17.0, +17.0] (34mm), Z in [0.0, 9.6]
        _, cell = swu.draw_rect_extrude(doc, front, -24.0, -17.0, 25.0, 17.0, 9.6, merge=False)
        _color(cell, (206, 212, 220), metallic=True)
        # Amber Kapton protection BMS strip along -X edge: X in [-25.0, -24.0], Y in [-16.2, +16.2], Z in [1.0, 8.0]
        p10 = swu.create_offset_plane(doc, front, 1.0, "Plane_Batt_BMS")
        _, bms = swu.draw_rect_extrude(doc, p10.Name, -25.0, -16.2, -24.0, 16.2, 7.0, merge=False)
        _color(bms, (214, 134, 34))
        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "20_LiPo_103450_2000mAh.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_21_tp4056(sw_app: Any, out_dir: Path) -> Path:
    """TP4056 USB-C 1A LiPo Charger + DW01 Protection (26.0 x 17.0 x 4.4 mm)."""
    print("[21/23] Building 21_TP4056_USBC_Charger.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        _, pcb = swu.draw_rect_extrude(doc, front, -13.0, -8.5, 13.0, 8.5, 1.2, merge=False)
        _color(pcb, (24, 72, 148))
        p12 = swu.create_offset_plane(doc, front, 1.2, "Plane_TP_Top")
        # USB-C port flush on -X edge (X in [-13.0, -5.5], Y in [-4.5, +4.5], Z in [1.2, 4.4])
        _, usb = swu.draw_rect_extrude(doc, p12.Name, -13.0, -4.5, -5.5, 4.5, 3.2, merge=False)
        _color(usb, (200, 204, 210), metallic=True)
        _, ic = swu.draw_rect_extrude(doc, p12.Name, -2.0, -3.0, 4.0, 3.0, 1.4, merge=False)
        _color(ic, (24, 24, 26))
        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "21_TP4056_USBC_Charger.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_22_sx1308(sw_app: Any, out_dir: Path) -> Path:
    """SX1308 5V 2A Gated Boost Converter Module (28.0 x 17.0 x 6.2 mm)."""
    print("[22/23] Building 22_SX1308_5V_Boost.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        _, pcb = swu.draw_rect_extrude(doc, front, -14.0, -8.5, 14.0, 8.5, 1.2, merge=False)
        _color(pcb, (30, 118, 62))
        p12 = swu.create_offset_plane(doc, front, 1.2, "Plane_Boost_Top")
        _, ind = swu.draw_rect_extrude(doc, p12.Name, -9.0, -5.0, 1.0, 5.0, 4.8, merge=False)
        _color(ind, (52, 54, 58))
        _, pot = swu.draw_rect_extrude(doc, p12.Name, 5.0, -3.5, 11.0, 3.5, 4.2, merge=False)
        _color(pot, (34, 88, 178))
        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "22_SX1308_5V_Boost.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_23_slide_switch(sw_app: Any, out_dir: Path) -> Path:
    """SS12D00 Master Power Slide Switch protruding along -X."""
    print("[23/23] Building 23_Slide_Switch_SS12D00.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        # Metal housing: X in [0.0, 4.4], Y in [-4.3, +4.3], Z in [-1.9, +1.9]
        p_zn19 = swu.create_offset_plane(doc, front, -1.9, "Plane_SW_Z0")
        _, body = swu.draw_rect_extrude(doc, p_zn19.Name, 0.0, -4.3, 4.4, 4.3, 3.8, merge=False)
        _color(body, (196, 200, 206), metallic=True)
        # Black slide knob protruding out -X (X in [-4.0, 0.0], Y in [-1.6, +1.6], Z in [-1.4, +1.4])
        p_zn14 = swu.create_offset_plane(doc, front, -1.4, "Plane_SW_Knob")
        _, knob = swu.draw_rect_extrude(doc, p_zn14.Name, -4.0, -1.6, 0.0, 1.6, 2.8, merge=False)
        _color(knob, (28, 28, 32))
        swu.rebuild_and_check(doc)
        return swu.save_doc(doc, out_dir / "23_Slide_Switch_SS12D00.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)


def build_part_24_magnet(sw_app: Any, out_dir: Path) -> Path:
    """Ø5.0 x 1.5 mm N35 Neodymium Door-Slam Latch Magnet Disc (Z in [0.0, 1.5])."""
    print("[24/23] Building 24_Magnet_D5x1_5.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        front = swu.get_std_planes(doc)["front"]["name"]
        swu.draw_circle_extrude(doc, front, 0.0, 0.0, 2.5, 1.5, flip=False, merge=True)
        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (218, 222, 228), transparency=0.0, metallic=True)
        return swu.save_doc(doc, out_dir / "24_Magnet_D5x1_5.SLDPRT")
    finally:
        swu.close_doc(sw_app, doc)
