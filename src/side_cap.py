"""Sliding dovetail front retaining CAP for the SKADIS mid-side wall mount.

Print 2x identical caps directly as exported (front face flat on Z = 0) with ZERO supports.
Slides into side_base along +X from the outer edge until flush.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_dims import (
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
    SIDE_BRACKET_LENGTH,
    TOTAL_DEPTH,
    WALL_STANDOFF,
)


def make_side_cap_installed() -> bd.Part:
    """Build the mid-side cap in its installed wall-datum frame (front face at Z=TOTAL_DEPTH)."""
    w = OUTER_WALL
    ov = POCKET_OVERLAP
    half_len = SIDE_BRACKET_LENGTH / 2.0
    clr = DOVETAIL_CLEARANCE

    # 1. Front retaining lip plate (Z = DOVETAIL_Z_TOP..TOTAL_DEPTH)
    lip_pts = [
        (-w, -half_len),
        (ov, -half_len),
        (ov, half_len),
        (-w, half_len),
    ]
    with bd.BuildSketch(bd.Plane.XY.offset(DOVETAIL_Z_TOP)) as lip_sk:
        bd.Polygon(lip_pts, align=None)
        inner_v = lip_sk.vertices().filter_by(lambda v: abs(v.X - ov) < 1e-3)
        bd.fillet(inner_v, 2.5)
        outer_v = lip_sk.vertices().filter_by(lambda v: abs(v.X + w) < 1e-3)
        bd.fillet(outer_v, 2.0)

    lip = bd.extrude(lip_sk.sketch, amount=TOTAL_DEPTH - DOVETAIL_Z_TOP)

    # 2. Matching 60-deg dovetail tongue from X = -0.4 - clr to X = -w
    stop_x = -0.4 - clr
    tongue_len = stop_x - (-w)
    dt_plane = bd.Plane(
        origin=(stop_x, 0.0, 0.0),
        x_dir=(0.0, -1.0, 0.0),
        z_dir=(-1.0, 0.0, 0.0),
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
    tongue = bd.extrude(dt_sk.sketch, amount=tongue_len)

    # 2b. Integrated ramped snap-fit detent bump on bottom of dovetail tongue (centered at X = -5.2)
    hl = DETENT_LENGTH / 2.0
    bh = DETENT_BUMP_HEIGHT
    cx = -5.2
    z0 = DOVETAIL_Z_BOTTOM + clr
    # Leading side (+X): gentle 25-deg ramp; trailing side (-X): steeper 45-deg lock ramp
    bump_pts = [
        (cx - hl, z0 + 0.2),
        (cx + hl, z0 + 0.2),
        (cx + hl, z0),
        (cx + hl - bh * 1.8, z0 - bh),
        (cx - hl + bh, z0 - bh),
        (cx - hl, z0),
    ]
    with bd.BuildSketch(bd.Plane.XZ) as bump_sk:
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
    part.label = "side_cap"
    part.color = srgb("#4C5664")
    return part


def make_side_cap_print_ready() -> bd.Part:
    """Flip the cap 180 deg around X so the flat front face sits on Z = 0 (print-ready)."""
    installed = make_side_cap_installed()
    flipped = installed.rotate(bd.Axis.X, 180.0).moved(bd.Location((0.0, 0.0, TOTAL_DEPTH)))
    part = bd.Part(flipped.wrapped)
    part.label = "side_cap"
    part.color = srgb("#4C5664")
    return part


@step(out="../STEP/side_cap.step")
@stl(out="../STL/side_cap.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/side_cap.3mf", mesh_tolerance=5e-4)
def side_cap():
    return make_side_cap_print_ready()


if __name__ == "__main__":
    side_cap()
