"""Hidden-screw mid-side wall-mount BASE for vertical IKEA SKADIS (30x22 in).

Print 2x identical bases flat on the wall face (Z = 0) with ZERO supports.
Features:
- 2x #8 countersunk wall screws (40.0 mm apart) 100% hidden behind the board.
- 7.0 mm wall flange leaves 13.0 mm air gap behind board for SKADIS hooks.
- 60-deg horizontal dovetail channel (30 deg from vertical) for the sliding front cap.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_dims import (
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
    POCKET_HEIGHT,
    POCKET_OVERLAP,
    RIB_THICKNESS,
    SCREW_CLEARANCE_DIA,
    SCREW_CSK_ANGLE,
    SCREW_CSK_DIA,
    SIDE_BRACKET_LENGTH,
    SIDE_FLANGE_INSET,
    SIDE_SCREW_X,
    SIDE_SCREW_Y,
    WALL_STANDOFF,
)


def make_side_base() -> bd.Part:
    """Build one symmetric SKADIS mid-side wall-mount base (Z=0 is wall face)."""
    w = OUTER_WALL
    ov = POCKET_OVERLAP
    half_len = SIDE_BRACKET_LENGTH / 2.0

    # 1. Main standoff + outer rim profile in XZ extruded along Y
    profile_pts = [
        (-w, 0.0),
        (ov, 0.0),
        (ov, WALL_STANDOFF),
        (0.0, WALL_STANDOFF),
        (0.0, DOVETAIL_Z_TOP),
        (-w, DOVETAIL_Z_TOP),
    ]
    with bd.BuildSketch(bd.Plane.XZ) as main_sk:
        bd.Polygon(profile_pts, align=None)
    body = bd.extrude(main_sk.sketch, amount=half_len, both=True)

    # Round vertical inner corners of the standoff pad
    inner_v = body.edges().filter_by(bd.Axis.Z).filter_by(
        lambda e: abs(e.bounding_box().min.X - ov) < 1e-3
    )
    body = bd.fillet(inner_v, 2.5)

    # 2. Hidden interior wall-mounting flange at Z = 0..FLANGE_THICKNESS (behind board)
    flange_pts = [
        (0.0, -half_len),
        (SIDE_FLANGE_INSET, -half_len),
        (SIDE_FLANGE_INSET, half_len),
        (0.0, half_len),
    ]
    with bd.BuildSketch() as flange_sk:
        bd.Polygon(flange_pts, align=None)
        f_inner = flange_sk.vertices().filter_by(
            lambda v: abs(v.X - SIDE_FLANGE_INSET) < 1e-3
        )
        bd.fillet(f_inner, 6.0)
    body = body + bd.extrude(flange_sk.sketch, amount=FLANGE_THICKNESS)

    # 3. Three stiffening gusset ribs (at Y = 0 and Y = +/-29, clear of screws at Y = +/-20)
    rib_pts = [
        (ov - 1.0, FLANGE_THICKNESS - 1.0),
        (SIDE_FLANGE_INSET - 3.0, FLANGE_THICKNESS - 1.0),
        (SIDE_FLANGE_INSET - 3.0, FLANGE_THICKNESS),
        (ov, WALL_STANDOFF),
        (ov - 1.0, WALL_STANDOFF),
    ]
    for y_pos in (-29.0, 0.0, 29.0):
        with bd.BuildSketch(bd.Plane.XZ.offset(-y_pos)) as rib_sk:
            bd.Polygon(rib_pts, align=None)
        body = body + bd.extrude(rib_sk.sketch, amount=RIB_THICKNESS / 2.0, both=True)

    # 4. Cut 60-degree dovetail channel from X = 0.0 outward through X = -w
    # Ending at X = 0.0 (flush with the board pocket) avoids any thin sliver at Z = 20..25.4
    dt_plane = bd.Plane(
        origin=(0.0, 0.0, 0.0),
        x_dir=(0.0, -1.0, 0.0),
        z_dir=(-1.0, 0.0, 0.0),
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
    body = body - bd.extrude(dt_sk.sketch, amount=w + 2.0)

    # 4b. Cut matching snap-fit detent recess in the dovetail channel floor (centered at X = -5.2)
    recess_len = DETENT_LENGTH + 2.0 * DETENT_RECESS_CLEARANCE
    recess_w = DETENT_WIDTH + 2.0 * DETENT_RECESS_CLEARANCE
    with bd.BuildSketch(bd.Plane.XY.offset(DOVETAIL_Z_BOTTOM)) as rec_sk:
        with bd.Locations([(-5.2, 0.0)]):
            bd.Rectangle(recess_len, recess_w)
    body = body - bd.extrude(rec_sk.sketch, amount=-DETENT_RECESS_DEPTH)

    # 5. Cut 2x hidden #8 countersunk wall screw holes (40 mm apart)
    csk_depth = (SCREW_CSK_DIA - SCREW_CLEARANCE_DIA) / (
        2.0 * math.tan(math.radians(SCREW_CSK_ANGLE / 2.0))
    )
    for sy in SIDE_SCREW_Y:
        hloc = bd.Location((SIDE_SCREW_X, sy, 0.0))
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
    part.label = "side_base"
    part.color = srgb("#3A424D")
    return part


@step(out="../STEP/side_base.step")
@stl(out="../STL/side_base.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/side_base.3mf", mesh_tolerance=5e-4)
def side_base():
    return make_side_base()


if __name__ == "__main__":
    side_base()
