"""Sliding dovetail front retaining CAP for the SKADIS corner wall mount.

Print 4x identical caps directly as exported (front face flat on Z = 0) with ZERO supports.
Slides into corner_base along the 45-deg corner diagonal until flush.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_dims import (
    CORNER_ARM_LENGTH,
    CORNER_OUTER_RADIUS,
    DETENT_BUMP_HEIGHT,
    DETENT_LENGTH,
    DETENT_WIDTH,
    DOVETAIL_BASE_WIDTH,
    DOVETAIL_CLEARANCE,
    DOVETAIL_NECK_WIDTH,
    DOVETAIL_Z_BOTTOM,
    DOVETAIL_Z_TOP,
    EDGE_CHAMFER,
    OUTER_WALL,
    POCKET_OVERLAP,
    TOTAL_DEPTH,
    WALL_STANDOFF,
)


def make_corner_cap_installed() -> bd.Part:
    """Build the corner cap in its installed wall-datum frame (front face at Z=TOTAL_DEPTH)."""
    w = OUTER_WALL
    arm = CORNER_ARM_LENGTH
    ov = POCKET_OVERLAP
    clr = DOVETAIL_CLEARANCE

    # 1. Matching L-shaped front retaining plate (Z = DOVETAIL_Z_TOP..TOTAL_DEPTH)
    l_pts = [
        (-w, -w),
        (arm, -w),
        (arm, ov),
        (ov, ov),
        (ov, arm),
        (-w, arm),
    ]
    with bd.BuildSketch(bd.Plane.XY.offset(DOVETAIL_Z_TOP)) as lip_sk:
        bd.Polygon(l_pts, align=None)
        outer_v = lip_sk.vertices().filter_by(
            lambda v: abs(v.X + w) < 1e-3 and abs(v.Y + w) < 1e-3
        )
        bd.fillet(outer_v, CORNER_OUTER_RADIUS)
        inner_v = lip_sk.vertices().filter_by(
            lambda v: abs(v.X - ov) < 1e-3 and abs(v.Y - ov) < 1e-3
        )
        bd.fillet(inner_v, 5.0)
        tip_inner = lip_sk.vertices().filter_by(
            lambda v: (abs(v.X - arm) < 1e-3 and abs(v.Y - ov) < 1e-3)
            or (abs(v.X - ov) < 1e-3 and abs(v.Y - arm) < 1e-3)
        )
        bd.fillet(tip_inner, 2.5)
        tip_outer = lip_sk.vertices().filter_by(
            lambda v: (abs(v.X - arm) < 1e-3 and abs(v.Y + w) < 1e-3)
            or (abs(v.X + w) < 1e-3 and abs(v.Y - arm) < 1e-3)
        )
        bd.fillet(tip_outer, 2.0)

    lip = bd.extrude(lip_sk.sketch, amount=TOTAL_DEPTH - DOVETAIL_Z_TOP)

    # 2. Matching 60-deg diagonal dovetail tongue (0.20 mm clearance per side)
    # Trim the tongue to stay cleanly inside the outer L-profile (intersect with L extrusion)
    inv_s2 = 1.0 / math.sqrt(2.0)
    stop_pt = 0.8 - clr / math.sqrt(2.0)
    dt_plane = bd.Plane(
        origin=(stop_pt, stop_pt, 0.0),
        x_dir=(inv_s2, -inv_s2, 0.0),
        z_dir=(-inv_s2, -inv_s2, 0.0),
    )
    hw_bot = DOVETAIL_BASE_WIDTH / 2.0 - clr
    hw_top = DOVETAIL_NECK_WIDTH / 2.0 - clr
    dt_pts = [
        (-hw_bot, DOVETAIL_Z_BOTTOM + clr),
        (hw_bot, DOVETAIL_Z_BOTTOM + clr),
        (hw_top, WALL_STANDOFF),
        (hw_top, DOVETAIL_Z_TOP + 1.0),
        (-hw_top, DOVETAIL_Z_TOP + 1.0),
        (-hw_top, WALL_STANDOFF),
    ]
    with bd.BuildSketch(dt_plane) as dt_sk:
        bd.Polygon(dt_pts, align=None)
    raw_tongue = bd.extrude(dt_sk.sketch, amount=18.0)

    # Clip tongue cleanly to the outer L-profile so its outer face is flush with the rounded corner
    with bd.BuildSketch() as clip_sk:
        bd.Polygon(l_pts, align=None)
        outer_v = clip_sk.vertices().filter_by(
            lambda v: abs(v.X + w) < 1e-3 and abs(v.Y + w) < 1e-3
        )
        bd.fillet(outer_v, CORNER_OUTER_RADIUS)
    clip_vol = bd.extrude(clip_sk.sketch, amount=TOTAL_DEPTH)
    tongue = raw_tongue & clip_vol

    # 2b. Integrated ramped snap-fit detent bump on bottom of dovetail tongue (top when printed)
    # Centered 5.5 mm outward from base inner stop (1.5, 1.5); x_dir points outward (-1,-1)/sqrt(2),
    # y_dir points in +Z so negative y protrudes downward into the base's detent recess.
    detent_offset = 5.0
    bump_plane = bd.Plane(
        origin=(
            0.8 - detent_offset * inv_s2,
            0.8 - detent_offset * inv_s2,
            DOVETAIL_Z_BOTTOM + clr,
        ),
        x_dir=(-inv_s2, -inv_s2, 0.0),
        z_dir=(-inv_s2, inv_s2, 0.0),
    )
    hl = DETENT_LENGTH / 2.0
    bh = DETENT_BUMP_HEIGHT
    # Leading side (-x, toward +1,+1): gentle 25-deg ramp; trailing side (+x): steeper 45-deg lock
    bump_pts = [
        (-hl, 0.2),
        (hl, 0.2),
        (hl, 0.0),
        (hl - bh, -bh),
        (-hl + bh * 1.8, -bh),
        (-hl, 0.0),
    ]
    with bd.BuildSketch(bump_plane) as bump_sk:
        bd.Polygon(bump_pts, align=None)
    bump = bd.extrude(bump_sk.sketch, amount=DETENT_WIDTH / 2.0, both=True)

    body = lip + tongue + bump

    # 3. Chamfer exposed front perimeter edges (at Z = TOTAL_DEPTH)
    front_edges = body.edges().filter_by(
        lambda e: abs(e.bounding_box().min.Z - TOTAL_DEPTH) < 1e-3
        and abs(e.bounding_box().max.Z - TOTAL_DEPTH) < 1e-3
    )
    body = bd.chamfer(front_edges, EDGE_CHAMFER)

    part = bd.Part(body.wrapped)
    part.label = "corner_cap"
    part.color = srgb("#4C5664")
    return part


def make_corner_cap_print_ready() -> bd.Part:
    """Flip the cap 180 deg around X so the flat front face sits on Z = 0 (print-ready)."""
    installed = make_corner_cap_installed()
    flipped = installed.rotate(bd.Axis.X, 180.0).moved(bd.Location((0.0, 0.0, TOTAL_DEPTH)))
    part = bd.Part(flipped.wrapped)
    part.label = "corner_cap"
    part.color = srgb("#4C5664")
    return part


@step(out="../STEP/corner_cap.step")
@stl(out="../STL/corner_cap.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/corner_cap.3mf", mesh_tolerance=5e-4)
def corner_cap():
    return make_corner_cap_print_ready()


if __name__ == "__main__":
    corner_cap()
