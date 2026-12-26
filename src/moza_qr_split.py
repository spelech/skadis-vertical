"""Split 2-half longitudinal-print MOZA Quick Release mount with M3-bolted SKADIS backplate.

Clean, simplified DfAM design:
- 12.0 mm backplate + 3.0 mm circular clamping socket + flat Z=4.25 mm horizontal SKADIS
  dovetails -> 4.75 mm solid wall between dovetails and socket, 5.0 mm M3 bearing floor.
- 0.20 mm sacrificial 1-layer bridge membrane on the 4 rear M3 counterbores (Z=4.0..4.2).
- Plain round Ø2.7 mm M3 pilot bores (full 360-deg self-tapping bite) + optional captive
  M3 hex-nut slots accessible from the split face (works with M3x20 + M3 nuts OR M3x16/20
  self-tapping).
- Simple rectangular 14 x 6 x 4 mm alignment key & flat-roofed pocket (+0.30 mm depth clearance).
- 0.40 mm elephant's-foot chamfer along the X = 0 split-seam outer edges.
- All 4 printable parts centered on (0, 0) with Z_min = 0.00, 100% support-free.
"""

from __future__ import annotations

import math
from pathlib import Path

import manifold3d as m3d
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent

# Horizontal 60-deg dovetail dimensions (flat roof at Z = 4.25 mm -> 4.75 mm wall to socket!)
H_DT_NECK_Y = 10.0
H_DT_DEPTH_Z = 4.0
H_DT_ANGLE_DEG = 30.0
H_DT_WIDE_Y = H_DT_NECK_Y + 2.0 * H_DT_DEPTH_Z * math.tan(math.radians(H_DT_ANGLE_DEG))
H_DT_CLEARANCE = 0.20
H_DT_SLOT_Z = H_DT_DEPTH_Z + 0.25  # 4.25 mm

# Backplate & circular radial-clamping socket
PLATE_W = 86.0
PLATE_H = 86.0
PLATE_T = 12.0                  # Slim 12 mm plate -> 4.75 mm web above dovetail, 5.0 mm M3 floor
SOCKET_DEPTH = 3.0              # Circular clamping pocket at Z = 9.0..12.0
POST_RADIUS = 20.765            # Measured from QR_moza_3_points_v4.stl (OD = 41.53 mm)
SOCKET_CLEARANCE = 0.20         # ID = 41.93 mm

# M3 rear-bolting pattern (4x M3x16/20 self-tapping OR M3x20/25 with captive M3 hex nuts)
M3_X = 10.0
M3_Y = 7.5
M3_PILOT_DIA = 2.7              # Plain round self-tapping pilot bore
M3_CLEAR_DIA = 3.4              # Clearance bore through backplate
M3_CBORE_DIA = 6.2              # Socket-head M3 head recess
M3_CBORE_DEPTH = 4.0            # Recessed flush inside Z = 0..4.0
M3_MEMBRANE_Z = 0.20            # 1-layer sacrificial bridge membrane at Z = 4.00..4.20
M3_NUT_AF = 5.8                 # Standard M3 hex nut (5.5 mm AF + 0.3 mm clearance)
M3_NUT_THICK = 2.8              # Standard M3 nut thickness (2.4 mm + 0.4 mm clearance)

# Simple rectangular alignment key & flat-roofed pockets
KEY_LEN_Z = 14.0
KEY_W_Y = 6.0
KEY_H_HALF = 2.0                # 4.0 mm total key thickness
KEY_CLR_XY = 0.20
KEY_CLR_DEPTH = 0.30
ELEPHANT_CHAMFER = 0.40


def to_manifold(mesh: trimesh.Trimesh) -> m3d.Manifold:
    m_mesh = m3d.Mesh(
        vert_properties=np.ascontiguousarray(mesh.vertices, dtype=np.float32),
        tri_verts=np.ascontiguousarray(mesh.faces, dtype=np.uint32),
    )
    m_mesh.merge()
    return m3d.Manifold(m_mesh)


def to_trimesh(man: m3d.Manifold) -> trimesh.Trimesh:
    m = man.to_mesh()
    return trimesh.Trimesh(
        vertices=np.asarray(m.vert_properties)[:, :3],
        faces=np.asarray(m.tri_verts),
        process=False,
    )


def rounded_rect_plate(w: float, h: float, t: float, r: float) -> m3d.Manifold:
    hw, hh = w / 2.0, h / 2.0
    pts: list[tuple[float, float]] = []
    corners = [
        (hw - r, hh - r, 0.0, math.pi / 2.0),
        (-hw + r, hh - r, math.pi / 2.0, math.pi),
        (-hw + r, -hh + r, math.pi, 1.5 * math.pi),
        (hw - r, -hh + r, 1.5 * math.pi, 2.0 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(13):
            a = a0 + (a1 - a0) * i / 12
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return m3d.CrossSection([pts]).extrude(t)


def h_dovetail_cutter(y_center: float, x_span: float) -> m3d.Manifold:
    """Flat-roofed horizontal 60-deg SKADIS dovetail channel (Z = 0..4.25 mm)."""
    hy_neck = (H_DT_NECK_Y + 2.0 * H_DT_CLEARANCE) / 2.0
    hy_wide = (H_DT_WIDE_Y + 2.0 * H_DT_CLEARANCE) / 2.0
    poly = [
        (-hy_neck, -0.5),
        (hy_neck, -0.5),
        (hy_neck, 0.0),
        (hy_wide, H_DT_SLOT_Z),
        (-hy_wide, H_DT_SLOT_Z),
        (-hy_neck, 0.0),
    ]
    ext = m3d.CrossSection([poly]).extrude(x_span)
    mat = np.array(
        [
            [0.0, 0.0, 1.0, -x_span / 2.0],
            [1.0, 0.0, 0.0, y_center],
            [0.0, 1.0, 0.0, 0.0],
        ],
        dtype=np.float64,
    )
    return ext.transform(mat)


def center_on_bed(man: m3d.Manifold) -> m3d.Manifold:
    bb = man.bounding_box()
    cx = 0.5 * (bb[0] + bb[3])
    cy = 0.5 * (bb[1] + bb[4])
    zmin = bb[2]
    return man.translate([-cx, -cy, -zmin])


def export_part(man: m3d.Manifold, stem: str) -> trimesh.Trimesh:
    mesh = to_trimesh(man)
    assert mesh.is_watertight, f"{stem} is not watertight!"
    mesh.export(str(ROOT / "STL" / f"{stem}.stl"))
    mesh.export(str(ROOT / "3MF" / f"{stem}.3mf"))
    sz = mesh.extents
    bb = mesh.bounds
    print(
        f"[PASS] {stem:22s}: watertight=True, faces={len(mesh.faces):5d}, "
        f"vol={mesh.volume:7.1f} mm^3, size=({sz[0]:.1f} x {sz[1]:.1f} x {sz[2]:.1f} mm), "
        f"Z=[{bb[0][2]:.2f}, {bb[1][2]:.2f}]"
    )
    return mesh


def build_all() -> None:
    # 1. Load QR_moza_3_points_v4.stl and center its QR post on (0, 0)
    # Shift +2.0 mm in Z so post base sits at Z = PLATE_T (12.0 mm) and dimples at Z = 31.0 mm!
    z_shift = PLATE_T - 10.0  # +2.0 mm
    raw = trimesh.load(str(ROOT / "STL/imported/QR_moza_3_points_v4.stl"), force="mesh")
    raw.apply_translation([-10.57, -8.98, z_shift])
    man_qr = to_manifold(raw)

    keep_post = m3d.Manifold.cube([60.0, 60.0, 40.0], center=False).translate([-30.0, -30.0, PLATE_T + 0.3])
    post_upper = man_qr ^ keep_post
    spigot = m3d.Manifold.cylinder(
        SOCKET_DEPTH + 1.5, POST_RADIUS, POST_RADIUS, 96
    ).translate([0.0, 0.0, PLATE_T - SOCKET_DEPTH])
    full_post = post_upper + spigot

    # 2. Split cleanly along X = 0 into Left (X <= 0) and Right (X >= 0) halves
    left_box = m3d.Manifold.cube([40.0, 60.0, 50.0], center=False).translate([-40.0, -30.0, 0.0])
    right_box = m3d.Manifold.cube([40.0, 60.0, 50.0], center=False).translate([0.0, -30.0, 0.0])
    half_left = full_post ^ left_box
    half_right = full_post ^ right_box

    # 3. Cut plain round Ø2.7 mm M3 pilot bores + optional captive M3 hex-nut slots
    z_spigot_bot = PLATE_T - SOCKET_DEPTH  # 9.0 mm
    bore_len = 19.0                        # Ends at Z = 27.0 mm (clears Z = 31.0 dimples by >= 4.0 mm!)
    for sy in (-M3_Y, M3_Y):
        l_bore = m3d.Manifold.cylinder(
            bore_len, M3_PILOT_DIA / 2.0, M3_PILOT_DIA / 2.0, 36
        ).translate([-M3_X, sy, z_spigot_bot - 1.0])
        r_bore = m3d.Manifold.cylinder(
            bore_len, M3_PILOT_DIA / 2.0, M3_PILOT_DIA / 2.0, 36
        ).translate([M3_X, sy, z_spigot_bot - 1.0])
        half_left = half_left - l_bore
        half_right = half_right - r_bore

        # Captive M3 hex-nut slot accessible from X = 0 split face (at Z = 19.0..21.8 mm)
        nut_slot_l = m3d.Manifold.cube([M3_X + M3_NUT_AF / 2.0 + 0.5, M3_NUT_AF, M3_NUT_THICK], center=False).translate(
            [-(M3_X + M3_NUT_AF / 2.0), sy - M3_NUT_AF / 2.0, 19.0]
        )
        nut_slot_r = m3d.Manifold.cube([M3_X + M3_NUT_AF / 2.0 + 0.5, M3_NUT_AF, M3_NUT_THICK], center=False).translate(
            [-0.5, sy - M3_NUT_AF / 2.0, 19.0]
        )
        half_left = half_left - nut_slot_l
        half_right = half_right - nut_slot_r

    # 4. Simple rectangular alignment key & flat-roofed pockets
    z_key_start = PLATE_T + 1.5
    pocket_cut = m3d.Manifold.cube(
        [2.0 * (KEY_H_HALF + KEY_CLR_DEPTH), KEY_W_Y + 2.0 * KEY_CLR_XY, KEY_LEN_Z + 2.0 * KEY_CLR_XY],
        center=False,
    ).translate([-(KEY_H_HALF + KEY_CLR_DEPTH), -(KEY_W_Y / 2.0 + KEY_CLR_XY), z_key_start - KEY_CLR_XY])
    half_left = half_left - pocket_cut
    half_right = half_right - pocket_cut

    align_key_asm = m3d.Manifold.cube([2.0 * KEY_H_HALF, KEY_W_Y, KEY_LEN_Z], center=False).translate(
        [-KEY_H_HALF, -KEY_W_Y / 2.0, z_key_start]
    )

    # 5. 0.40 mm elephant's-foot chamfer along X = 0 split-seam outer edges
    ef = ELEPHANT_CHAMFER
    for y_sign in (-1.0, 1.0):
        y_edge = y_sign * POST_RADIUS
        chamf_poly = [
            (-ef, y_edge + y_sign * 0.5),
            (ef, y_edge + y_sign * 0.5),
            (ef, y_edge),
            (0.0, y_edge - y_sign * ef),
            (-ef, y_edge),
        ]
        chamf = m3d.CrossSection([chamf_poly]).extrude(45.0).translate([0.0, 0.0, z_spigot_bot - 1.0])
        half_left = half_left - chamf
        half_right = half_right - chamf

    # 6. Build the 12 mm backplate (4.75 mm web above flat dovetail, 5.0 mm M3 bearing floor)
    plate = rounded_rect_plate(PLATE_W, PLATE_H, PLATE_T, 12.0)
    socket = m3d.Manifold.cylinder(
        SOCKET_DEPTH + 1.0, POST_RADIUS + SOCKET_CLEARANCE, POST_RADIUS + SOCKET_CLEARANCE, 96
    ).translate([0.0, 0.0, PLATE_T - SOCKET_DEPTH])
    plate = plate - socket

    for sx in (-M3_X, M3_X):
        for sy in (-M3_Y, M3_Y):
            thru = m3d.Manifold.cylinder(
                PLATE_T - M3_CBORE_DEPTH + 2.0, M3_CLEAR_DIA / 2.0, M3_CLEAR_DIA / 2.0, 32
            ).translate([sx, sy, M3_CBORE_DEPTH + M3_MEMBRANE_Z])
            cbore = m3d.Manifold.cylinder(
                M3_CBORE_DEPTH + 1.0, M3_CBORE_DIA / 2.0, M3_CBORE_DIA / 2.0, 32
            ).translate([sx, sy, -1.0])
            plate = plate - thru - cbore

    plate = plate - h_dovetail_cutter(20.0, PLATE_W + 4.0) - h_dovetail_cutter(-20.0, PLATE_W + 4.0)

    # 7. Verify ZERO interference across ALL 4 exact printable parts in assembled state
    for label, a, b in [
        ("L-R", half_left, half_right),
        ("L-Plate", half_left, plate),
        ("R-Plate", half_right, plate),
        ("Key-L", align_key_asm, half_left),
        ("Key-R", align_key_asm, half_right),
        ("Key-Plate", align_key_asm, plate),
    ]:
        ov = (a ^ b).volume()
        assert ov < 1e-3, f"Assembled interference {label}: {ov:.4f} mm^3"
    print("[PASS] Assembled zero interference across all 4 parts (all 6 pairs < 1e-3 mm^3)")

    # Save assembled pieces in assembled coordinates for the colored multi-part STEP/3MF assembly
    asm_dir = ROOT / "tmp/moza_asm_parts"
    asm_dir.mkdir(parents=True, exist_ok=True)
    to_trimesh(plate).export(str(asm_dir / "plate.stl"))
    to_trimesh(half_left).export(str(asm_dir / "half_left.stl"))
    to_trimesh(half_right).export(str(asm_dir / "half_right.stl"))
    to_trimesh(align_key_asm).export(str(asm_dir / "align_key.stl"))

    asm_mesh = trimesh.util.concatenate(
        [to_trimesh(plate), to_trimesh(half_left), to_trimesh(half_right), to_trimesh(align_key_asm)]
    )
    asm_mesh.export(str(ROOT / "STL/moza_qr_split_assembly.stl"))

    # 8. Export print-ready parts centered on (0, 0) with Z_min = 0.00
    rot_left = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]], dtype=np.float64)
    rot_right = np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0]], dtype=np.float64)
    rot_key = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]], dtype=np.float64)

    export_part(center_on_bed(plate), "moza_qr_backplate")
    export_part(center_on_bed(half_left.transform(rot_left)), "moza_qr_half_left")
    export_part(center_on_bed(half_right.transform(rot_right)), "moza_qr_half_right")
    export_part(center_on_bed(align_key_asm.transform(rot_key)), "moza_qr_align_key")


if __name__ == "__main__":
    build_all()
