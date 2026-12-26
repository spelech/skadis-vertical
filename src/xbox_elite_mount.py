"""Sculpted curved minimalistic Xbox Elite Series 2 mount for horizontal-slot SKADIS.

Inspired by Printables #529141 (Minimalistic Xbox Elite Series 2 Controller Stand).
Print 1x flat on the backplate (Z = 0) with ZERO supports (+ 2x skadis_h_hook).

Design:
- Flowing, organically curved U-wing cradle wraps the lower grip valleys with
  smooth B-spline profiles (no boxy straight pegs!).
- Deep central U-scoop (44 mm wide) leaves full clearance for all 4 rear Elite/Scuf
  paddles and hair-trigger locks.
- Smoothly curved upturned front tips cradle the controller tilted back ~12 deg.
- Hidden horizontal 60-deg dovetail channel on the back takes 2x skadis_h_hook.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_hooks import cut_horizontal_dovetail_slot

PLATE_WIDTH = 82.0
PLATE_HEIGHT = 48.0
PLATE_THICKNESS = 10.0

CRADLE_REACH_Z = 64.0


def _curved_wing_cradle() -> bd.Solid:
    """Build a sculpted curved U-wing cradle by intersecting a flowing XY wing with a spline YZ side contour."""
    # 1. Flowing gull-wing / U-shaped planform in XY (extruded Z = PLATE_THICKNESS-1..CRADLE_REACH_Z)
    # Outer curved sweep spans X = +/-42 mm; deep inner U-cutout (+/-22 mm) clears all 4 Elite paddles!
    outer_r = [
        (0.0, -24.0),
        (24.0, -23.0),
        (39.0, -14.0),
        (42.0, 2.0),
        (37.0, 18.0),
        (27.0, 18.0),
        (23.0, 4.0),
        (17.0, -8.0),
        (0.0, -11.0),
    ]
    outer_l = [(-x, y) for x, y in reversed(outer_r[1:-1])]
    wing_pts = outer_r + outer_l

    with bd.BuildSketch(bd.Plane.XY.offset(PLATE_THICKNESS - 1.0)) as xy_sk:
        with bd.BuildLine():
            bd.Spline(wing_pts, periodic=True)
        bd.make_face()
    xy_prism = bd.extrude(xy_sk.sketch, amount=CRADLE_REACH_Z - (PLATE_THICKNESS - 1.0))

    # 2. Smooth ergonomic side profile in YZ (continuous spline cradle + curved front hook)
    yz_plane = bd.Plane(
        origin=(-50.0, 0.0, 0.0),
        x_dir=(0.0, 0.0, 1.0),
        z_dir=(-1.0, 0.0, 0.0),
    )
    # Note: z_dir = (-1, 0, 0) so extruding -100 goes from X = -50 to X = +50
    top_curve = [
        (PLATE_THICKNESS - 1.0, 20.0),
        (22.0, 8.0),
        (36.0, -3.0),
        (48.0, -4.0),
        (58.0, 4.0),
        (CRADLE_REACH_Z, 8.0),
    ]
    bot_curve = [
        (CRADLE_REACH_Z, 0.0),
        (56.0, -11.0),
        (40.0, -15.0),
        (24.0, -18.0),
        (PLATE_THICKNESS - 1.0, -25.0),
    ]
    with bd.BuildSketch(yz_plane) as yz_sk:
        with bd.BuildLine():
            l1 = bd.Spline(top_curve)
            l2 = bd.Line(top_curve[-1], bot_curve[0])
            l3 = bd.Spline(bot_curve)
            l4 = bd.Line(bot_curve[-1], top_curve[0])
        bd.make_face()
    yz_prism = bd.extrude(yz_sk.sketch, amount=-100.0)

    return (xy_prism & yz_prism).solids()[0]


def make_xbox_elite_mount() -> bd.Part:
    """Build the sculpted curved Xbox Elite Series 2 SKADIS mount (Z = 0 is backplate)."""
    # 1. Contoured pill-shaped backplate
    with bd.BuildSketch() as plate_sk:
        bd.RectangleRounded(PLATE_WIDTH, PLATE_HEIGHT, 18.0)
    plate = bd.extrude(plate_sk.sketch, amount=PLATE_THICKNESS)

    # 2. Fuse sculpted curved U-wing cradle
    cradle = _curved_wing_cradle()
    body = plate + cradle

    # 3. Cut horizontal 60-deg dovetail channel at Y = +6.0 (2x skadis_h_hook at X = +/-20 mm)
    body = cut_horizontal_dovetail_slot(body, y_center=6.0, x_span=PLATE_WIDTH + 4.0)

    part = bd.Part(body.wrapped)
    part.label = "xbox_elite_mount"
    part.color = srgb("#2E6F40")
    return part


@step(out="../STEP/xbox_elite_mount.step")
@stl(out="../STL/xbox_elite_mount.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/xbox_elite_mount.3mf", mesh_tolerance=5e-4)
def xbox_elite_mount():
    return make_xbox_elite_mount()


if __name__ == "__main__":
    xbox_elite_mount()
