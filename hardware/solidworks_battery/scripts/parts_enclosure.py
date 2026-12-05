"""Build SolidWorks 2022 printable V2 Battery Edition enclosure parts 01..05."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import sw_params as P
import sw_utils as swu


def _add_dovetail_male(doc: Any, top_plane_name: str) -> None:
    p_y0 = swu.create_offset_plane(doc, top_plane_name, P.DOVETAIL_Y0, "Plane_Dovetail_Bot")
    doc.ClearSelection2(True)
    swu.select_by_id(doc, p_y0.Name, "PLANE")
    sm = doc.SketchManager
    sm.InsertSketch(True)
    z_back = -P.REAR_COVER_T
    z_tip = z_back - P.DOVETAIL_D
    half_out = P.DOVETAIL_W / 2.0
    half_neck = half_out - P.DOVETAIL_D
    pts = [(-half_neck, -z_back), (half_neck, -z_back), (half_out, -z_tip), (-half_out, -z_tip)]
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
    p_bot = swu.create_offset_plane(doc, top_plane_name, y_start, "Plane_Dovetail_Cut")
    doc.ClearSelection2(True)
    swu.select_by_id(doc, p_bot.Name, "PLANE")
    sm = doc.SketchManager
    sm.InsertSketch(True)
    half_out = P.DOVETAIL_W / 2.0 + P.DOVETAIL_CLEAR + 0.5
    half_neck = P.DOVETAIL_W / 2.0 - P.DOVETAIL_D + P.DOVETAIL_CLEAR - 0.5
    z_tip = z_face - (P.DOVETAIL_D + 0.5)
    pts = [(-half_neck, -(z_face + 0.5)), (half_neck, -(z_face + 0.5)), (half_out, -z_tip), (-half_out, -z_tip)]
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
    print("[1/23] Building 01_Base_Housing.SLDPRT (V2 Wireless Battery Edition) ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        right = planes["right"]["name"]

        # 1) Main outer housing silhouette (Z in [0.0, 29.5])
        swu.draw_rect_extrude(
            doc, front, P.LEFT_COL_X_MAX, 0.0, P.RIGHT_EAR_X_MIN, P.HOUSING_CENTER_H, P.HOUSING_D, flip=False, merge=True
        )
        swu.draw_rect_extrude(
            doc, front, -P.HOUSING_W / 2.0, 0.0, P.LEFT_COL_X_MAX, P.HOUSING_LEFT_H, P.HOUSING_D, flip=False, merge=True
        )
        swu.draw_rect_extrude(
            doc, front, P.RIGHT_EAR_X_MIN, 0.0, P.HOUSING_W / 2.0, P.HOUSING_RIGHT_H, P.HOUSING_D, flip=False, merge=True
        )

        # 2) Rear Power Bay (Z in [0.0, 11.5]) behind solid 1.5 mm anti-puncture partition (Z=11.5..13.0)
        #    Main bay X in [-60.8, +60.5], Y in [2.0, 36.4] + upper-left SS12D00 pocket X in [-61.0, -54.0], Y in [40.0, 54.0]
        swu.draw_rect_cut(doc, front, -60.8, 2.0, 60.5, 36.4, P.PARTITION_Z0, flip_dir=True)
        swu.draw_rect_cut(doc, front, -61.0, 40.0, -54.0, 54.0, P.PARTITION_Z0, flip_dir=True)

        # Wire pass-through slot in anti-puncture partition clear of 103450 LiPo pouch (X in [-36.0, -32.0], Y in [16.5, 22.0])
        p_part0 = swu.create_offset_plane(doc, front, P.PARTITION_Z0, "Plane_Partition_Rear")
        swu.draw_rect_cut(doc, p_part0.Name, -36.0, 16.5, -32.0, 22.0, P.PARTITION_Z1 - P.PARTITION_Z0 + 0.1, flip_dir=True)

        # 3) Front Logic Bay (Z in [13.0, 27.3], cut -Z from Plane_Front_Cavity Z=27.3)
        p_z273 = swu.create_offset_plane(doc, front, P.HOUSING_D - P.FRONT_WALL_T, "Plane_Front_Cavity")
        swu.draw_rect_cut(
            doc, p_z273.Name, -35.2, 2.0, 60.2, P.HOUSING_CENTER_H - P.WALL_T,
            (P.HOUSING_D - P.FRONT_WALL_T) - P.PARTITION_Z1, flip_dir=False
        )
        # Lower-left AM312 PIR pocket (X in [-61.0, -37.0], Y in [2.4, 19.8], Z in [13.0, 27.3])
        swu.draw_rect_cut(
            doc, p_z273.Name, -61.0, 2.4, -37.0, 19.8,
            (P.HOUSING_D - P.FRONT_WALL_T) - P.PARTITION_Z1, flip_dir=False
        )

        # Front Ø10.6 mm AM312 Fresnel Dome bore at (-49.6, 11.0) through Z=27.3..29.5
        p_z295 = swu.create_offset_plane(doc, front, P.HOUSING_D, "Plane_Front_Face")
        swu.draw_circle_cut(doc, p_z295.Name, -49.6, 11.0, 5.3, 3.0, flip_dir=False)

        # 4) 2x Hidden Ø5.0 x 1.5 mm Door-Slam Latch Magnet Blind Pockets on Z=27.3..28.9 (leaving 0.6 mm front skin)
        for mx_l, my_l in P.MAGNET_LOCAL_XY:
            wx = P.PLAQUE_X + mx_l
            wy = P.HINGE_Y + my_l
            swu.draw_circle_cut(doc, p_z273.Name, wx, wy, 2.65, 1.6, flip_dir=True)

        # 5) Side Tactile Switches (Z=16.5), TP4056 USB-C Charge Port (Z=3.0..8.5), and SS12D00 Master Switch (Z=4.5..8.5) on -X wall
        p_x_left = swu.create_offset_plane(doc, right, -P.HOUSING_W / 2.0, "Plane_Left_Wall")
        swu.draw_circle_cut(doc, p_x_left.Name, -16.5, 7.5, 2.0, 4.0, flip_dir=True)
        swu.draw_circle_cut(doc, p_x_left.Name, -16.5, 16.0, 2.0, 4.0, flip_dir=True)
        # TP4056 USB-C cutout (X=-63.0 inward 3.5 mm, Y in [22.5, 32.5], Z in [3.0, 8.5])
        swu.draw_rect_cut(doc, p_x_left.Name, -8.5, 22.5, -3.0, 32.5, 3.5, flip_dir=True)
        # SS12D00 slide switch actuator slot (Y in [43.5, 50.5], Z in [4.5, 8.5])
        swu.draw_rect_cut(doc, p_x_left.Name, -8.5, 43.5, -4.5, 50.5, 3.5, flip_dir=True)

        # 6) Upper-Left MG90S Servo Pocket (SERVO_POS = (-38.0, 44.5, 21.5), front cover at Z=27.9..29.5)
        p_z279 = swu.create_offset_plane(doc, front, 27.9, "Plane_Servo_FrontCut")
        swu.draw_rect_cut(doc, p_z279.Name, -61.0, 22.2, -43.0, 55.6, 27.9 - P.PARTITION_Z1, flip_dir=False)
        swu.draw_rect_cut(doc, p_z279.Name, -43.0, 27.1, -38.0, 50.7, 12.8, flip_dir=False)
        p_x_lt_in = swu.create_offset_plane(doc, right, P.LEFT_COL_X_MAX, "Plane_LeftCol_Inner")
        swu.draw_circle_cut(doc, p_x_lt_in.Name, -P.HINGE_Z, P.HINGE_Y, 6.2, 1.5, flip_dir=False)
        p_x_fl = swu.create_offset_plane(doc, right, -43.0, "Plane_Servo_MountShelf")
        swu.draw_circle_cut(doc, p_x_fl.Name, -P.HINGE_Z, 24.95, 0.85, 4.5, flip_dir=True)
        swu.draw_circle_cut(doc, p_x_fl.Name, -P.HINGE_Z, 52.85, 0.85, 4.5, flip_dir=True)

        # 7) Right Minimal Hinge Ear (M3 pivot bore + counterbore + ESP32 dual USB-C cutout)
        p_x_rt_in = swu.create_offset_plane(doc, right, P.RIGHT_EAR_X_MIN, "Plane_RightEar_Inner")
        swu.draw_circle_cut(doc, p_x_rt_in.Name, -P.HINGE_Z, P.HINGE_Y, P.M3_CLEAR_R, 7.0, flip_dir=True)
        p_x_right = swu.create_offset_plane(doc, right, P.HOUSING_W / 2.0, "Plane_Right_Wall")
        swu.draw_circle_cut(doc, p_x_right.Name, -P.HINGE_Z, P.HINGE_Y, 3.1, 3.2, flip_dir=False)
        swu.draw_rect_cut(doc, p_x_right.Name, -28.0, 11.0, -22.0, 29.0, 4.5, flip_dir=False)

        # 8) 4x Corner M3 Rear Cover Screw Bosses (Z in [0, 6.8])
        for bx, by in P.REAR_BOSS_XY:
            swu.draw_circle_extrude(doc, front, bx, by, 2.8, 6.8, flip=False, merge=True)
            swu.draw_circle_cut(doc, front, bx, by, P.M3_PILOT_R, 6.0, flip_dir=True)

        # 9) 4x ESP32-S3 Standoffs (Z in [23.6, 27.3], shifted away from right magnet)
        for sx, sy in [(30.5, 14.0), (30.5, 26.0), (39.5, 14.0), (39.5, 26.0)]:
            p_st = swu.create_offset_plane(doc, front, 23.6, f"Plane_Standoff_{int(sx)}_{int(sy)}")
            swu.draw_circle_extrude(doc, p_st.Name, sx, sy, 1.5, 3.7, flip=False, merge=True)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (228, 225, 218), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "01_Base_Housing.SLDPRT")
        swu.export_stl(doc, stl_dir / "01_Base_Housing.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_02_rear_cover(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    print("[2/23] Building 02_Rear_Cover.SLDPRT (V2 Battery Edition) ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        top = planes["top"]["name"]

        swu.draw_rect_extrude(
            doc, front, P.LEFT_COL_X_MAX, 0.0, P.HOUSING_W / 2.0, P.HOUSING_CENTER_H, P.REAR_COVER_T, flip=True, merge=True
        )
        swu.draw_rect_extrude(
            doc, front, -P.HOUSING_W / 2.0, 0.0, P.LEFT_COL_X_MAX, P.HOUSING_LEFT_H, P.REAR_COVER_T, flip=True, merge=True
        )
        _add_dovetail_male(doc, top)

        for bx, by in P.REAR_BOSS_XY:
            swu.draw_circle_cut(doc, front, bx, by, P.M3_CLEAR_R, 4.0, flip_dir=False)

        # Buzzer acoustic slots aligned to BUZZER_POS (-17.0, 28.5)
        for dy in (-2.8, 0.0, 2.8):
            swu.draw_rect_cut(doc, front, -21.0, 28.5 + dy - 0.6, -13.0, 28.5 + dy + 0.6, 4.0, flip_dir=False)

        swu.rebuild_and_check(doc)
        swu.set_part_appearance(doc, (48, 50, 56), transparency=0.0, metallic=False)
        out = swu.save_doc(doc, out_dir / "02_Rear_Cover.SLDPRT")
        swu.export_stl(doc, stl_dir / "02_Rear_Cover.stl")
        print(f"  -> Saved {out.name}")
        return out
    finally:
        swu.close_doc(sw_app, doc)


def build_part_03_flip_plaque(sw_app: Any, out_dir: Path, stl_dir: Path) -> Path:
    print("[3/23] Building 03_Flip_Plaque.SLDPRT (V2 Battery + Magnetic Latch) ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        right = planes["right"]["name"]

        p_z90 = swu.create_offset_plane(doc, front, P.PLAQUE_Z_OFF, "Plane_Plaque_Face")
        swu.draw_rect_extrude(
            doc, p_z90.Name, -P.PLAQUE_W / 2.0, -P.PLAQUE_H, P.PLAQUE_W / 2.0, 0.0,
            P.PLAQUE_T, flip=False, merge=True
        )

        knuckle_len = 14.0
        p_lx = swu.create_offset_plane(doc, right, -P.PLAQUE_W / 2.0, "Plane_Knuckle_L")
        swu.draw_circle_extrude(doc, p_lx.Name, 0.0, 0.0, P.KNUCKLE_R, knuckle_len, flip=False, merge=True)
        p_rx = swu.create_offset_plane(doc, right, P.PLAQUE_W / 2.0 - knuckle_len, "Plane_Knuckle_R")
        swu.draw_circle_extrude(doc, p_rx.Name, 0.0, 0.0, P.KNUCKLE_R, knuckle_len, flip=False, merge=True)

        swu.draw_rect_extrude(doc, front, -P.PLAQUE_W / 2.0, -4.0, -P.PLAQUE_W / 2.0 + knuckle_len, 0.0, 11.5, flip=False, merge=True)
        swu.draw_rect_extrude(doc, front, P.PLAQUE_W / 2.0 - knuckle_len, -4.0, P.PLAQUE_W / 2.0, 0.0, 11.5, flip=False, merge=True)

        swu.draw_circle_cut(doc, p_lx.Name, 0.0, 0.0, 2.7, 6.8, flip_dir=True)
        swu.draw_rect_cut(doc, p_lx.Name, -8.7, -3.8, 2.6, 2.6, 6.0, flip_dir=True)

        p_rx_outer = swu.create_offset_plane(doc, right, P.PLAQUE_W / 2.0, "Plane_Knuckle_R_Out")
        swu.draw_circle_cut(doc, p_rx_outer.Name, 0.0, 0.0, P.M3_CLEAR_R, 15.0, flip_dir=False)

        yc = -P.PLAQUE_H / 2.0
        swu.draw_rect_cut(doc, p_z90.Name, -45.05, yc - 19.25, 45.05, yc + 19.25, 5.0, flip_dir=True)

        p_z117 = swu.create_offset_plane(doc, front, 11.7, "Plane_EPD_MountPad")
        for sx in (-1, 1):
            for sy in (-1, 1):
                swu.draw_circle_extrude(
                    doc, p_z117.Name, sx * P.EPD_MOUNT_DX, yc + sy * P.EPD_MOUNT_DY, 2.2, 2.3, flip=False, merge=True
                )
                swu.draw_circle_cut(
                    doc, p_z117.Name, sx * P.EPD_MOUNT_DX, yc + sy * P.EPD_MOUNT_DY, 1.05, 3.1, flip_dir=True
                )

        # 2x Hidden Ø5.0 x 1.5 mm Magnet Latch Bosses & Pockets (Z in [11.7, 13.3], aligned with Housing magnets at 0 deg)
        for mx_l, my_l in P.MAGNET_LOCAL_XY:
            swu.draw_circle_extrude(doc, p_z117.Name, mx_l, my_l, 3.3, 2.3, flip=False, merge=True)
            swu.draw_circle_cut(doc, p_z117.Name, mx_l, my_l, 2.65, 1.6, flip_dir=True)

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
    print("[4/23] Building 04_Desk_Stand.SLDPRT (V2 Battery Edition) ...")
    doc = swu.new_part(sw_app)
    try:
        top = swu.get_std_planes(doc)["top"]["name"]
        swu.draw_rect_extrude(doc, top, -34.0, 2.5, 34.0, 48.0, 4.5, flip=False, merge=True)
        p_y45 = swu.create_offset_plane(doc, top, 4.5, "Plane_Foot_Top")
        swu.draw_rect_extrude(doc, p_y45.Name, -22.0, 2.5, 22.0, 10.0, 31.5, flip=False, merge=True)
        for rx in (-17.5, 17.5):
            swu.draw_rect_extrude(doc, p_y45.Name, rx - 2.0, 10.0, rx + 2.0, 35.0, 17.5, flip=False, merge=True)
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
    print("[5/23] Building 05_Door_Hook_Mount.SLDPRT (V2 Battery Edition) ...")
    doc = swu.new_part(sw_app)
    try:
        planes = swu.get_std_planes(doc)
        front = planes["front"]["name"]
        top = planes["top"]["name"]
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
