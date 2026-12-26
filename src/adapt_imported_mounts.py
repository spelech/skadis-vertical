"""Adapt the user's exact imported Printables/Thingiverse STL & 3MF models
to the 90-degree rotated horizontal-slot IKEA SKADIS board using manifold3d CSG.

Generates watertight, print-ready STL and 3MF outputs in STL/ and 3MF/:
1. moza_qr_adapted      : Exact QR_moza_3_points_v4.stl 6+4 ball-dimple QR post
                          on an 86x86x12 mm 4-hook horizontal SKADIS backplate.
2. arctis_hanger_adapted: Exact HeandphoneHanger.stl curved Arctis hanger
                          fused to a 64x66x10 mm 2-hook horizontal SKADIS backplate.
3. stadia_mount_adapted : Exact 4 Hooks Screwless Mount.3mf beveled holder plate
                          with old vertical hooks replaced by 2 horizontal SKADIS
                          dovetail channels (mates with untouched Stadia Holder.3mf).
4. xbox_elite_adapted   : Exact XBOX Elite Skadis V2.stl sculpted cradle with
                          old vertical hooks sliced off and replaced by a flush
                          2-hook horizontal SKADIS dovetail backplate.
"""

from __future__ import annotations

import math
from pathlib import Path

import manifold3d as m3d
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent

# Exact horizontal 60-deg dovetail dimensions matching src/lib/skadis_hooks.py & skadis_h_hook.py
H_DT_NECK_Y = 10.0
H_DT_DEPTH_Z = 4.0
H_DT_ANGLE_DEG = 30.0
H_DT_WIDE_Y = H_DT_NECK_Y + 2.0 * H_DT_DEPTH_Z * math.tan(math.radians(H_DT_ANGLE_DEG))
H_DT_CLEARANCE = 0.20
H_DT_SLOT_Z = H_DT_DEPTH_Z + 0.25


def to_manifold(mesh: trimesh.Trimesh) -> m3d.Manifold:
    """Convert a trimesh directly to a watertight manifold3d.Manifold preserving 100% of triangles."""
    m = mesh.copy()
    m_mesh = m3d.Mesh(
        vert_properties=np.ascontiguousarray(m.vertices, dtype=np.float32),
        tri_verts=np.ascontiguousarray(m.faces, dtype=np.uint32),
    )
    m_mesh.merge()
    return m3d.Manifold(m_mesh)


def to_trimesh(man: m3d.Manifold) -> trimesh.Trimesh:
    """Convert a manifold3d.Manifold back to a trimesh.Trimesh."""
    m = man.to_mesh()
    verts = np.asarray(m.vert_properties)[:, :3]
    faces = np.asarray(m.tri_verts)
    return trimesh.Trimesh(vertices=verts, faces=faces, process=False)


def rounded_rect_plate(width: float, height: float, thickness: float, radius: float) -> m3d.Manifold:
    """Build a rounded rectangular plate centered in X/Y with Z in [0, thickness]."""
    hw, hh = width / 2.0, height / 2.0
    r = min(radius, hw - 0.5, hh - 0.5)
    pts: list[tuple[float, float]] = []
    corners = [
        (hw - r, hh - r, 0.0, math.pi / 2.0),
        (-hw + r, hh - r, math.pi / 2.0, math.pi),
        (-hw + r, -hh + r, math.pi, 1.5 * math.pi),
        (hw - r, -hh + r, 1.5 * math.pi, 2.0 * math.pi),
    ]
    steps = 12
    for cx, cy, a0, a1 in corners:
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    cs = m3d.CrossSection([pts])
    return cs.extrude(thickness)


def h_dovetail_cutter(y_center: float, x_span: float, z_base: float = 0.0) -> m3d.Manifold:
    """Horizontal 60-deg peaked-roof dovetail cutter along X in [-x_span/2, +x_span/2] at Z = z_base."""
    hy_neck = (H_DT_NECK_Y + 2.0 * H_DT_CLEARANCE) / 2.0
    hy_wide = (H_DT_WIDE_Y + 2.0 * H_DT_CLEARANCE) / 2.0
    z_top = H_DT_SLOT_Z
    roof_rise = 2.0
    hy_roof = max(2.0, hy_wide - roof_rise)

    # 2D profile in (Y, Z)
    poly = [
        (-hy_neck, -0.5),
        (hy_neck, -0.5),
        (hy_neck, 0.0),
        (hy_wide, z_top),
        (hy_roof, z_top + roof_rise),
        (-hy_roof, z_top + roof_rise),
        (-hy_wide, z_top),
        (-hy_neck, 0.0),
    ]
    cs = m3d.CrossSection([poly])
    # Extrude along Z (0..x_span), then rotate so extrusion Z -> X, cross-section X -> Y, cross-section Y -> Z
    ext = cs.extrude(x_span)
    # Map (u, v, w) -> (w - x_span/2, u + y_center, v + z_base)
    mat = np.array(
        [
            [0.0, 0.0, 1.0, -x_span / 2.0],
            [1.0, 0.0, 0.0, y_center],
            [0.0, 1.0, 0.0, z_base],
        ],
        dtype=np.float64,
    )
    return ext.transform(mat)


# Exact vertical bin/accessory-to-rail 60-deg dovetail dimensions matching src/skadis_bin.py
V_DT_NECK_X = 24.0
V_DT_DEPTH = 4.0
V_DT_ANGLE_DEG = 30.0
V_DT_WIDE_X = V_DT_NECK_X + 2.0 * V_DT_DEPTH * math.tan(math.radians(V_DT_ANGLE_DEG))
V_DT_CLEARANCE = 0.22
V_DT_SLOT_Z = V_DT_DEPTH + 0.25


def v_dovetail_cutter(y_start: float, y_end: float, z_base: float = 0.0) -> m3d.Manifold:
    """Vertical 60-deg dovetail pocket along Y in [y_start, y_end] at Z = z_base (mates with skadis_bin_rail_*)."""
    hx_neck = (V_DT_NECK_X + 2.0 * V_DT_CLEARANCE) / 2.0
    hx_wide = (V_DT_WIDE_X + 2.0 * V_DT_CLEARANCE) / 2.0
    z_top = V_DT_SLOT_Z

    # 2D profile in (X, Z)
    poly = [
        (-hx_neck, -0.5),
        (hx_neck, -0.5),
        (hx_neck, 0.0),
        (hx_wide, z_top),
        (-hx_wide, z_top),
        (-hx_neck, 0.0),
    ]
    cs = m3d.CrossSection([poly])
    ext = cs.extrude(y_end - y_start)
    # Map (u=X, v=Z, w=Y) -> (u, w + y_start, v + z_base)
    mat = np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, y_start],
            [0.0, 1.0, 0.0, z_base],
        ],
        dtype=np.float64,
    )
    return ext.transform(mat)


def export_both(man: m3d.Manifold, stem: str) -> trimesh.Trimesh:
    mesh = to_trimesh(man)
    assert mesh.is_watertight, f"{stem}: output mesh is not watertight!"
    stl_path = ROOT / "STL" / f"{stem}.stl"
    mf_path = ROOT / "3MF" / f"{stem}.3mf"
    mesh.export(str(stl_path))
    mesh.export(str(mf_path))
    bb = mesh.bounds
    sz = mesh.extents
    print(
        f"[PASS] {stem:24s}: watertight=True, faces={len(mesh.faces):6d}, "
        f"vol={mesh.volume:8.1f} mm^3, size=({sz[0]:.1f} x {sz[1]:.1f} x {sz[2]:.1f} mm), "
        f"Z=[{bb[0][2]:.2f}, {bb[1][2]:.2f}]"
    )
    return mesh


def build_moza_qr_adapted() -> trimesh.Trimesh:
    """Keep exact QR_moza_3_points_v4.stl 6+4 dimple post, mount on 4-hook horizontal SKADIS plate."""
    raw = trimesh.load(str(ROOT / "STL/imported/QR_moza_3_points_v4.stl"), force="mesh")
    # Center the QR post (measured at X=10.57, Y=8.98) and sit Z=10.0 onto Z=11.0 of our 12 mm plate
    raw.apply_translation([-10.57, -8.98, 1.0])
    man_qr = to_manifold(raw)
    # Keep only the QR post above Z = 11.0 (slices off the 3-point screw flange cleanly)
    keep_box = m3d.Manifold.cube([60.0, 60.0, 40.0], center=False).translate([-30.0, -30.0, 11.0])
    post = man_qr ^ keep_box

    plate = rounded_rect_plate(86.0, 86.0, 12.0, 12.0)
    # Add a subtle 50 mm diameter x 3 mm reinforcement collar at Z=11..14
    collar = m3d.Manifold.cylinder(4.0, 25.0, 22.0, 64).translate([0.0, 0.0, 11.0])
    combined = plate + collar + post
    combined = combined - h_dovetail_cutter(20.0, 90.0) - h_dovetail_cutter(-20.0, 90.0)
    return export_both(combined, "moza_qr_adapted")


def build_arctis_hanger_adapted() -> trimesh.Trimesh:
    """Keep ONLY the pure curved saddle + front lip of HeandphoneHanger.stl (zero bolt boss/hole)."""
    raw = trimesh.load(str(ROOT / "STL/imported/HeandphoneHanger.stl"), force="mesh")
    # Flip 180 deg around Y -> old wall at Z=0, old bolt boss in Z=[0..29], pure curved saddle in Z=[29..76]
    raw.apply_translation([5.21, 10.76, -51.50])
    rot = trimesh.transformations.rotation_matrix(math.pi, [0, 1, 0])
    raw.apply_transform(rot)
    # Shift back by -20.0 mm so the pure curved saddle starts at Z=9.0 (1 mm into our 10 mm backplate)
    raw.apply_translation([0.0, 0.0, -20.0])
    man_hp = to_manifold(raw)

    # Slice off the entire old bolt boss & countersunk bolt hole (everything below Z = 9.0)
    keep_saddle = m3d.Manifold.cube([80.0, 40.0, 80.0], center=False).translate([-40.0, -20.0, 9.0])
    saddle_only = man_hp ^ keep_saddle

    # Flush curved-corner 63 x 21 x 10 mm horizontal-dovetail backplate behind the saddle
    back_pad = rounded_rect_plate(63.0, 21.0, 10.0, 7.0).translate([0.0, 0.5, 0.0])
    combined = saddle_only + back_pad - h_dovetail_cutter(0.5, 68.0)
    return export_both(combined, "arctis_hanger_adapted")


def build_stadia_mount_adapted() -> trimesh.Trimesh:
    """Keep exact 4 Hooks Screwless Mount.3mf beveled holder rails, replace rear with 2 horizontal dovetails."""
    raw = trimesh.load(str(ROOT / "3MF/imported/4 Hooks Screwless Mount.3mf"), force="mesh")
    # Center in X/Y (original X=[89.6, 160.4] -> center 125.0, Y=[72.95, 137.05] -> center 105.0, Z=[0, 9.8])
    raw.apply_translation([-125.0, -105.0, 6.0])
    man_orig = to_manifold(raw)

    # Keep the entire original beveled slide-on rail plate (now at Z = 6.0..15.8),
    # fill its inner cutout core solid, and add a 7 mm horizontal-dovetail backing plate (Z = 0..7.0)
    backing = rounded_rect_plate(70.8, 64.1, 7.5, 4.0)
    core_fill = m3d.Manifold.cube([58.0, 60.0, 5.0], center=False).translate([-29.0, -30.0, 6.0])
    combined = man_orig + core_fill + backing
    # Cut 2 horizontal 60-deg SKADIS dovetail channels spaced 40 mm apart (Y = +/-20 mm)
    combined = combined - h_dovetail_cutter(20.0, 76.0) - h_dovetail_cutter(-20.0, 76.0)
    return export_both(combined, "stadia_mount_adapted")


def build_xbox_elite_adapted() -> trimesh.Trimesh:
    """Keep 100% of XBOX Elite Skadis V2.stl sculpted cradle with a 2-piece vertical-dovetail backplate.

    Outputs xbox_elite_adapted_upright (sitting flat on its original Z = 0 base, zero supports):
    - Backplate has a vertical 60-deg dovetail pocket (open at bottom, stopped at top) that
      mates tool-free with the flat-printed skadis_bin_rail_small (68x24 mm horizontal SKADIS rail).
    - Keeps the exact original 16.85 deg back-wall display tilt with zero unsupported horizontal overhangs.
    """
    raw = trimesh.load(str(ROOT / "STL/imported/XBOX Elite Skadis V2.stl"), force="mesh")
    # Keep only the main sculpted body (drops the tiny 6-face stray speck)
    comps = sorted(raw.split(only_watertight=False), key=lambda c: len(c.faces), reverse=True)
    raw = comps[0]

    # Align measured back-wall normal (0, 0.9570808, -0.28982124) to -Z
    # In this frame, the SKADIS wall plane is at Z = -40.0 mm and ONLY the 4 old vertical hooks
    # protrude into Z in [-45.75, -40.0].
    angle_rad = -math.radians(90.0 - 16.847)
    rot = trimesh.transformations.rotation_matrix(angle_rad, [1, 0, 0])
    raw.apply_transform(rot)

    # Shift so Z = -40.0 sits at Z = 9.0, and make backplate 12.0 mm thick to cleanly bury
    # the shallow 1.5 mm leftover circular recess at the base of the old vertical hook
    raw.apply_translation([0.0, 0.0, 40.0 + 9.0])
    man_xbox = to_manifold(raw)

    # Slice off ONLY the old vertical SKADIS hooks below Z = 9.0 AND the tiny protruding
    # upper hook loop at Y > 14.0, Z < 18.0 — preserving 100% of the curved stand!
    keep_box = m3d.Manifold.cube([160.0, 160.0, 140.0], center=False).translate([-80.0, -80.0, 9.0])
    trim_top_loop = m3d.Manifold.cube([160.0, 60.0, 22.0], center=False).translate([-80.0, 14.0, 0.0])
    cradle = (man_xbox ^ keep_box) - trim_top_loop

    # Sleek 86 x 34 x 12 mm backplate with vertical 60-deg dovetail pocket (open at bottom Y=-7,
    # stopped at Y=+22 so skadis_bin_rail_small seats cleanly with a 5 mm top stop)
    plate = rounded_rect_plate(86.0, 34.0, 12.0, 10.0).translate([0.0, 10.0, 0.0])
    combined = plate + cradle - v_dovetail_cutter(-10.0, 22.0, z_base=0.0)
    export_both(combined, "xbox_elite_adapted")

    # Rotate back to the original upright print orientation (flat bottom on Z = 0, zero supports)
    rot_back = trimesh.transformations.rotation_matrix(-angle_rad, [1, 0, 0])
    upright = combined.transform(rot_back[:3, :])
    # Measure original flat bottom Z and shift it to Z = 0, then trim any tilted lower backplate corner below Z = 0
    m_up = to_trimesh(upright)
    # Find largest horizontal bottom face cluster (Z- normal)
    z_down = m_up.face_normals[:, 2] < -0.99
    bottom_z = float(np.median(m_up.triangles_center[z_down, 2]))
    upright = upright.translate([0.0, 0.0, -bottom_z])
    clip_z0 = m3d.Manifold.cube([200.0, 200.0, 200.0], center=False).translate([-100.0, -100.0, 0.0])
    upright = upright ^ clip_z0
    return export_both(upright, "xbox_elite_adapted_upright")


def main() -> None:
    build_moza_qr_adapted()
    build_arctis_hanger_adapted()
    build_stadia_mount_adapted()
    build_xbox_elite_adapted()


if __name__ == "__main__":
    main()
