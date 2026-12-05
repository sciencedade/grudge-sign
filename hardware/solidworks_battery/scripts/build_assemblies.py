"""Build all 4 SolidWorks 2022 V2 Battery Edition assemblies, assert 0 interferences, export STEP, and render 6 PNGs."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Any

import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import sw_params as P
import sw_utils as swu

ROOT = SCRIPTS_DIR.parent
PARTS_DIR = ROOT / "parts"
ASM_DIR = ROOT / "assemblies"
EXPORTS_DIR = ROOT / "exports"
RENDERS_DIR = ROOT / "renders"
DOCS_IMG_DIR = ROOT.parent.parent / "docs" / "images"


def _add_comp(
    sw_app: Any,
    asm_doc: Any,
    part_name: str,
    rot_3x3: np.ndarray,
    t_mm: tuple[float, float, float] | np.ndarray,
) -> Any:
    p_path = (PARTS_DIR / part_name).resolve()
    t_m = np.asarray(t_mm, dtype=float) * 1e-3
    comp_doc = swu.open_doc(sw_app, p_path, swu.SW_DOC_PART)
    swu.activate_doc(sw_app, asm_doc)
    comp = asm_doc.AddComponent5(
        str(p_path), 0, "", False, "", float(t_m[0]), float(t_m[1]), float(t_m[2])
    )
    if comp is None:
        raise RuntimeError(f"AddComponent5 failed for {part_name}")
    swu.apply_component_transform(comp, rot_3x3, t_m)
    swu.close_doc(sw_app, comp_doc)

    asm_doc.ClearSelection2(True)
    comp.Select4(False, swu.empty_disp(), False)
    asm_doc.FixComponent()
    asm_doc.ClearSelection2(True)
    return comp


def _populate_common_electronics(sw_app: Any, asm_doc: Any) -> None:
    eye = np.eye(3, dtype=float)
    _add_comp(sw_app, asm_doc, "01_Base_Housing.SLDPRT", eye, (0.0, 0.0, 0.0))

    # Front Logic Bay (Z in [13.0, 27.3])
    _add_comp(sw_app, asm_doc, "06_ESP32_S3_DevKitC1.SLDPRT", eye, P.ESP32_POS)
    _add_comp(sw_app, asm_doc, "19_AM312_PIR_Sensor.SLDPRT", eye, P.PIR_POS)
    _add_comp(sw_app, asm_doc, "08_MG90S_Servo.SLDPRT", eye, P.SERVO_POS)
    r_sw = swu.rot_z(90.0)
    _add_comp(sw_app, asm_doc, "10_Tactile_Switch_6x6.SLDPRT", r_sw, P.SW1_POS)
    _add_comp(sw_app, asm_doc, "10_Tactile_Switch_6x6.SLDPRT", r_sw, P.SW2_POS)
    _add_comp(sw_app, asm_doc, "12_Cap_1000uF_10V.SLDPRT", eye, P.CAP_POS)
    _add_comp(sw_app, asm_doc, "13_AO3400_MOSFET_Module.SLDPRT", eye, P.MOSFET_POS)

    # Rear Power Bay (Z in [0.0, 11.5])
    _add_comp(sw_app, asm_doc, "20_LiPo_103450_2000mAh.SLDPRT", eye, P.BATT_POS)
    _add_comp(sw_app, asm_doc, "21_TP4056_USBC_Charger.SLDPRT", eye, P.CHARGER_POS)
    _add_comp(sw_app, asm_doc, "22_SX1308_5V_Boost.SLDPRT", eye, P.BOOST_POS)
    _add_comp(sw_app, asm_doc, "11_Piezo_Buzzer_12mm.SLDPRT", swu.rot_y(90.0), P.BUZZER_POS)
    _add_comp(sw_app, asm_doc, "23_Slide_Switch_SS12D00.SLDPRT", eye, P.PWR_SW_POS)

    # 2x Hidden Door-Slam Latch Magnets seated inside front wall blind pockets (Z=27.3..28.8)
    for mx_l, my_l in P.MAGNET_LOCAL_XY:
        _add_comp(
            sw_app, asm_doc, "24_Magnet_D5x1_5.SLDPRT", eye, (P.PLAQUE_X + mx_l, P.HINGE_Y + my_l, 27.3)
        )

    # Fasteners: 2x M2x6 servo screws + M3x14 right hinge bolt
    r_m2 = swu.rot_y(-90.0)
    _add_comp(sw_app, asm_doc, "17_M2x6_Servo_Screw.SLDPRT", r_m2, (-45.5, 24.95, P.HINGE_Z))
    _add_comp(sw_app, asm_doc, "17_M2x6_Servo_Screw.SLDPRT", r_m2, (-45.5, 52.85, P.HINGE_Z))
    _add_comp(sw_app, asm_doc, "15_M3x14_Hinge_Bolt.SLDPRT", swu.rot_y(90.0), (60.0, P.HINGE_Y, P.HINGE_Z))


def _populate_plaque_group(sw_app: Any, asm_doc: Any, plaque_angle_deg: float) -> None:
    r_p = swu.rot_x(plaque_angle_deg)
    t_hinge = np.array([P.PLAQUE_X, P.HINGE_Y, P.HINGE_Z], dtype=float)
    _add_comp(sw_app, asm_doc, "03_Flip_Plaque.SLDPRT", r_p, t_hinge)

    p_horn_local = np.array([-43.0, 0.0, 0.0], dtype=float)
    _add_comp(sw_app, asm_doc, "18_MG90S_Servo_Horn.SLDPRT", r_p, t_hinge + r_p @ p_horn_local)

    yc = -P.PLAQUE_H / 2.0
    p_epd_local = np.array([0.0, yc, 10.1], dtype=float)
    _add_comp(sw_app, asm_doc, "09_Waveshare_29_EInk_V2.SLDPRT", r_p, t_hinge + r_p @ p_epd_local)

    # 2x Hidden Door-Slam Latch Magnets seated behind E-Ink PCB in plaque floor (Z_local=11.7..13.2)
    for mx_l, my_l in P.MAGNET_LOCAL_XY:
        p_mag = np.array([mx_l, my_l, 11.7], dtype=float)
        _add_comp(sw_app, asm_doc, "24_Magnet_D5x1_5.SLDPRT", r_p, t_hinge + r_p @ p_mag)

    r_bolt_local = swu.rot_y(180.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p_b = np.array([sx * P.EPD_MOUNT_DX, yc + sy * P.EPD_MOUNT_DY, 10.1], dtype=float)
            _add_comp(sw_app, asm_doc, "16_M25x4_Bolt.SLDPRT", r_p @ r_bolt_local, t_hinge + r_p @ p_b)


def _assert_zero_interferences(asm_doc: Any, label: str) -> None:
    interfs = swu.check_interferences(asm_doc)
    if interfs:
        lines = [f"  - {it['components']} vol={it['volume_mm3']:.4f} mm^3" for it in interfs]
        raise RuntimeError(
            f"Interference detected in {label} ({len(interfs)} pairs):\n" + "\n".join(lines)
        )
    print(f"  [OK] Interference check PASSED for {label}: 0 interferences.")


def _render_section_view(asm_doc: Any, out_png: Path) -> None:
    swu.hide_ref_geometry(asm_doc)
    asm_doc.ShowNamedView2("", 7)
    mv = swu._val(asm_doc.ActiveView)
    mv.RotateAboutCenter(0.0, 0.35)
    asm_doc.ViewZoomtofit2()
    mvm = swu._val(asm_doc.ModelViewManager)
    section_applied = False
    try:
        svd = swu._val(mvm.CreateSectionViewData)
        planes = swu.get_std_planes(asm_doc)
        asm_doc.ClearSelection2(True)
        swu.select_by_id(asm_doc, planes["right"]["name"], "PLANE")
        svd.FirstPlane = planes["right"]["feature"]
        svd.FirstOffset = 0.0
        svd.FirstReverseDirection = False
        svd.ShowSectionCap = True
        section_applied = bool(mvm.CreateSectionView(svd))
    except Exception as exc:
        print(f"  [Note] SectionView fallback ({exc})")

    swu.render_view(asm_doc, out_png, view_name="*Isometric", rotate_y_deg=-25.0)
    if section_applied:
        try:
            mvm.RemoveSectionView()
        except Exception:
            pass


def build_all_assemblies() -> None:
    ASM_DIR.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_IMG_DIR.mkdir(parents=True, exist_ok=True)

    sw_app = swu.connect_solidworks(visible=True, batch_mode=True)
    eye = np.eye(3, dtype=float)
    r_m3 = swu.rot_y(180.0)

    try:
        sw_app.CloseAllDocuments(True)

        # 1) Open 180-deg Door-Mount/Desk Assembly
        print("[1/4] Building GrudgeSign_V2_Battery_Open_180_Assembly.SLDASM ...")
        asm_open = swu.new_assembly(sw_app)
        _populate_common_electronics(sw_app, asm_open)
        _populate_plaque_group(sw_app, asm_open, 180.0)
        _add_comp(sw_app, asm_open, "02_Rear_Cover.SLDPRT", eye, (0.0, 0.0, 0.0))
        _add_comp(sw_app, asm_open, "04_Desk_Stand.SLDPRT", eye, (0.0, 0.0, 0.0))
        for bx, by in P.REAR_BOSS_XY:
            _add_comp(sw_app, asm_open, "14_M3x8_SHCS.SLDPRT", r_m3, (bx, by, -P.REAR_COVER_T))
        asm_open.ForceRebuild3(False)
        _assert_zero_interferences(asm_open, "GrudgeSign_V2_Battery_Open_180_Assembly")
        open_path = swu.save_doc(asm_open, ASM_DIR / "GrudgeSign_V2_Battery_Open_180_Assembly.SLDASM")
        swu.export_step(sw_app, asm_open, EXPORTS_DIR / "GrudgeSign_V2_Battery_Full_Assembly.step")
        swu.render_view(asm_open, RENDERS_DIR / "sw_batt_01_open_iso.png", view_name="*Isometric", rotate_y_deg=-22.0)
        swu.render_view(
            asm_open, RENDERS_DIR / "sw_batt_06_front_pir.png", view_name="*Front", zoom_factor=0.82
        )
        _render_section_view(asm_open, RENDERS_DIR / "sw_batt_04_section_cutaway.png")
        swu.close_doc(sw_app, asm_open)

        # 2) Closed 0-deg Ambush Assembly (verifies hidden magnet alignment & zero collision)
        print("[2/4] Building GrudgeSign_V2_Battery_Closed_0_Assembly.SLDASM ...")
        asm_closed = swu.new_assembly(sw_app)
        _populate_common_electronics(sw_app, asm_closed)
        _populate_plaque_group(sw_app, asm_closed, 0.0)
        _add_comp(sw_app, asm_closed, "02_Rear_Cover.SLDPRT", eye, (0.0, 0.0, 0.0))
        _add_comp(sw_app, asm_closed, "04_Desk_Stand.SLDPRT", eye, (0.0, 0.0, 0.0))
        for bx, by in P.REAR_BOSS_XY:
            _add_comp(sw_app, asm_closed, "14_M3x8_SHCS.SLDPRT", r_m3, (bx, by, -P.REAR_COVER_T))
        asm_closed.ForceRebuild3(False)
        _assert_zero_interferences(asm_closed, "GrudgeSign_V2_Battery_Closed_0_Assembly")
        swu.save_doc(asm_closed, ASM_DIR / "GrudgeSign_V2_Battery_Closed_0_Assembly.SLDASM")
        swu.render_view(asm_closed, RENDERS_DIR / "sw_batt_02_closed_iso.png", view_name="*Isometric", rotate_y_deg=-22.0)
        swu.close_doc(sw_app, asm_closed)

        # 3) Internal Exploded Power + Logic Showcase Assembly
        print("[3/4] Building GrudgeSign_V2_Battery_Internal_Exploded.SLDASM ...")
        asm_exp = swu.new_assembly(sw_app)
        _populate_common_electronics(sw_app, asm_exp)
        _populate_plaque_group(sw_app, asm_exp, 180.0)
        _add_comp(sw_app, asm_exp, "02_Rear_Cover.SLDPRT", eye, (0.0, 0.0, -40.0))
        _add_comp(sw_app, asm_exp, "05_Door_Hook_Mount.SLDPRT", eye, (0.0, 0.0, -82.0))
        for bx, by in P.REAR_BOSS_XY:
            _add_comp(sw_app, asm_exp, "14_M3x8_SHCS.SLDPRT", r_m3, (bx, by, -54.0))
        asm_exp.ForceRebuild3(False)
        swu.save_doc(asm_exp, ASM_DIR / "GrudgeSign_V2_Battery_Internal_Exploded.SLDASM")
        swu.render_view(asm_exp, RENDERS_DIR / "sw_batt_03_internal_exploded.png", view_name="*Isometric", rotate_y_deg=155.0)
        swu.close_doc(sw_app, asm_exp)

        # 4) Door Mount Assembly
        print("[4/4] Building GrudgeSign_V2_Battery_Door_Mount_Assembly.SLDASM ...")
        asm_door = swu.new_assembly(sw_app)
        _populate_common_electronics(sw_app, asm_door)
        _populate_plaque_group(sw_app, asm_door, 180.0)
        _add_comp(sw_app, asm_door, "02_Rear_Cover.SLDPRT", eye, (0.0, 0.0, 0.0))
        _add_comp(sw_app, asm_door, "05_Door_Hook_Mount.SLDPRT", eye, (0.0, 0.0, 0.0))
        for bx, by in P.REAR_BOSS_XY:
            _add_comp(sw_app, asm_door, "14_M3x8_SHCS.SLDPRT", r_m3, (bx, by, -P.REAR_COVER_T))
        asm_door.ForceRebuild3(False)
        _assert_zero_interferences(asm_door, "GrudgeSign_V2_Battery_Door_Mount_Assembly")
        swu.save_doc(asm_door, ASM_DIR / "GrudgeSign_V2_Battery_Door_Mount_Assembly.SLDASM")
        swu.render_view(asm_door, RENDERS_DIR / "sw_batt_05_door_mount_rear.png", view_name="*Isometric", rotate_y_deg=150.0)
        swu.close_doc(sw_app, asm_door)

        for png in RENDERS_DIR.glob("sw_batt_*.png"):
            shutil.copy2(png, DOCS_IMG_DIR / png.name)

        final_doc = swu.open_doc(sw_app, open_path, swu.SW_DOC_ASSEMBLY)
        swu.hide_ref_geometry(final_doc)
        final_doc.ShowNamedView2("", 7)
        final_doc.ViewZoomtofit2()
        print("ALL V2 BATTERY EDITION ASSEMBLIES VERIFIED, RENDERED, AND LEFT OPEN!")
    finally:
        swu.restore_solidworks(sw_app)


if __name__ == "__main__":
    build_all_assemblies()
