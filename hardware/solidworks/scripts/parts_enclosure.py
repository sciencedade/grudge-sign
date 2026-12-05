"""Build SolidWorks 2022 printable enclosure parts 01..05 for GrudgeSign."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import sw_params as P
import sw_utils as swu


def _add_dovetail_male(doc: Any, base_plane_name: str) -> None:
    """Add 45-deg male dovetail rail extruding in -Z (Z in [-7.5, -3.0], Y in [12, 50])."""
    p_y0 = swu.create_offset_plane(doc, base_plane_name, P.DOVETAIL_Y0, "Plane_Dovetail_Bot")
    doc.ClearSelection2(True)
    swu.select_by_id(doc, p_y0.Name, "PLANE")
    sm = doc.SketchManager
    sm.InsertSketch(True)
    # Top-plane sketch coords: u = +X, v = -Z
    z_back = -P.REAR_COVER_T
    z_tip = z_back - P.DOVETAIL_D
    half_out = P.DOVETAIL_W / 2.0
    half_neck = half_out - P.DOVETAIL_D
    pts = [
        (-half_neck, -z_back),
        (half_neck, -z_back),
        (half_out, -z_tip),
        (-half_out, -z_tip),
    ]
    with swu.sketch_guard(doc):
        for i in range(4):
            sm.CreateLine(
                swu.mm(pts[i][0]), swu.mm(pts[i][1]), 0.0,
                swu.mm(pts[(i + 1) % 4][0]), swu.mm(pts[(i + 1) % 4][1]), 0.0,
            )
    sm.InsertSketch(True)
    sk = doc.FeatureManager.GetFeatures(True)[-1]
    swu.extrude_sketch(doc, sk, P.DOVETAIL_H, flip=False, merge=True)


def _cut_dovetail_female(doc: Any, top_plane_name: str, y_start: float, height: float, z_face: float) -> None:
    """Cut 45-deg female dovetail slot starting at y_start extruding +Y by height (true >=0.25mm clearance)."""
    p_bot = swu.create_offset_plane(doc, top_plane_name, y_start, "Plane_Dovetail_Cut")
    doc.ClearSelection2(True)
    swu.select_by_id(doc, p_bot.Name, "PLANE")
    sm = doc.SketchManager
    sm.InsertSketch(True)
    # Keep exact 45-deg bevel (dx/dz = 1.0) while expanding +/-0.5mm beyond Z=z_face and Z=z_face-4.5
    half_out = P.DOVETAIL_W / 2.0 + P.DOVETAIL_CLEAR + 0.5
    half_neck = P.DOVETAIL_W / 2.0 - P.DOVETAIL_D + P.DOVETAIL_CLEAR - 0.5
    z_tip = z_face - (P.DOVETAIL_D + 0.5)
    pts = [
        (-half_neck, -(z_face + 0.5)),
        (half_neck, -(z_face + 0.5)),
        (half_out, -z_tip),
        (-half_out, -z_tip),
    ]
    with swu.sketch_guard(doc):
        for i in range(4):
            sm.CreateLine(
                swu.mm(pts[i][0]), swu.mm(pts[i][1]), 0.0,
                swu.mm(pts[(i + 1) % 4][0]), swu.mm(pts[(i + 1) % 4][1]), 0.0,
            )
    sm.InsertSketch(True)
    sk = doc.FeatureManager.GetFeatures(True)[-1]
    swu.cut_sketch(doc, sk, height, flip_dir=True)


def build_part_01_base_housing(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    print("[1/17] Building 01_Base_Housing.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        right = planes["right"]["name"]
        top = planes["top"]["name"]

        # 1) Main center housing body: X in [-76, +76], Y in [0, 64], Z in [0, 30]
        swu.draw_rect_extrude(doc, front, -76.0, 0.0, 76.0, P.HOUSING_CENTER_H, P.HOUSING_D, flip=False, merge=True)

        # 2) Left & right hinge towers: Y in [64, 83], Z in [0, 30]
        swu.draw_rect_extrude(doc, front, -76.0, P.HOUSING_CENTER_H, -49.0, P.HOUSING_TOWER_H, P.HOUSING_D, flip=False, merge=True)
        swu.draw_rect_extrude(doc, front, 49.0, P.HOUSING_CENTER_H, 76.0, P.HOUSING_TOWER_H, P.HOUSING_D, flip=False, merge=True)

        # 3) Main electronics cavity open from Z=0 (leaving 2.4mm front wall Z=27.6..30.0)
        # Spans X in [-46.5, +73.5], Y in [2.4, 61.6]
        swu.draw_rect_cut(doc, front, -46.5, 2.4, 73.5, 61.6, P.HOUSING_D - P.WALL_T, flip_dir=True)

        # 4) Lower Radar Chin Pocket (Z in [0, 28.6] -> 1.4mm thin RF window Z=28.6..30.0)
        swu.draw_rect_cut(doc, front, -12.2, 3.0, 12.2, 21.0, P.HOUSING_D - 1.4, flip_dir=True)

        # Subtle front radar window bezel groove on Z=30.0 (0.4mm deep)
        p_z30 = swu.create_offset_plane(doc, front, P.HOUSING_D, "Plane_Front_Z30")
        swu.draw_rect_cut(doc, p_z30.Name, -13.5, 2.5, 13.5, 21.5, 0.4, flip_dir=False)
        p_z296 = swu.create_offset_plane(doc, front, P.HOUSING_D - 0.4, "Plane_Front_Z296")
        swu.draw_rect_extrude(doc, p_z296.Name, -12.3, 3.7, 12.3, 20.3, 0.4, flip=False, merge=True)

        # 5) Left hinge tower MG90S servo pocket:
        #    - Flange clearance behind X=-55.0 (X in [-73.5, -55.0], Y in [46.5, 80.8], Z in [0, 27.8])
        #    - Central servo body pocket (X in [-55.0, -49.6], Y in [52.2, 75.6], Z in [15.2, 27.8])
        #    - Gear turret Ø12.6mm bore at (Y=69.5, Z=21.5) cleanly through X=-48.5..-56.5
        #    - 2x M2 screw pilot holes at Y = 49.95 and Y = 77.85, Z = 21.5
        swu.draw_rect_cut(doc, front, -73.5, 46.5, -55.0, 80.8, 27.8, flip_dir=True)
        p_z278 = swu.create_offset_plane(doc, front, 27.8, "Plane_Servo_Body_Cut")
        swu.draw_rect_cut(doc, p_z278.Name, -55.5, 52.2, -49.6, 75.6, 12.6, flip_dir=False)
        p_x_turret = swu.create_offset_plane(doc, right, -48.5, "Plane_LeftTower_Inner")
        swu.draw_circle_cut(doc, p_x_turret.Name, -P.HINGE_Z, P.HINGE_Y, 6.3, 8.0, flip_dir=False)
        swu.draw_circle_cut(doc, p_x_turret.Name, -P.HINGE_Z, 49.95, 0.9, 10.0, flip_dir=False)
        swu.draw_circle_cut(doc, p_x_turret.Name, -P.HINGE_Z, 77.85, 0.9, 10.0, flip_dir=False)

        # 6) Right hinge tower:
        #    - M3 passive pivot bore at (Y=69.5, Z=21.5) from X=+49.0..+69.0 + Ø6.4mm counterbore X=+68.5..+76.0
        #    - Top 2x tactile switch plunger holes & internal pocket at X=57.5, 67.5, Z=15.0
        #    - Right wall USB-C cutout (X=76.0) & Buzzer acoustic grille (Y=18.0, Z=14.0)
        p_x_rt_inner = swu.create_offset_plane(doc, right, 49.0, "Plane_RightTower_Inner")
        swu.draw_circle_cut(doc, p_x_rt_inner.Name, -P.HINGE_Z, P.HINGE_Y, P.M3_CLEAR_R, 21.0, flip_dir=True)

        # Internal pocket inside top of right tower for tactile switches (Y in [61.0, 81.4])
        swu.draw_rect_cut(doc, front, 52.0, 61.0, 73.0, 81.4, 22.0, flip_dir=True)
        p_y_top = swu.create_offset_plane(doc, top, P.HOUSING_TOWER_H, "Plane_Tower_Top")
        swu.draw_circle_cut(doc, p_y_top.Name, 57.5, -15.0, 2.0, 4.0, flip_dir=False)
        swu.draw_circle_cut(doc, p_y_top.Name, 67.5, -15.0, 2.0, 4.0, flip_dir=False)

        p_x_right = swu.create_offset_plane(doc, right, 76.0, "Plane_Right_Wall")
        # Counterbore for M3x20 hinge bolt head (X=68.5..76.0)
        swu.draw_circle_cut(doc, p_x_right.Name, -P.HINGE_Z, P.HINGE_Y, 3.2, 7.6, flip_dir=False)
        # USB-C port aligned with ESP32 receptacles at Y=38.5 +- 6.0, Z=16.1..19.3
        swu.draw_rect_cut(doc, p_x_right.Name, -22.5, 30.0, -14.0, 47.0, 5.0, flip_dir=False)
        # Buzzer acoustic slots at Y=18.0, Z=14.0
        for dy in (-3.2, 0.0, 3.2):
            swu.draw_rect_cut(doc, p_x_right.Name, -18.0, 18.0 + dy - 0.7, -10.0, 18.0 + dy + 0.7, 5.0, flip_dir=False)

        # 7) 4x Corner M3 Rear Cover Screw Bosses (Z in [0, 10], pilot Ø2.6mm)
        for bx, by in P.REAR_BOSS_XY:
            swu.draw_circle_extrude(doc, front, bx, by, 3.8, 10.0, flip=False, merge=True)
            swu.draw_circle_cut(doc, front, bx, by, P.M3_PILOT_R, 9.0, flip_dir=True)

        # 8) ESP32-S3 Internal Mounting Standoffs (Z in [16.2, 27.6], under flat bare PCB)
        for sx, sy in [(43.0, 30.5), (43.0, 46.5), (53.0, 30.5), (53.0, 46.5)]:
            p_st = swu.create_offset_plane(doc, front, 16.2, f"Plane_Standoff_{int(sx)}_{int(sy)}")
            swu.draw_circle_extrude(doc, p_st.Name, sx, sy, 1.8, 11.4, flip=False, merge=True)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (188, 184, 176), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "01_Base_Housing.SLDPRT")
        swu.export_stl(doc, stl_dir / "01_Base_Housing.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_02_rear_cover(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    print("[2/17] Building 02_Rear_Cover.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        top = planes["top"]["name"]

        # Main plate Z in [-3.0, 0.0]
        swu.draw_rect_extrude(doc, front, -76.0, 0.0, 76.0, P.HOUSING_CENTER_H, P.REAR_COVER_T, flip=True, merge=True)
        # Dovetail male rail Z in [-7.5, -3.0]
        _add_dovetail_male(doc, top)

        # 4x M3 clearance holes (Ø3.5 mm)
        for bx, by in P.REAR_BOSS_XY:
            swu.draw_circle_cut(doc, front, bx, by, P.M3_CLEAR_R, 5.0, flip_dir=False)

        # Subtle ventilation slots on upper-left & upper-right rear plate
        for vx in (-42.0, -35.0, 35.0, 42.0):
            swu.draw_rect_cut(doc, front, vx - 1.2, 22.0, vx + 1.2, 44.0, 4.0, flip_dir=False)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (50, 52, 56), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "02_Rear_Cover.SLDPRT")
        swu.export_stl(doc, stl_dir / "02_Rear_Cover.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_03_flip_plaque(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    """
    Local origin (0,0,0) on X hinge axis.
    Body spans X in [-48.3, +48.3], Y in [-46.5, 0.0], Z in [+9.5, +17.9].
    E-Ink glass faces -Z (at Z=+9.5): hidden at 0 deg, faces +Z visitor when rotated 180 deg around X!
    """
    print("[3/17] Building 03_Flip_Plaque.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        right = planes["right"]["name"]

        # 1) Main plaque plate: Z in [9.5, 17.9]
        p_z95 = swu.create_offset_plane(doc, front, P.PLAQUE_Z_OFF, "Plane_Plaque_Face")
        swu.draw_rect_extrude(
            doc, p_z95.Name, -P.PLAQUE_W / 2.0, -P.PLAQUE_H, P.PLAQUE_W / 2.0, 0.0,
            P.PLAQUE_T, flip=False, merge=True
        )

        # 2) Left & right hinge knuckles on X axis (Y=0, Z=0), plus solid neck gussets to Z=9.5
        knuckle_len = 14.0
        p_lx = swu.create_offset_plane(doc, right, -P.PLAQUE_W / 2.0, "Plane_Knuckle_L")
        swu.draw_circle_extrude(doc, p_lx.Name, 0.0, 0.0, P.KNUCKLE_R, knuckle_len, flip=False, merge=True)
        p_rx = swu.create_offset_plane(doc, right, P.PLAQUE_W / 2.0 - knuckle_len, "Plane_Knuckle_R")
        swu.draw_circle_extrude(doc, p_rx.Name, 0.0, 0.0, P.KNUCKLE_R, knuckle_len, flip=False, merge=True)

        # Gusset webs bridging Z in [0, 12.5], Y in [-5.0, 0.0] (clear of M2.5 E-Ink bolts at Y=-7.75)
        swu.draw_rect_extrude(doc, front, -P.PLAQUE_W / 2.0, -5.0, -P.PLAQUE_W / 2.0 + knuckle_len, 0.0, 12.5, flip=False, merge=True)
        swu.draw_rect_extrude(doc, front, P.PLAQUE_W / 2.0 - knuckle_len, -5.0, P.PLAQUE_W / 2.0, 0.0, 12.5, flip=False, merge=True)

        # 3) Left knuckle: recessed MG90S horn pocket (X=-48.3..-42.8, Z in [-2.6, +11.5], Y in [-4.8, +2.7]) + Ø5.6mm spline bore
        swu.draw_circle_cut(doc, p_lx.Name, 0.0, 0.0, 2.8, 7.2, flip_dir=True)
        swu.draw_rect_cut(doc, p_lx.Name, -11.5, -4.8, 2.6, 2.7, 5.5, flip_dir=True)

        # 4) Right knuckle: M3 passive pivot bore (Ø3.5 mm)
        p_rx_outer = swu.create_offset_plane(doc, right, P.PLAQUE_W / 2.0, "Plane_Knuckle_R_Out")
        swu.draw_circle_cut(doc, p_rx_outer.Name, 0.0, 0.0, P.M3_CLEAR_R, 15.0, flip_dir=False)

        # 5) Waveshare 2.9" E-Ink V2 PCB pocket & active window on Z=+9.5 face
        # PCB (89.5 x 38.0 x 1.6) sits at Z in [10.6, 12.2]; Glass at Z in [9.6, 10.6]; JST up to Z=14.4
        # Cut PCB clearance pocket (90.2 x 38.6) from Z=9.5 into Z=14.8 (depth 5.3mm)
        yc = -P.PLAQUE_H / 2.0 - 1.0  # -24.25
        swu.draw_rect_cut(doc, p_z95.Name, -45.1, yc - 19.3, 45.1, yc + 19.3, 5.3, flip_dir=True)

        # 4x M2.5 mounting holes inside PCB pocket (depth 2.5mm into Z=14.8..17.3)
        p_z148 = swu.create_offset_plane(doc, front, 14.8, "Plane_EPD_Mount")
        for sx in (-1, 1):
            for sy in (-1, 1):
                swu.draw_circle_cut(doc, p_z148.Name, sx * P.EPD_MOUNT_DX, yc + sy * P.EPD_MOUNT_DY, 1.05, 2.5, flip_dir=True)

        # Subtle matte backplate recessed frame on outer +Z face (Z=17.9, 0.5mm deep)
        p_z179 = swu.create_offset_plane(doc, front, P.PLAQUE_Z_OFF + P.PLAQUE_T, "Plane_Plaque_Back")
        swu.draw_rect_cut(doc, p_z179.Name, -41.0, -40.5, 41.0, -6.0, 0.4, flip_dir=False)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (56, 58, 62), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "03_Flip_Plaque.SLDPRT")
        swu.export_stl(doc, stl_dir / "03_Flip_Plaque.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_04_desk_stand(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    print("[4/17] Building 04_Desk_Stand.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        top = planes["top"]["name"]

        # 1) Wide anti-tip desk foot: Y in [0, 6], X in [-46, +46], Z in [-76, -3]
        # Top plane sketch: u = +X, v = -Z -> v in [+3, +76]
        swu.draw_rect_extrude(doc, top, -46.0, 3.0, 46.0, 76.0, 6.0, flip=False, merge=True)

        # 2) Upright dovetail spine: Y in [6, 54], X in [-27, +27], Z in [-12, -3]
        p_y6 = swu.create_offset_plane(doc, top, 6.0, "Plane_Foot_Top")
        swu.draw_rect_extrude(doc, p_y6.Name, -27.0, 3.0, 27.0, 12.0, 48.0, flip=False, merge=True)

        # 3) Side stiffening ribs: Y in [6, 30], Z in [-46, -12]
        for rx in (-22.0, 22.0):
            swu.draw_rect_extrude(doc, p_y6.Name, rx - 2.5, 12.0, rx + 2.5, 46.0, 24.0, flip=False, merge=True)

        # 4) Cut female 45-deg dovetail slot on +Z face (Z=-3.0) from Y=11.5..55
        _cut_dovetail_female(doc, top, 11.5, 44.0, -P.REAR_COVER_T)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (238, 86, 46), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "04_Desk_Stand.SLDPRT")
        swu.export_stl(doc, stl_dir / "04_Desk_Stand.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_05_door_hook(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    print("[5/17] Building 05_Door_Hook_Mount.SLDPRT ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        top = planes["top"]["name"]

        # Main bracket behind rear cover: X in [-34, +34], Y in [6, 66], Z in [-12, -3]
        p_z_back = swu.create_offset_plane(doc, front, -P.REAR_COVER_T, "Plane_Mount_Front")
        swu.draw_rect_extrude(doc, p_z_back.Name, -34.0, 6.0, 34.0, 66.0, 9.0, flip=True, merge=True)

        # Female dovetail slot
        _cut_dovetail_female(doc, top, 11.5, 40.0, -P.REAR_COVER_T)

        # Dual M4 keyhole slots + top lanyard eyelet
        for kx in (-25.5, 25.5):
            swu.draw_circle_cut(doc, p_z_back.Name, kx, 50.0, 2.3, 12.0, flip_dir=False)
            swu.draw_circle_cut(doc, p_z_back.Name, kx, 43.0, 4.2, 12.0, flip_dir=False)
        swu.draw_circle_cut(doc, p_z_back.Name, 0.0, 59.0, 4.5, 12.0, flip_dir=False)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (238, 86, 46), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "05_Door_Hook_Mount.SLDPRT")
        swu.export_stl(doc, stl_dir / "05_Door_Hook_Mount.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)
