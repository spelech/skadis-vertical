"""Universal horizontal-slot SKADIS hook (side-printed, 100% support-free).

Print flat on Z = 0 (already oriented print-ready!) for continuous XY perimeters
around the entire L-hook bend and dovetail rail — maximum shear & bending strength.

Quantities needed:
- 4x per MOZA QR mount (8x for 2 wheels)
- 2x for Xbox Elite Series 2 mount
- 2x for Google Stadia mount
- 2x for SteelSeries Arctis Nova 7X hanger
Total = 14x hooks (prints together on one small plate in ~25 min).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_hooks import (
    H_DT_DEPTH_Z,
    H_DT_NECK_Y,
    H_DT_WIDE_Y,
    HOOK_BOARD_GAP,
    HOOK_LEG_DROP,
    HOOK_LEG_THICKNESS,
    HOOK_NECK_HEIGHT,
    HOOK_WIDTH,
)


def make_skadis_h_hook_print_ready() -> bd.Part:
    """Build the horizontal-slot SKADIS hook flat on its side (Z = 0..HOOK_WIDTH).

    In this print-ready XY plane:
    - X is the installed Z axis (X > 0 = inside accessory dovetail, X < 0 = behind SKADIS board).
    - Y is the installed Y axis (up/down on the board).
    - Z is the hook width (0..14.2 mm, fits 15.0 mm wide horizontal SKADIS slot).
    """
    hy_neck = H_DT_NECK_Y / 2.0
    hy_wide = H_DT_WIDE_Y / 2.0
    dt_x = H_DT_DEPTH_Z

    # Kinematically verified angled upward-hooking rear tab (rotates cleanly through
    # a 5.0 mm tall x 5.0 mm thick horizontal SKADIS slot, then locks behind upper board wall).
    y_top = HOOK_NECK_HEIGHT / 2.0
    y_bot = -HOOK_NECK_HEIGHT / 2.0
    x_board_back = -HOOK_BOARD_GAP
    rise = HOOK_LEG_DROP
    leg_t = HOOK_LEG_THICKNESS

    import math

    # Single continuous 2D outline (dovetail rail on +X, smooth rounded angled rear hook on -X)
    tip_outer = (x_board_back - leg_t - rise * 0.5, y_top + rise - 0.8)
    tip_inner = (x_board_back - leg_t * 0.4 - rise * 0.5, y_top + rise)
    pts = [
        (0.0, hy_neck),
        (dt_x, hy_wide),
        (dt_x, -hy_wide),
        (0.0, -hy_neck),
        (0.0, y_bot),
        (x_board_back, y_bot),
        tip_outer,
        tip_inner,
        (x_board_back, y_top),
        (0.0, y_top),
    ]

    with bd.BuildSketch() as sk:
        bd.Polygon(pts, align=None)
        # Smooth rounded corners on the rear hook so it glides cleanly into the 15x5 mm slot
        round_targets = [
            (x_board_back, y_bot, 2.0),
            (tip_outer[0], tip_outer[1], 0.75),
            (tip_inner[0], tip_inner[1], 0.75),
            (x_board_back, y_top, 0.8),
        ]
        for tx, ty, rad in round_targets:
            match = [v for v in sk.vertices() if math.hypot(v.X - tx, v.Y - ty) < 0.2]
            if match:
                bd.fillet(match, radius=rad)

    body = bd.extrude(sk.sketch, amount=HOOK_WIDTH)

    part = bd.Part(body.wrapped)
    part.label = "skadis_h_hook"
    part.color = srgb("#2B313A")
    return part


@step(out="../STEP/skadis_h_hook.step")
@stl(out="../STL/skadis_h_hook.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/skadis_h_hook.3mf", mesh_tolerance=5e-4)
def skadis_h_hook():
    return make_skadis_h_hook_print_ready()


if __name__ == "__main__":
    skadis_h_hook()
