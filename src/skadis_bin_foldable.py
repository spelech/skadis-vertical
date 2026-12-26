"""Flat-pack foldable living-hinge horizontal-SKADIS storage bins (1-piece, 0 supports).

Prints 100% FLAT on Z = 0 so:
1. The back wall's horizontal 60-deg SKADIS dovetail channel (compatible with
   skadis_h_hook.py) is integrated directly into the single flat print — zero
   separate rail, zero supports, and continuous XY strength.
2. Prints in ~35-50 minutes instead of 2-3 hours upright!
3. All four 90-deg fold seams use a 92-deg V-groove leaving 0.40 mm (2 layers at
   0.20 mm layer height) with a 0.6 mm flat bend zone. Fold once right off the
   warm 60 C bed (or with a 2-second breath of warm air for PLA) and snap the
   interlocking front & floor tabs into the side-wall slots to lock the box rigid.

Standard flat-pack sizes (both fit on a 250 x 210 mm MK3.5S bed):
- Small:  80 x 55 x 55 mm  (unfolded 190 x 152 mm, 2 hooks @ 40 mm pitch)
- Medium: 110 x 62 x 62 mm (unfolded 234 x 170 mm, 2 hooks @ 80 mm pitch)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_hooks import cut_horizontal_dovetail_slot

PANEL_THICK = 2.4           # Rigid 2.4 mm walls (12 layers at 0.20 mm)
HINGE_THICK = 0.40          # 2 continuous bottom layers at Z = 0..0.40 mm
HINGE_FLAT_ROOT = 0.60      # 0.60 mm bend radius zone at the V-groove root
DOVETAIL_STRIP_H = 22.0     # Height of reinforced horizontal dovetail mount strip
DOVETAIL_STRIP_Z = 9.0      # Thickness of dovetail strip (2.75 mm solid web over slot)
TAB_CLEARANCE = 0.18        # Snug press-fit / snap clearance for corner locking tabs


def _cut_v_groove_x(body: bd.Shape, y_pos: float, x_min: float, x_max: float) -> bd.Shape:
    """Cut a 92-deg V-groove along X in [x_min, x_max] centered at Y = y_pos, down to Z = HINGE_THICK."""
    depth = PANEL_THICK - HINGE_THICK
    half_root = HINGE_FLAT_ROOT / 2.0
    half_top = half_root + depth * 1.04  # ~46 deg/side (92 deg total so walls close cleanly at 90 deg)
    pts = [
        (-half_top, PANEL_THICK + 0.5),
        (half_top, PANEL_THICK + 0.5),
        (half_root, HINGE_THICK),
        (-half_root, HINGE_THICK),
    ]
    plane = bd.Plane(origin=(x_min, y_pos, 0.0), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0))
    with bd.BuildSketch(plane) as sk:
        bd.Polygon(pts, align=None)
    return body - bd.extrude(sk.sketch, amount=x_max - x_min)


def _cut_v_groove_y(body: bd.Shape, x_pos: float, y_min: float, y_max: float) -> bd.Shape:
    """Cut a 92-deg V-groove along Y in [y_min, y_max] centered at X = x_pos, down to Z = HINGE_THICK."""
    depth = PANEL_THICK - HINGE_THICK
    half_root = HINGE_FLAT_ROOT / 2.0
    half_top = half_root + depth * 1.04
    pts = [
        (-half_top, PANEL_THICK + 0.5),
        (half_top, PANEL_THICK + 0.5),
        (half_root, HINGE_THICK),
        (-half_root, HINGE_THICK),
    ]
    plane = bd.Plane(origin=(x_pos, y_max, 0.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, -1.0, 0.0))
    with bd.BuildSketch(plane) as sk:
        bd.Polygon(pts, align=None)
    return body - bd.extrude(sk.sketch, amount=y_max - y_min)


def make_foldable_bin(
    width: float,
    depth: float,
    height: float,
    front_height: float,
    label: str = "skadis_bin_foldable",
) -> bd.Part:
    """Build a 1-piece flat-pack foldable horizontal-SKADIS bin lying flat on Z = 0.

    Unfolded net layout (outer face at Z = 0, folds UPWARD +Z by 90 deg):
    - Back wall:  X in [-W/2, +W/2],      Y in [0, H]          (integrated dovetail strip at top)
    - Left wall:  X in [-W/2 - D, -W/2],  Y in [0, H]          (sloped top edge to meet front_height)
    - Right wall: X in [+W/2, +W/2 + D],  Y in [0, H]
    - Bottom:     X in [-W/2, +W/2],      Y in [-D, 0]
    - Front wall: X in [-W/2, +W/2],      Y in [-D - Hf, -D]
    """
    hw = width / 2.0
    t = PANEL_THICK

    # 1. Flat unfolded panels (all Z = 0..PANEL_THICK)
    # Back + Bottom + Front form one continuous vertical strip in X in [-hw, +hw]
    center_strip = bd.Box(
        width,
        height + depth + front_height,
        t,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((0.0, -(depth + front_height), 0.0)))

    # Left and Right side walls taper cleanly from `height` at the back (X = +/-hw)
    # down to `front_height` at the front edge (X = +/-(hw + depth)) for easy access!
    side_pts_right = [
        (hw - 0.5, 0.0),
        (hw + depth, 0.0),
        (hw + depth, front_height),
        (hw + depth * 0.35, height),
        (hw - 0.5, height),
    ]
    side_pts_left = [(-x, y) for x, y in reversed(side_pts_right)]

    with bd.BuildSketch() as rsk:
        bd.Polygon(side_pts_right, align=None)
    right_wall = bd.extrude(rsk.sketch, amount=t)

    with bd.BuildSketch() as lsk:
        bd.Polygon(side_pts_left, align=None)
    left_wall = bd.extrude(lsk.sketch, amount=t)

    body = center_strip + left_wall + right_wall

    # 2. Integrated reinforced horizontal-SKADIS dovetail mount strip at the upper back wall
    dt_y_center = height - DOVETAIL_STRIP_H / 2.0 - 1.0
    dt_width = width - 4.0  # Stay 2 mm clear of the left/right fold hinges
    dt_strip = bd.Box(
        dt_width,
        DOVETAIL_STRIP_H,
        DOVETAIL_STRIP_Z,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((0.0, dt_y_center, 0.0)))
    body = body + dt_strip
    body = cut_horizontal_dovetail_slot(body, y_center=dt_y_center, x_span=dt_width + 2.0)

    # 3. Interlocking corner & floor locking tabs (protrude from Front & Bottom into Side-wall slots)
    # When Front wall (Y in [-D-Hf, -D]) folds up 90 deg at Y=-D (after Bottom folds up 90 deg at Y=0):
    # - Front edge at Y = -D - s (s in [0, Hf]) meets Side wall's front edge (X = +/-(hw + D), Y = s)!
    # - Bottom edge at Y = -u (u in [0, D]) meets Side wall's bottom edge (X = +/-(hw + u), Y = 0)!
    tab_len = 10.0
    tab_protrude = t  # Flush with outer side-wall face when snapped in
    slot_len = tab_len + 2.0 * TAB_CLEARANCE
    slot_w = t + 2.0 * TAB_CLEARANCE

    # Two locking tabs per vertical front corner (at s = 0.28*Hf and s = 0.72*Hf)
    for frac in (0.28, 0.72):
        s = front_height * frac
        y_front_tab = -depth - s
        for sign in (-1.0, 1.0):
            # Tab protruding from Front wall in +/-X
            tab = bd.Box(
                tab_protrude + 0.5,
                tab_len,
                t,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            ).moved(bd.Location((sign * (hw + tab_protrude / 2.0 - 0.25), y_front_tab, 0.0)))
            body = body + tab

            # Matching through-slot near the front edge of the Side wall (inset 4.0 mm from outer edge?
            # Wait: Front wall outer face is at X = +/-hw; when folded, Front wall lies inside side walls,
            # so side wall's front edge at X = +/-(hw + depth) receives the tab centered at X = +/-(hw + depth - t/2)!)
            slot = bd.Box(
                slot_w,
                slot_len,
                t + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            ).moved(bd.Location((sign * (hw + depth - t / 2.0 - 0.3), s, -1.0)))
            body = body - slot

    # One floor-to-side locking tab per side (at u = 0.50 * depth)
    u = depth * 0.50
    for sign in (-1.0, 1.0):
        tab = bd.Box(
            tab_protrude + 0.5,
            tab_len,
            t,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((sign * (hw + tab_protrude / 2.0 - 0.25), -u, 0.0)))
        body = body + tab

        slot = bd.Box(
            slot_len,
            slot_w,
            t + 2.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((sign * (hw + u), t / 2.0 + 0.3, -1.0)))
        body = body - slot

    # 4. Cut the four 92-deg living-hinge V-grooves (leaving 0.40 mm = 2 bottom layers)
    body = _cut_v_groove_y(body, -hw, -0.5, height + 0.5)       # Left wall fold
    body = _cut_v_groove_y(body, hw, -0.5, height + 0.5)        # Right wall fold
    body = _cut_v_groove_x(body, 0.0, -hw - 0.5, hw + 0.5)      # Bottom floor fold
    body = _cut_v_groove_x(body, -depth, -hw - 0.5, hw + 0.5)   # Front wall fold

    part = bd.Part(body.wrapped)
    part.label = label
    part.color = srgb("#D8DDE3")
    return part


@step(out="../STEP/skadis_bin_foldable_small.step")
@stl(out="../STL/skadis_bin_foldable_small.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/skadis_bin_foldable_small.3mf", mesh_tolerance=5e-4)
def skadis_bin_foldable_small():
    return make_foldable_bin(80.0, 55.0, 55.0, 42.0, label="skadis_bin_foldable_small")


@step(out="../STEP/skadis_bin_foldable_medium.step")
@stl(out="../STL/skadis_bin_foldable_medium.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/skadis_bin_foldable_medium.3mf", mesh_tolerance=5e-4)
def skadis_bin_foldable_medium():
    return make_foldable_bin(110.0, 62.0, 62.0, 46.0, label="skadis_bin_foldable_medium")


if __name__ == "__main__":
    skadis_bin_foldable_small()
    skadis_bin_foldable_medium()
