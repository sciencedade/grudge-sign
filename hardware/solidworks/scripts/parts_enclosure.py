"""Build SolidWorks 2022 printable V2 Pocket-Monolith enclosure parts 01..05."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import sw_params as P
import sw_utils as swu


def _add_dovetail_male(doc: Any, top_plane_name: str) -> None:
    """Add 45-deg male dovetail rail extruding in -Z (Z in [-6.5, -2.5], Y in [7, 33])."""
    p_y0 = swu.create_offset_plane(doc, top_plane_name, P.DOVETAIL_Y0, "Plane_Dovetail_Bot")
    doc.ClearSelection2(True)
    swu.select_by_id(doc, p_y0.Name, "PLANE")
    sm = doc.SketchManager
    sm.InsertSketch(True)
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
    print("[1/18] Building 01_Base_Housing.SLDPRT (V2 Pocket-Monolith) ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        right = planes["right"]["name"]

        # 1) Main center body: X in [-37.2, +57.4], Y in [0, 39.8], Z in [0, 21.5]
        swu.draw_rect_extrude(
            doc, front, P.LEFT_COL_X_MAX, 0.0, P.RIGHT_EAR_X_MIN, P.HOUSING_CENTER_H, P.HOUSING_D, flip=False, merge=True
        )
        # 2) Left Servo & Radar Grip Column: X in [-63.0, -37.2], Y in [0, 57.0], Z in [0, 21.5]
        swu.draw_rect_extrude(
            doc, front, -P.HOUSING_W / 2.0, 0.0, P.LEFT_COL_X_MAX, P.HOUSING_LEFT_H, P.HOUSING_D, flip=False, merge=True
        )
        # 3) Right Minimal Hinge Ear: X in [+57.4, +63.0], Y in [0, 49.0], Z in [0, 21.5]
        swu.draw_rect_extrude(
            doc, front, P.RIGHT_EAR_X_MIN, 0.0, P.HOUSING_W / 2.0, P.HOUSING_RIGHT_H, P.HOUSING_D, flip=False, merge=True
        )

        # 4) Main Electronics Cavity (open from Z=0 to Z=19.5 -> 2.0mm front wall)
        swu.draw_rect_cut(doc, front, -35.2, 2.0, 60.2, P.HOUSING_CENTER_H - P.WALL_T, P.HOUSING_D - P.WALL_T, flip_dir=True)

        # 5) Lower-Left Unobstructed Radar Chin Pocket (Z in [0, 20.3] -> 1.2mm RF window Z=20.3..21.5)
        swu.draw_rect_cut(doc, front, -61.0, 2.4, -37.0, 19.8, P.HOUSING_D - 1.2, flip_dir=True)

        # Subtle Radar Window Bezel on Z = 21.5 (0.3mm deep)
        p_z215 = swu.create_offset_plane(doc, front, P.HOUSING_D, "Plane_Front_Z215")
        swu.draw_rect_cut(doc, p_z215.Name, -60.5, 3.0, -38.7, 19.0, 0.3, flip_dir=False)
        p_z212 = swu.create_offset_plane(doc, front, P.HOUSING_D - 0.3, "Plane_Front_Z212")
        swu.draw_rect_extrude(doc, p_z212.Name, -59.5, 4.0, -39.7, 18.0, 0.3, flip=False, merge=True)

        # 6) Dual Side Tactile Switch Edge Plunger Holes (-X wall behind radar; switches sit cleanly inside radar pocket)
        p_x_left = swu.create_offset_plane(doc, right, -P.HOUSING_W / 2.0, "Plane_Left_Wall")
        swu.draw_circle_cut(doc, p_x_left.Name, -8.5, 7.5, 2.0, 4.0, flip_dir=True)
        swu.draw_circle_cut(doc, p_x_left.Name, -8.5, 16.0, 2.0, 4.0, flip_dir=True)

        # 7) Upper-Left MG90S Servo Pocket (SERVO_POS = (-38.0, 44.5, 13.5))
        #    - Rear servo & flange ears: X in [-61.0, -43.0], Y in [22.2, 55.6], Z in [0.0, 19.9]
        #    - Front case pocket ahead of flange: X in [-43.0, -38.0], Y in [27.1, 50.7], Z in [7.1, 19.9] (keeps 0.8mm front wall!)
        #    - Gear turret Ø12.4mm bore (R=6.2) through X = -38.2..-37.2
        #    - 2x M2 pilot holes (R=0.85) at Y=24.95, 52.85, Z=13.5
        swu.draw_rect_cut(doc, front, -61.0, 22.2, -43.0, 55.6, 19.9, flip_dir=True)
        p_z199 = swu.create_offset_plane(doc, front, 19.9, "Plane_Servo_FrontCut")
        swu.draw_rect_cut(doc, p_z199.Name, -43.0, 27.1, -38.0, 50.7, 12.8, flip_dir=False)
        p_x_lt_in = swu.create_offset_plane(doc, right, P.LEFT_COL_X_MAX, "Plane_LeftCol_Inner")
        swu.draw_circle_cut(doc, p_x_lt_in.Name, -P.HINGE_Z, P.HINGE_Y, 6.2, 1.5, flip_dir=False)
        p_x_fl = swu.create_offset_plane(doc, right, -43.0, "Plane_Servo_MountShelf")
        swu.draw_circle_cut(doc, p_x_fl.Name, -P.HINGE_Z, 24.95, 0.85, 4.5, flip_dir=True)
        swu.draw_circle_cut(doc, p_x_fl.Name, -P.HINGE_Z, 52.85, 0.85, 4.5, flip_dir=True)

        # 8) Right Minimal Hinge Ear (X in [57.4, 63.0]): M3 pivot bore + counterbore + USB-C cutout
        p_x_rt_in = swu.create_offset_plane(doc, right, P.RIGHT_EAR_X_MIN, "Plane_RightEar_Inner")
        swu.draw_circle_cut(doc, p_x_rt_in.Name, -P.HINGE_Z, P.HINGE_Y, P.M3_CLEAR_R, 7.0, flip_dir=True)
        p_x_right = swu.create_offset_plane(doc, right, P.HOUSING_W / 2.0, "Plane_Right_Wall")
        swu.draw_circle_cut(doc, p_x_right.Name, -P.HINGE_Z, P.HINGE_Y, 3.1, 3.2, flip_dir=False)
        # Dual USB-C cutout aligned with ESP32 right edge (Y=20.0 +- 6.0, Z=14.1..17.3)
        swu.draw_rect_cut(doc, p_x_right.Name, -19.5, 11.0, -12.5, 29.0, 4.5, flip_dir=False)

        # 9) 4x Corner M3 Rear Cover Screw Bosses (Z in [0, 6.8], R=2.8, clear of servo/PCB/pins)
        for bx, by in P.REAR_BOSS_XY:
            swu.draw_circle_extrude(doc, front, bx, by, 2.8, 6.8, flip=False, merge=True)
            swu.draw_circle_cut(doc, front, bx, by, P.M3_PILOT_R, 6.0, flip_dir=True)

        # 10) 4x ESP32-S3 Internal Mounting Standoffs (Z in [14.2, 19.5], R=1.5, under bare PCB)
        for sx, sy in [(30.5, 12.0), (30.5, 28.0), (39.5, 12.0), (39.5, 28.0)]:
            p_st = swu.create_offset_plane(doc, front, 14.2, f"Plane_Standoff_{int(sx)}_{int(sy)}")
            swu.draw_circle_extrude(doc, p_st.Name, sx, sy, 1.5, 5.3, flip=False, merge=True)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (228, 225, 218), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "01_Base_Housing.SLDPRT")
        swu.export_stl(doc, stl_dir / "01_Base_Housing.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_02_rear_cover(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    print("[2/18] Building 02_Rear_Cover.SLDPRT (V2 Slim Rear Cover) ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        top = planes["top"]["name"]

        # Main cover matching housing rear profile: Z in [-2.5, 0.0]
        swu.draw_rect_extrude(
            doc, front, P.LEFT_COL_X_MAX, 0.0, P.HOUSING_W / 2.0, P.HOUSING_CENTER_H, P.REAR_COVER_T, flip=True, merge=True
        )
        swu.draw_rect_extrude(
            doc, front, -P.HOUSING_W / 2.0, 0.0, P.LEFT_COL_X_MAX, P.HOUSING_LEFT_H, P.REAR_COVER_T, flip=True, merge=True
        )
        # Compact 45-deg dovetail male rail (Z in [-6.5, -2.5], Y in [7, 33])
        _add_dovetail_male(doc, top)

        # 4x M3 clearance holes (Ø3.5 mm)
        for bx, by in P.REAR_BOSS_XY:
            swu.draw_circle_cut(doc, front, bx, by, P.M3_CLEAR_R, 4.0, flip_dir=False)

        # Rear piezo buzzer acoustic slots at X=-21.0, Y=26.5 + ESP32 vent slots at X=+32..+44
        for dy in (-2.8, 0.0, 2.8):
            swu.draw_rect_cut(doc, front, -25.0, 26.5 + dy - 0.6, -17.0, 26.5 + dy + 0.6, 4.0, flip_dir=False)
        for vx in (34.0, 39.0, 44.0):
            swu.draw_rect_cut(doc, front, vx - 0.9, 12.0, vx + 0.9, 28.0, 4.0, flip_dir=False)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (48, 50, 56), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "02_Rear_Cover.SLDPRT")
        swu.export_stl(doc, stl_dir / "02_Rear_Cover.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_03_flip_plaque(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    """
    V2 Ultra-Slim High-Screen-Ratio Flip Plaque (93.6 x 41.6 x 6.2 mm).
    Local origin (0,0,0) on X hinge axis centered at plaque X.
    Body spans X in [-46.8, +46.8], Y in [-41.6, 0.0], Z in [+9.0, +15.2].
    """
    print("[3/18] Building 03_Flip_Plaque.SLDPRT (V2 High-Screen-Ratio Wing) ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        right = planes["right"]["name"]

        # 1) Main razor-bezel plate: Z in [9.0, 15.2]
        p_z90 = swu.create_offset_plane(doc, front, P.PLAQUE_Z_OFF, "Plane_Plaque_Face")
        swu.draw_rect_extrude(
            doc, p_z90.Name, -P.PLAQUE_W / 2.0, -P.PLAQUE_H, P.PLAQUE_W / 2.0, 0.0,
            P.PLAQUE_T, flip=False, merge=True
        )

        # 2) Left & right low-profile hinge knuckles (R=4.2) + neck gussets
        knuckle_len = 14.0
        p_lx = swu.create_offset_plane(doc, right, -P.PLAQUE_W / 2.0, "Plane_Knuckle_L")
        swu.draw_circle_extrude(doc, p_lx.Name, 0.0, 0.0, P.KNUCKLE_R, knuckle_len, flip=False, merge=True)
        p_rx = swu.create_offset_plane(doc, right, P.PLAQUE_W / 2.0 - knuckle_len, "Plane_Knuckle_R")
        swu.draw_circle_extrude(doc, p_rx.Name, 0.0, 0.0, P.KNUCKLE_R, knuckle_len, flip=False, merge=True)

        swu.draw_rect_extrude(doc, front, -P.PLAQUE_W / 2.0, -4.0, -P.PLAQUE_W / 2.0 + knuckle_len, 0.0, 11.5, flip=False, merge=True)
        swu.draw_rect_extrude(doc, front, P.PLAQUE_W / 2.0 - knuckle_len, -4.0, P.PLAQUE_W / 2.0, 0.0, 11.5, flip=False, merge=True)

        # 3) Left knuckle: spline bore (R=2.7, X=-46.8..-40.0) + recessed horn slot (Z in [-2.6, +8.7], Y in [-3.8, +2.6])
        swu.draw_circle_cut(doc, p_lx.Name, 0.0, 0.0, 2.7, 6.8, flip_dir=True)
        swu.draw_rect_cut(doc, p_lx.Name, -8.7, -3.8, 2.6, 2.6, 6.0, flip_dir=True)

        # 4) Right knuckle: M3 passive pivot bore (R=1.75)
        p_rx_outer = swu.create_offset_plane(doc, right, P.PLAQUE_W / 2.0, "Plane_Knuckle_R_Out")
        swu.draw_circle_cut(doc, p_rx_outer.Name, 0.0, 0.0, P.M3_CLEAR_R, 15.0, flip_dir=False)

        # 5) Waveshare 2.9" E-Ink V2 PCB pocket cut AFTER gussets: X in [-45.05, +45.05], Y in [-40.05, -1.55], Z in [9.0, 14.0]
        yc = -P.PLAQUE_H / 2.0  # -20.8 (1.8 mm uniform top/bottom bezel!)
        swu.draw_rect_cut(doc, p_z90.Name, -45.05, yc - 19.25, 45.05, yc + 19.25, 5.0, flip_dir=True)

        # 4x M2.5 mounting pads inside PCB pocket (Z in [11.7, 14.0]) + M2.5 pilot holes (Z in [11.7, 14.8])
        p_z117 = swu.create_offset_plane(doc, front, 11.7, "Plane_EPD_MountPad")
        for sx in (-1, 1):
            for sy in (-1, 1):
                swu.draw_circle_extrude(
                    doc, p_z117.Name, sx * P.EPD_MOUNT_DX, yc + sy * P.EPD_MOUNT_DY, 2.2, 2.3, flip=False, merge=True
                )
                swu.draw_circle_cut(
                    doc, p_z117.Name, sx * P.EPD_MOUNT_DX, yc + sy * P.EPD_MOUNT_DY, 1.05, 3.1, flip_dir=True
                )

        # Subtle matte backplate recessed detail on +Z=15.2 face (0.3mm deep)
        p_z152 = swu.create_offset_plane(doc, front, P.PLAQUE_Z_OFF + P.PLAQUE_T, "Plane_Plaque_Back")
        swu.draw_rect_cut(doc, p_z152.Name, -40.0, -35.8, 40.0, -5.8, 0.3, flip_dir=False)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (44, 46, 52), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "03_Flip_Plaque.SLDPRT")
        swu.export_stl(doc, stl_dir / "03_Flip_Plaque.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_04_desk_stand(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    print("[4/18] Building 04_Desk_Stand.SLDPRT (V2 Low-Profile 64x42mm Stand) ...")
    doc = swu.new_part(sw_app)
    try:
        top = swu.get_std_planes(doc)["top"]["name"]

        # 1) Compact matte-graphite foot: X in [-32, +32], Y in [0, 4.5], Z in [-44.5, -2.5]
        swu.draw_rect_extrude(doc, top, -32.0, 2.5, 32.0, 44.5, 4.5, flip=False, merge=True)

        # 2) Upright dovetail spine: X in [-22, +22], Y in [4.5, 36.0], Z in [-10.0, -2.5]
        p_y45 = swu.create_offset_plane(doc, top, 4.5, "Plane_Foot_Top")
        swu.draw_rect_extrude(doc, p_y45.Name, -22.0, 2.5, 22.0, 10.0, 31.5, flip=False, merge=True)

        # 3) Sleek low-profile stiffening gussets: Y in [4.5, 22.0], Z in [-32.0, -10.0]
        for rx in (-17.5, 17.5):
            swu.draw_rect_extrude(doc, p_y45.Name, rx - 2.0, 10.0, rx + 2.0, 32.0, 17.5, flip=False, merge=True)

        # 4) Female 45-deg dovetail slot on +Z face (Z=-2.5) from Y=6.5..37
        _cut_dovetail_female(doc, top, 6.5, 30.5, -P.REAR_COVER_T)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (48, 50, 56), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "04_Desk_Stand.SLDPRT")
        swu.export_stl(doc, stl_dir / "04_Desk_Stand.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_05_door_hook(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    print("[5/18] Building 05_Door_Hook_Mount.SLDPRT (V2 Compact Door Plate) ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        top = planes["top"]["name"]

        # Main bracket behind rear cover: X in [-30, +30], Y in [3, 37.5], Z in [-10.0, -2.5]
        p_z_back = swu.create_offset_plane(doc, front, -P.REAR_COVER_T, "Plane_Mount_Front")
        swu.draw_rect_extrude(doc, p_z_back.Name, -30.0, 3.0, 30.0, 37.5, 7.5, flip=True, merge=True)

        _cut_dovetail_female(doc, top, 6.5, 29.0, -P.REAR_COVER_T)

        for kx in (-23.0, 23.0):
            swu.draw_circle_cut(doc, p_z_back.Name, kx, 28.0, 2.3, 10.0, flip_dir=False)
            swu.draw_circle_cut(doc, p_z_back.Name, kx, 21.0, 4.0, 10.0, flip_dir=False)
        swu.draw_circle_cut(doc, p_z_back.Name, 0.0, 33.5, 3.5, 10.0, flip_dir=False)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (232, 84, 42), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "05_Door_Hook_Mount.SLDPRT")
        swu.export_stl(doc, stl_dir / "05_Door_Hook_Mount.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)
