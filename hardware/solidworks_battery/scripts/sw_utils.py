"""SolidWorks 2022 COM automation helpers for GrudgeSign realistic CAD."""

from __future__ import annotations

import math
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import numpy as np
import pythoncom
import win32com.client as win32
from PIL import Image

PART_TEMPLATE = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2022\templates\gb_part.prtdot"
ASM_TEMPLATE = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2022\templates\gb_assembly.asmdot"

SW_DOC_PART = 1
SW_DOC_ASSEMBLY = 2
SW_SAVE_SILENT = 1
SW_SAVE_COPY = 2
SW_UNIT_SYSTEM = 263
SW_UNIT_MMGS = 5
SW_INPUT_DIM_VAL_ON_CREATE = 10
SW_SHADED_WITH_EDGES = 5
SW_BODY_SOLID = 0
SW_STEP_AP = 75


def mm(val_mm: float) -> float:
    """Convert millimeters to SolidWorks internal meters."""
    return float(val_mm) * 1e-3


def _val(attr: Any) -> Any:
    if callable(attr) and not isinstance(attr, win32.CDispatch):
        return attr()
    return attr


def empty_disp() -> Any:
    return win32.VARIANT(pythoncom.VT_DISPATCH, None)


def connect_solidworks(visible: bool = True, batch_mode: bool = True) -> Any:
    pythoncom.CoInitialize()
    sw_app = win32.Dispatch("SldWorks.Application")
    sw_app.Visible = visible
    sw_app.SetUserPreferenceToggle(SW_INPUT_DIM_VAL_ON_CREATE, False)
    if batch_mode:
        sw_app.CommandInProgress = True
    return sw_app


def restore_solidworks(sw_app: Any) -> None:
    if sw_app is not None:
        try:
            sw_app.CommandInProgress = False
            sw_app.UserControl = True
        except Exception:
            pass


def set_mmgs_units(doc: Any) -> None:
    doc.Extension.SetUserPreferenceInteger(SW_UNIT_SYSTEM, 0, SW_UNIT_MMGS)


def new_part(sw_app: Any) -> Any:
    doc = sw_app.NewDocument(PART_TEMPLATE, 0, 0.0, 0.0)
    if doc is None:
        raise RuntimeError(f"Failed to create part from {PART_TEMPLATE}")
    set_mmgs_units(doc)
    return doc


def new_assembly(sw_app: Any) -> Any:
    doc = sw_app.NewDocument(ASM_TEMPLATE, 0, 0.0, 0.0)
    if doc is None:
        raise RuntimeError(f"Failed to create assembly from {ASM_TEMPLATE}")
    set_mmgs_units(doc)
    return doc


def open_doc(sw_app: Any, path: Path | str, doc_type: int) -> Any:
    p = str(Path(path).resolve())
    errs = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    doc = sw_app.OpenDoc6(p, doc_type, 1, "", errs, warns)
    if doc is None:
        raise RuntimeError(f"OpenDoc6 failed for {p} (err={errs.value}, warn={warns.value})")
    return doc


def activate_doc(sw_app: Any, doc: Any) -> None:
    err = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    sw_app.ActivateDoc3(_val(doc.GetTitle), True, 0, err)


def close_doc(sw_app: Any, doc: Any) -> None:
    if doc is not None:
        sw_app.CloseDoc(_val(doc.GetTitle))


def save_doc(doc: Any, out_path: Path | str) -> Path:
    p = Path(out_path).resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    errs = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    cur_path = _val(doc.GetPathName)
    if cur_path and Path(cur_path).resolve() == p:
        ok = doc.Save3(SW_SAVE_SILENT, errs, warns)
    else:
        p.unlink(missing_ok=True)
        ok = doc.Extension.SaveAs3(
            str(p), 0, SW_SAVE_SILENT, empty_disp(), empty_disp(), errs, warns
        )
    if not ok or not p.exists():
        raise RuntimeError(f"Save failed for {p} (ok={ok}, err={errs.value})")
    return p


def get_std_planes(doc: Any) -> dict[str, dict[str, Any]]:
    planes: list[tuple[str, Any]] = []
    for feat in doc.FeatureManager.GetFeatures(True):
        if _val(feat.GetTypeName2) == "RefPlane":
            planes.append((feat.Name, feat))
            if len(planes) == 3:
                break
    if len(planes) < 3:
        raise RuntimeError(f"Expected 3 standard RefPlanes, found {len(planes)}")

    result: dict[str, dict[str, Any]] = {}
    keys = ["front", "top", "right"]
    for idx, (name, f) in enumerate(planes):
        assigned = keys[idx]
        try:
            rp = _val(f.GetSpecificFeature2)
            xform = _val(rp.Transform)
            if xform is not None:
                arr = _val(xform.ArrayData)
                n = np.array([arr[6], arr[7], arr[8]], dtype=float)
                if abs(n[2]) > 0.9:
                    assigned = "front"
                elif abs(n[1]) > 0.9:
                    assigned = "top"
                elif abs(n[0]) > 0.9:
                    assigned = "right"
        except Exception:
            pass
        result[assigned] = {"name": name, "feature": f}
    if set(result.keys()) != {"front", "top", "right"}:
        result = {
            "front": {"name": planes[0][0], "feature": planes[0][1]},
            "top": {"name": planes[1][0], "feature": planes[1][1]},
            "right": {"name": planes[2][0], "feature": planes[2][1]},
        }
    return result


def select_by_id(
    doc: Any,
    name: str,
    obj_type: str,
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
    append: bool = False,
    mark: int = 0,
) -> bool:
    ok = doc.Extension.SelectByID2(
        name, obj_type, float(x), float(y), float(z), append, mark, empty_disp(), 0
    )
    if not ok:
        raise RuntimeError(f"SelectByID2 failed: name={name!r}, type={obj_type!r}")
    return True


@contextmanager
def sketch_guard(doc: Any) -> Iterator[Any]:
    sm = doc.SketchManager
    prev_add = sm.AddToDB
    prev_disp = sm.DisplayWhenAdded
    sm.AddToDB = True
    sm.DisplayWhenAdded = False
    try:
        yield sm
    finally:
        sm.AddToDB = prev_add
        sm.DisplayWhenAdded = prev_disp


def create_offset_plane(
    doc: Any, base_plane_name: str, offset_mm: float, name: str | None = None, flip: bool = False
) -> Any:
    doc.ClearSelection2(True)
    select_by_id(doc, base_plane_name, "PLANE")
    if offset_mm < 0.0:
        flip = not flip
        offset_mm = abs(offset_mm)
    constraint = 8 | (256 if flip else 0)
    feat = doc.FeatureManager.InsertRefPlane(constraint, mm(offset_mm), 0, 0.0, 0, 0.0)
    if feat is None:
        raise RuntimeError(f"InsertRefPlane failed from {base_plane_name} offset={offset_mm}")
    if name:
        feat.Name = name
    doc.ClearSelection2(True)
    return feat


def extrude_sketch(
    doc: Any,
    sk_feat: Any,
    depth_mm: float,
    flip: bool = False,
    merge: bool = True,
    both_dir: bool = False,
    depth2_mm: float = 0.0,
) -> Any:
    doc.ClearSelection2(True)
    select_by_id(doc, sk_feat.Name, "SKETCH")
    feat = doc.FeatureManager.FeatureExtrusion3(
        not both_dir,
        False,
        flip,
        0,
        0,
        mm(depth_mm),
        mm(depth2_mm),
        False,
        False,
        False,
        False,
        0.0,
        0.0,
        False,
        False,
        False,
        False,
        merge,
        True,
        True,
        0,
        0.0,
        False,
    )
    if feat is None:
        raise RuntimeError(f"FeatureExtrusion3 failed on {sk_feat.Name}")
    doc.ClearSelection2(True)
    return feat


def cut_sketch(
    doc: Any,
    sk_feat: Any,
    depth_mm: float,
    flip_dir: bool = False,
    through_all: bool = False,
    both_dir: bool = False,
    depth2_mm: float = 0.0,
) -> Any:
    doc.ClearSelection2(True)
    select_by_id(doc, sk_feat.Name, "SKETCH")
    end_type = 1 if through_all else 0
    feat = doc.FeatureManager.FeatureCut4(
        not both_dir,
        False,
        flip_dir,
        end_type,
        end_type if both_dir else 0,
        mm(depth_mm),
        mm(depth2_mm) if both_dir else 0.0,
        False,
        False,
        False,
        False,
        0.0,
        0.0,
        False,
        False,
        False,
        False,
        False,
        True,
        True,
        False,
        False,
        False,
        0,
        0.0,
        False,
        False,
    )
    if feat is None:
        raise RuntimeError(f"FeatureCut4 failed on {sk_feat.Name}")
    doc.ClearSelection2(True)
    return feat


def _last_sketch_feat(doc: Any) -> Any:
    sketches = [
        f for f in doc.FeatureManager.GetFeatures(True)
        if _val(f.GetTypeName2) in ("ProfileFeature", "3DProfileFeature")
    ]
    if not sketches:
        raise RuntimeError("No sketch feature found in FeatureManager")
    return sketches[-1]


def draw_rect_extrude(
    doc: Any,
    plane_name: str,
    u0: float,
    v0: float,
    u1: float,
    v1: float,
    depth_mm: float,
    *,
    flip: bool = False,
    merge: bool = True,
) -> tuple[Any, list[Any]]:
    """Helper to draw a rectangle on plane_name and extrude it, returning (feature, new_bodies)."""
    before_names = {b.Name for b in (doc.GetBodies2(SW_BODY_SOLID, True) or ())}
    doc.ClearSelection2(True)
    select_by_id(doc, plane_name, "PLANE")
    sm = doc.SketchManager
    sm.InsertSketch(True)
    with sketch_guard(doc):
        sm.CreateCornerRectangle(mm(u0), mm(v0), 0.0, mm(u1), mm(v1), 0.0)
    sm.InsertSketch(True)
    sk = _last_sketch_feat(doc)
    feat = extrude_sketch(doc, sk, depth_mm, flip=flip, merge=merge)
    after = [b for b in (doc.GetBodies2(SW_BODY_SOLID, True) or ()) if b.Name not in before_names]
    return feat, after


def draw_circle_extrude(
    doc: Any,
    plane_name: str,
    u: float,
    v: float,
    radius_mm: float,
    depth_mm: float,
    *,
    flip: bool = False,
    merge: bool = True,
) -> tuple[Any, list[Any]]:
    before_names = {b.Name for b in (doc.GetBodies2(SW_BODY_SOLID, True) or ())}
    doc.ClearSelection2(True)
    select_by_id(doc, plane_name, "PLANE")
    sm = doc.SketchManager
    sm.InsertSketch(True)
    with sketch_guard(doc):
        sm.CreateCircleByRadius(mm(u), mm(v), 0.0, mm(radius_mm))
    sm.InsertSketch(True)
    sk = _last_sketch_feat(doc)
    feat = extrude_sketch(doc, sk, depth_mm, flip=flip, merge=merge)
    after = [b for b in (doc.GetBodies2(SW_BODY_SOLID, True) or ()) if b.Name not in before_names]
    return feat, after


def draw_rect_cut(
    doc: Any,
    plane_name: str,
    u0: float,
    v0: float,
    u1: float,
    v1: float,
    depth_mm: float,
    *,
    flip_dir: bool = False,
    through_all: bool = False,
) -> Any:
    doc.ClearSelection2(True)
    select_by_id(doc, plane_name, "PLANE")
    sm = doc.SketchManager
    sm.InsertSketch(True)
    with sketch_guard(doc):
        sm.CreateCornerRectangle(mm(u0), mm(v0), 0.0, mm(u1), mm(v1), 0.0)
    sm.InsertSketch(True)
    sk = _last_sketch_feat(doc)
    return cut_sketch(doc, sk, depth_mm, flip_dir=flip_dir, through_all=through_all)


def draw_circle_cut(
    doc: Any,
    plane_name: str,
    u: float,
    v: float,
    radius_mm: float,
    depth_mm: float,
    *,
    flip_dir: bool = False,
    through_all: bool = False,
) -> Any:
    doc.ClearSelection2(True)
    select_by_id(doc, plane_name, "PLANE")
    sm = doc.SketchManager
    sm.InsertSketch(True)
    with sketch_guard(doc):
        sm.CreateCircleByRadius(mm(u), mm(v), 0.0, mm(radius_mm))
    sm.InsertSketch(True)
    sk = _last_sketch_feat(doc)
    return cut_sketch(doc, sk, depth_mm, flip_dir=flip_dir, through_all=through_all)


def rebuild_and_check(doc: Any) -> None:
    ok = doc.ForceRebuild3(False)
    errors: list[str] = []
    for feat in doc.FeatureManager.GetFeatures(True):
        is_warn = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
        err_code = feat.GetErrorCode2(is_warn)
        if err_code != 0 and not is_warn.value:
            errors.append(f"{feat.Name}({_val(feat.GetTypeName2)}): err={err_code}")
    if not ok or errors:
        raise RuntimeError(
            f"Rebuild check failed on {_val(doc.GetTitle)}: " + "; ".join(errors)
        )


def _material_props_variant(
    rgb: tuple[int, int, int], transparency: float = 0.0, metallic: bool = False
) -> Any:
    r, g, b = [c / 255.0 for c in rgb]
    if metallic:
        props = [r, g, b, 0.45, 0.80, 0.55, 0.60, float(transparency), 0.0]
    else:
        props = [r, g, b, 0.52, 0.84, 0.22, 0.35, float(transparency), 0.0]
    return win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, props)


def set_body_appearance(
    body: Any, rgb: tuple[int, int, int], transparency: float = 0.0, metallic: bool = False
) -> None:
    body.MaterialPropertyValues2 = _material_props_variant(rgb, transparency, metallic)


def set_part_appearance(
    doc: Any, rgb: tuple[int, int, int], transparency: float = 0.0, metallic: bool = False
) -> None:
    doc.MaterialPropertyValues = _material_props_variant(rgb, transparency, metallic)


def apply_component_transform(
    comp: Any, rot_3x3: np.ndarray, t_m: np.ndarray | tuple[float, float, float]
) -> Any:
    R = np.asarray(rot_3x3, dtype=float)
    assert R.shape == (3, 3)
    if abs(float(np.linalg.det(R)) - 1.0) > 1e-6:
        raise ValueError("Rotation matrix determinant must be +1")
    t = [float(t_m[0]), float(t_m[1]), float(t_m[2])]
    data = [
        float(R[0, 0]), float(R[1, 0]), float(R[2, 0]),
        float(R[0, 1]), float(R[1, 1]), float(R[2, 1]),
        float(R[0, 2]), float(R[1, 2]), float(R[2, 2]),
        t[0], t[1], t[2],
        1.0, 0.0, 0.0, 0.0,
    ]
    xform = comp.Transform2
    xform.ArrayData = win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, data)
    comp.Transform2 = xform
    return xform


def rot_x(deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]], dtype=float)


def rot_y(deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]], dtype=float)


def rot_z(deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]], dtype=float)


def export_step(sw_app: Any, doc: Any, out_path: Path | str) -> Path:
    p = Path(out_path).resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    sw_app.SetUserPreferenceIntegerValue(SW_STEP_AP, 1)
    errs = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    ok = doc.Extension.SaveAs3(
        str(p), 0, SW_SAVE_COPY | SW_SAVE_SILENT, empty_disp(), empty_disp(), errs, warns
    )
    if not ok or not p.exists() or p.stat().st_size == 0:
        raise RuntimeError(f"STEP export failed for {p} (err={errs.value})")
    return p


def export_stl(doc: Any, out_path: Path | str) -> Path:
    p = Path(out_path).resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    errs = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    ok = doc.Extension.SaveAs3(
        str(p), 0, SW_SAVE_COPY | SW_SAVE_SILENT, empty_disp(), empty_disp(), errs, warns
    )
    if not ok or not p.exists() or p.stat().st_size == 0:
        raise RuntimeError(f"STL export failed for {p} (err={errs.value})")
    return p


_VIEW_ID_MAP = {
    "*Front": 1,
    "*Back": 2,
    "*Left": 3,
    "*Right": 4,
    "*Top": 5,
    "*Bottom": 6,
    "*Isometric": 7,
    "*Trimetric": 8,
    "*Dimetric": 9,
}


def hide_ref_geometry(doc: Any) -> None:
    for feat in doc.FeatureManager.GetFeatures(True):
        ftype = _val(feat.GetTypeName2)
        if ftype == "RefPlane":
            try:
                doc.ClearSelection2(True)
                if feat.Select2(False, 0):
                    doc.BlankRefGeom()
            except Exception:
                pass
        elif ftype in ("ProfileFeature", "3DProfileFeature"):
            try:
                doc.ClearSelection2(True)
                if feat.Select2(False, 0):
                    doc.BlankSketch()
            except Exception:
                pass
    doc.ClearSelection2(True)


def render_view(
    doc: Any,
    out_png: Path | str,
    view_name: str = "*Isometric",
    rotate_y_deg: float = 0.0,
    rotate_x_deg: float = 0.0,
    width: int = 1600,
    height: int = 1200,
    zoom_factor: float = 1.0,
) -> Path:
    p = Path(out_png).resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    hide_ref_geometry(doc)
    view_id = _VIEW_ID_MAP.get(view_name, -1)
    if view_id >= 0:
        doc.ShowNamedView2("", view_id)
    else:
        doc.ShowNamedView2(view_name, -1)

    mv = _val(doc.ActiveView)
    if mv is not None:
        if abs(rotate_y_deg) > 1e-3 or abs(rotate_x_deg) > 1e-3:
            mv.RotateAboutCenter(math.radians(rotate_x_deg), math.radians(rotate_y_deg))
        try:
            mv.DisplayMode = SW_SHADED_WITH_EDGES
        except Exception:
            pass
    doc.ViewZoomtofit2()
    if mv is not None and abs(zoom_factor - 1.0) > 1e-3:
        mv.ZoomByFactor(float(zoom_factor))
    doc.GraphicsRedraw2()

    bmp_path = p.with_suffix(".bmp")
    ok_bmp = doc.SaveBMP(str(bmp_path), width, height)
    if not ok_bmp or not bmp_path.exists():
        errs = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        warns = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        ok_png = doc.Extension.SaveAs3(
            str(p), 0, SW_SAVE_COPY | SW_SAVE_SILENT, empty_disp(), empty_disp(), errs, warns
        )
        if not ok_png or not p.exists():
            raise RuntimeError(f"SaveBMP and SaveAs3 PNG export failed for {p}")
        return p
    with Image.open(bmp_path) as im:
        im.save(p, format="PNG")
    bmp_path.unlink(missing_ok=True)
    return p


def check_interferences(asm_doc: Any) -> list[dict[str, Any]]:
    idm = _val(asm_doc.InterferenceDetectionManager)
    if idm is None:
        raise RuntimeError("InterferenceDetectionManager is None")
    idm.TreatCoincidenceAsInterference = False
    idm.TreatSubAssembliesAsComponents = True
    idm.IncludeMultibodyPartInterferences = True
    idm.MakeInterferingPartsTransparent = False
    idm.ShowIgnoredInterferences = False
    idm.UseTransform = False

    interferences = _val(idm.GetInterferences)
    results: list[dict[str, Any]] = []
    if interferences:
        for interf in interferences:
            vol = float(_val(interf.Volume))
            comps = _val(interf.Components)
            comp_names = [c.Name2 for c in comps] if comps else []
            results.append({"components": comp_names, "volume_mm3": vol * 1e9})
    idm.Done()
    return results
