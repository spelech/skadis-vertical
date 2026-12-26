"""Hidden-screw corner wall-mount BASE for vertical IKEA SKADIS (30x22 in).

Print 4x identical bases flat on the wall face (Z = 0) with ZERO supports.
Features:
- 2x #8 countersunk wall screws (39.6 mm apart) 100% hidden behind the board.
- 7.0 mm wall flange leaves 13.0 mm air gap behind board for SKADIS hooks.
- 60-deg diagonal dovetail channel (30 deg from vertical) for the sliding front cap.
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
    CORNER_FLANGE_INSET,
    CORNER_OUTER_RADIUS,
    CORNER_SCREW_POS,
    DETENT_LENGTH,
    DETENT_RECESS_CLEARANCE,
    DETENT_RECESS_DEPTH,
    DETENT_WIDTH,
    DOVETAIL_BASE_WIDTH,
    DOVETAIL_NECK_WIDTH,
    DOVETAIL_Z_BOTTOM,
    DOVETAIL_Z_TOP,
    FLANGE_THICKNESS,
    OUTER_WALL,
    POCKET_CORNER_RADIUS,
    POCKET_HEIGHT,
    POCKET_OVERLAP,
    RIB_THICKNESS,
    SCREW_CLEARANCE_DIA,
    SCREW_CSK_ANGLE,
    SCREW_CSK_DIA,
    WALL_STANDOFF,
)


def make_corner_base() -> bd.Part:
    """Build one symmetric SKADIS corner wall-mount base (Z=0 is wall face)."""
    w = OUTER_WALL
    arm = CORNER_ARM_LENGTH
    ov = POCKET_OVERLAP
    ins = CORNER_FLANGE_INSET

    # 1. Main L-shaped standoff + outer rim body (Z = 0..DOVETAIL_Z_TOP = 25.4 mm)
    l_pts = [
        (-w, -w),
        (arm, -w),
        (arm, ov),
        (ov, ov),
        (ov, arm),
        (-w, arm),
    ]
    with bd.BuildSketch() as main_sk:
        bd.Polygon(l_pts, align=None)
        outer_v = main_sk.vertices().filter_by(
            lambda v: abs(v.X + w) < 1e-3 and abs(v.Y + w) < 1e-3
        )
        bd.fillet(outer_v, CORNER_OUTER_RADIUS)
        inner_v = main_sk.vertices().filter_by(
            lambda v: abs(v.X - ov) < 1e-3 and abs(v.Y - ov) < 1e-3
        )
        bd.fillet(inner_v, 5.0)
        tip_inner = main_sk.vertices().filter_by(
            lambda v: (abs(v.X - arm) < 1e-3 and abs(v.Y - ov) < 1e-3)
            or (abs(v.X - ov) < 1e-3 and abs(v.Y - arm) < 1e-3)
        )
        bd.fillet(tip_inner, 2.5)
        tip_outer = main_sk.vertices().filter_by(
            lambda v: (abs(v.X - arm) < 1e-3 and abs(v.Y + w) < 1e-3)
            or (abs(v.X + w) < 1e-3 and abs(v.Y - arm) < 1e-3)
        )
        bd.fillet(tip_outer, 2.0)

    body = bd.extrude(main_sk.sketch, amount=DOVETAIL_Z_TOP)

    # 2. Cut the board pocket (X >= 0, Y >= 0, Z = WALL_STANDOFF..DOVETAIL_Z_TOP)
    cut_span = arm + 6.0
    with bd.BuildSketch(bd.Plane.XY.offset(WALL_STANDOFF)) as pocket_sk:
        bd.Polygon([(0, 0), (cut_span, 0), (cut_span, cut_span), (0, cut_span)], align=None)
        corner_v = pocket_sk.vertices().filter_by(
            lambda v: abs(v.X) < 1e-3 and abs(v.Y) < 1e-3
        )
        bd.fillet(corner_v, POCKET_CORNER_RADIUS)

    body = body - bd.extrude(pocket_sk.sketch, amount=POCKET_HEIGHT + 1.0)

    # 3. Hidden interior wall-mounting flange at Z = 0..FLANGE_THICKNESS (behind board)
    flange_pts = [
        (0.0, 0.0),
        (arm, 0.0),
        (arm, ins),
        (ins, ins),
        (ins, arm),
        (0.0, arm),
    ]
    with bd.BuildSketch() as flange_sk:
        bd.Polygon(flange_pts, align=None)
        f_inner = flange_sk.vertices().filter_by(
            lambda v: abs(v.X - ins) < 1e-3 and abs(v.Y - ins) < 1e-3
        )
        bd.fillet(f_inner, 8.0)
        f_tips = flange_sk.vertices().filter_by(
            lambda v: (abs(v.X - arm) < 1e-3 and abs(v.Y - ins) < 1e-3)
            or (abs(v.X - ins) < 1e-3 and abs(v.Y - arm) < 1e-3)
        )
        bd.fillet(f_tips, 6.0)

    body = body + bd.extrude(flange_sk.sketch, amount=FLANGE_THICKNESS)

    # 4. Internal stiffening gusset ribs (clear of both screw heads at (18,46) & (46,18))
    # Rib on +Y arm at Y = 34 (12 mm clear of Y=46 screw) and at Y = 58 (12 mm clear)
    # Symmetrically on +X arm at X = 34 and X = 58
    rib_profile = [
        (ov - 1.0, FLANGE_THICKNESS - 1.0),
        (ins - 4.0, FLANGE_THICKNESS - 1.0),
        (ins - 4.0, FLANGE_THICKNESS),
        (ov, WALL_STANDOFF),
        (ov - 1.0, WALL_STANDOFF),
    ]
    for pos in (34.0, 58.0):
        # +Y arm rib (in XZ plane offset to Y = pos)
        with bd.BuildSketch(bd.Plane.XZ.offset(-pos)) as rx_sk:
            bd.Polygon(rib_profile, align=None)
        body = body + bd.extrude(rx_sk.sketch, amount=RIB_THICKNESS / 2.0, both=True)

        # +X arm rib (in YZ plane offset to X = pos)
        with bd.BuildSketch(bd.Plane.YZ.offset(pos)) as ry_sk:
            bd.Polygon(rib_profile, align=None)
        body = body + bd.extrude(ry_sk.sketch, amount=RIB_THICKNESS / 2.0, both=True)

    # 5. Cut 60-degree diagonal dovetail channel for the sliding front cap
    # Inner stop at (0.8, 0.8, 0) leaves a sturdy >= 2.18 mm wall before the R=8 board pocket.
    inv_s2 = 1.0 / math.sqrt(2.0)
    dt_plane = bd.Plane(
        origin=(0.8, 0.8, 0.0),
        x_dir=(inv_s2, -inv_s2, 0.0),
        z_dir=(-inv_s2, -inv_s2, 0.0),
    )
    hw_bot = DOVETAIL_BASE_WIDTH / 2.0
    hw_top = DOVETAIL_NECK_WIDTH / 2.0
    dt_pts = [
        (-hw_bot, DOVETAIL_Z_BOTTOM),
        (hw_bot, DOVETAIL_Z_BOTTOM),
        (hw_top, WALL_STANDOFF),
        (hw_top, DOVETAIL_Z_TOP + 1.0),
        (-hw_top, DOVETAIL_Z_TOP + 1.0),
        (-hw_top, WALL_STANDOFF),
    ]
    with bd.BuildSketch(dt_plane) as dt_sk:
        bd.Polygon(dt_pts, align=None)
    body = body - bd.extrude(dt_sk.sketch, amount=18.0)

    # 5b. Cut matching snap-fit detent recess in the dovetail channel floor (Z = DOVETAIL_Z_BOTTOM)
    # Centered 5.0 mm outward from the inner stop (0.8, 0.8) along (-1,-1)/sqrt(2)
    detent_offset = 5.0
    recess_len = DETENT_LENGTH + 2.0 * DETENT_RECESS_CLEARANCE
    recess_w = DETENT_WIDTH + 2.0 * DETENT_RECESS_CLEARANCE
    recess_plane = bd.Plane(
        origin=(
            0.8 - detent_offset * inv_s2,
            0.8 - detent_offset * inv_s2,
            DOVETAIL_Z_BOTTOM,
        ),
        x_dir=(-inv_s2, -inv_s2, 0.0),
        z_dir=(0.0, 0.0, 1.0),
    )
    with bd.BuildSketch(recess_plane) as rec_sk:
        bd.Rectangle(recess_len, recess_w)
    body = body - bd.extrude(rec_sk.sketch, amount=-DETENT_RECESS_DEPTH)

    # 6. Cut 2x hidden #8 countersunk wall screw holes
    csk_depth = (SCREW_CSK_DIA - SCREW_CLEARANCE_DIA) / (
        2.0 * math.tan(math.radians(SCREW_CSK_ANGLE / 2.0))
    )
    for sx, sy in CORNER_SCREW_POS:
        hloc = bd.Location((sx, sy, 0.0))
        thru = hloc * bd.Cylinder(
            radius=SCREW_CLEARANCE_DIA / 2.0,
            height=FLANGE_THICKNESS + 4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((0, 0, -2.0)))
        csk = hloc * bd.Cone(
            bottom_radius=SCREW_CLEARANCE_DIA / 2.0,
            top_radius=SCREW_CSK_DIA / 2.0 + 0.5,
            height=csk_depth + 0.5,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((0, 0, FLANGE_THICKNESS - csk_depth)))
        body = body - thru - csk

    part = bd.Part(body.wrapped)
    part.label = "corner_base"
    part.color = srgb("#3A424D")
    return part


@step(out="../STEP/corner_base.step")
@stl(out="../STL/corner_base.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/corner_base.3mf", mesh_tolerance=5e-4)
def corner_base():
    return make_corner_base()


if __name__ == "__main__":
    corner_base()
