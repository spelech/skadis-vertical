"""Sculpted contoured Google Stadia controller mount for horizontal-slot SKADIS.

Inspired by Printables #453499 (IKEA SKADIS Stadia Controller Holder by orax).
Print 1x flat on the backplate (Z = 0) with ZERO supports (+ 2x skadis_h_hook).

Design:
- Flowing contoured U-cradle matched to the 163 mm wide Google Stadia body and
  swept cylindrical-oval handles (~18 deg outward grip sweep).
- Smooth B-spline side cradle + curved front retaining lips.
- Hidden horizontal 60-deg dovetail channel on the back takes 2x skadis_h_hook.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_hooks import cut_horizontal_dovetail_slot

PLATE_WIDTH = 88.0
PLATE_HEIGHT = 48.0
PLATE_THICKNESS = 10.0

CRADLE_REACH_Z = 66.0


def _stadia_curved_cradle() -> bd.Solid:
    """Build a sculpted curved cradle matched to the wider Stadia grip contour."""
    # Swept U-contour in XY (wider X = +/-46 mm for the 163 mm Stadia controller)
    outer_r = [
        (0.0, -24.0),
        (28.0, -23.0),
        (43.0, -14.0),
        (46.0, 2.0),
        (41.0, 18.0),
        (31.0, 18.0),
        (26.0, 4.0),
        (19.0, -9.0),
        (0.0, -12.0),
    ]
    outer_l = [(-x, y) for x, y in reversed(outer_r[1:-1])]
    wing_pts = outer_r + outer_l

    with bd.BuildSketch(bd.Plane.XY.offset(PLATE_THICKNESS - 1.0)) as xy_sk:
        with bd.BuildLine():
            bd.Spline(wing_pts, periodic=True)
        bd.make_face()
    xy_prism = bd.extrude(xy_sk.sketch, amount=CRADLE_REACH_Z - (PLATE_THICKNESS - 1.0))

    # Smooth spline side cradle tailored to Stadia's cylindrical grip neck
    yz_plane = bd.Plane(
        origin=(-55.0, 0.0, 0.0),
        x_dir=(0.0, 0.0, 1.0),
        z_dir=(-1.0, 0.0, 0.0),
    )
    top_curve = [
        (PLATE_THICKNESS - 1.0, 20.0),
        (22.0, 7.0),
        (36.0, -5.0),
        (50.0, -5.0),
        (60.0, 4.0),
        (CRADLE_REACH_Z, 8.0),
    ]
    bot_curve = [
        (CRADLE_REACH_Z, 0.0),
        (58.0, -12.0),
        (42.0, -15.0),
        (24.0, -18.0),
        (PLATE_THICKNESS - 1.0, -25.0),
    ]
    with bd.BuildSketch(yz_plane) as yz_sk:
        with bd.BuildLine():
            bd.Spline(top_curve)
            bd.Line(top_curve[-1], bot_curve[0])
            bd.Spline(bot_curve)
            bd.Line(bot_curve[-1], top_curve[0])
        bd.make_face()
    yz_prism = bd.extrude(yz_sk.sketch, amount=-110.0)

    return (xy_prism & yz_prism).solids()[0]


def make_stadia_mount() -> bd.Part:
    """Build the sculpted curved Google Stadia SKADIS mount (Z = 0 is backplate)."""
    with bd.BuildSketch() as plate_sk:
        bd.RectangleRounded(PLATE_WIDTH, PLATE_HEIGHT, 18.0)
    plate = bd.extrude(plate_sk.sketch, amount=PLATE_THICKNESS)

    cradle = _stadia_curved_cradle()
    body = plate + cradle

    body = cut_horizontal_dovetail_slot(body, y_center=6.0, x_span=PLATE_WIDTH + 4.0)

    part = bd.Part(body.wrapped)
    part.label = "stadia_mount"
    part.color = srgb("#D94A38")
    return part


@step(out="../STEP/stadia_mount.step")
@stl(out="../STL/stadia_mount.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/stadia_mount.3mf", mesh_tolerance=5e-4)
def stadia_mount():
    return make_stadia_mount()


if __name__ == "__main__":
    stadia_mount()
