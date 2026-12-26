"""45-degree display hook for Logitech MX Mechanical keyboard on horizontal SKADIS (use 2-3x).

Print flat on its side (Z = 0..11.0 mm, already oriented print-ready) for
continuous XY perimeters from the rear SKADIS hook through the braced horizontal
cantilever arm and 45-deg front cradle — zero supports, maximum strength.

Designed for the measured Logitech MX Mechanical (132 mm deep, 10 mm front edge,
~17 mm rear edge):
- Compact horizontal arm reaches out ~93 mm from the SKADIS board without wasting
  vertical space below the slot.
- 45-deg tilted cradle pocket + 11 mm retaining lip holds the keyboard at a clean
  45-deg display angle (~93 mm total vertical height on the board).
- Kinematically verified rounded upward-locking rear hook (11.0 mm wide, 3.2 mm neck)
  rotates smoothly into 15x5 mm horizontal SKADIS slots.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_hooks import (
    HOOK_BOARD_GAP,
    HOOK_LEG_DROP,
    HOOK_LEG_THICKNESS,
    HOOK_NECK_HEIGHT,
    HOOK_WIDTH,
)

# 45-deg display cradle parameters (measured Logitech MX Mechanical: 132 mm deep, 10 mm front edge)
KB_TILT_DEG = 45.0            # Keyboard lean angle from vertical (= 45 deg display tilt)
KB_DEPTH = 132.0
KB_FRONT_EDGE = 11.0          # Pocket floor length along +45 deg (fits 10 mm front edge + 1.0 mm)
KB_LIP_HEIGHT = 7.5           # Catches the 10 mm front deck cleanly without touching bottom-row keycaps
KB_LIP_THICKNESS = 5.5
KB_ARM_THICKNESS = 7.5        # Rigid horizontal cantilever arm thickness
BACK_SPINE_DROP = 38.0        # Spine below slot bracing against SKADIS board face
BACK_SPINE_THICKNESS = 6.5


def make_mx_mechanical_hook() -> bd.Part:
    """Build one side-printed 45-deg keyboard display hook (Z = 0..HOOK_WIDTH)."""
    ang = math.radians(KB_TILT_DEG)
    ca, sa = math.cos(ang), math.sin(ang)

    # Kinematically verified rounded upward-hooking rear tab
    y_top = HOOK_NECK_HEIGHT / 2.0
    y_bot = -HOOK_NECK_HEIGHT / 2.0
    x_board_back = -HOOK_BOARD_GAP
    rise = HOOK_LEG_DROP
    leg_t = HOOK_LEG_THICKNESS
    tip_inner = (x_board_back - leg_t * 0.4 - rise * 0.5, y_top + rise)
    tip_outer = (x_board_back - leg_t - rise * 0.5, y_top + rise - 0.8)

    # Front spine on board face (X = 0..BACK_SPINE_THICKNESS), flush at y_top (no upper nub)
    x_spine = BACK_SPINE_THICKNESS
    y_arm_top = -6.0
    y_arm_bot = y_arm_top - KB_ARM_THICKNESS
    y_spine_bottom = -BACK_SPINE_DROP

    # Back-bottom corner of 45-deg leaning keyboard sits at X = KB_DEPTH * sin(45 deg) = 93.34 mm
    # Keyboard underside runs up-left along (-sa, +ca); its 10 mm bottom edge runs up-right along (+ca, +sa)!
    x_cradle_back = KB_DEPTH * sa
    y_cradle_back = y_arm_top

    # Cradle floor runs UP-RIGHT along (+ca, +sa) for KB_FRONT_EDGE (11.0 mm)
    x_pocket_front = x_cradle_back + KB_FRONT_EDGE * ca
    y_pocket_front = y_cradle_back + KB_FRONT_EDGE * sa

    # Front retaining lip rises UP-LEFT along (-sa, +ca) parallel to the keyboard front face
    x_lip_inner_top = x_pocket_front - KB_LIP_HEIGHT * sa
    y_lip_inner_top = y_pocket_front + KB_LIP_HEIGHT * ca

    x_lip_outer_top = x_lip_inner_top + KB_LIP_THICKNESS * ca
    y_lip_outer_top = y_lip_inner_top + KB_LIP_THICKNESS * sa

    # Outer front-bottom corner of the cradle
    x_cradle_outer_front = (
        x_pocket_front + KB_LIP_THICKNESS * ca + KB_ARM_THICKNESS * sa
    )
    y_cradle_outer_front = (
        y_pocket_front + KB_LIP_THICKNESS * sa - KB_ARM_THICKNESS * ca
    )

    # Smooth horizontal arm underside meets cradle outer corner
    x_arm_elbow_bot = x_cradle_back + 2.0
    y_arm_elbow_bot = y_arm_bot

    # Under-arm triangular gusset from lower board spine to horizontal arm underside
    x_gusset_root = x_spine + 34.0
    y_gusset_root = y_arm_bot

    pts = [
        # Rear SKADIS hook (rounded upward locking tab)
        (0.0, y_top),
        (x_board_back, y_top),
        tip_inner,
        tip_outer,
        (x_board_back, y_bot),
        (0.0, y_bot),
        # Board-brace spine
        (0.0, y_spine_bottom),
        (x_spine, y_spine_bottom),
        # Gusset -> horizontal arm underside -> cradle outer bottom
        (x_gusset_root, y_gusset_root),
        (x_arm_elbow_bot, y_arm_elbow_bot),
        (x_cradle_outer_front, y_cradle_outer_front),
        # Front lip outer -> inner
        (x_lip_outer_top, y_lip_outer_top),
        (x_lip_inner_top, y_lip_inner_top),
        # 45-deg cradle floor -> horizontal arm top -> spine
        (x_pocket_front, y_pocket_front),
        (x_cradle_back, y_cradle_back),
        (x_spine, y_arm_top),
        (x_spine, y_top),
    ]

    with bd.BuildSketch() as sk:
        bd.Polygon(pts, align=None)
        round_targets = [
            # Rear hook smooth glide fillets
            (x_board_back, y_bot, 2.0),
            (tip_outer[0], tip_outer[1], 0.75),
            (tip_inner[0], tip_inner[1], 0.75),
            (x_board_back, y_top, 0.8),
            # Front cradle & arm fillets
            (x_lip_inner_top, y_lip_inner_top, 2.0),
            (x_lip_outer_top, y_lip_outer_top, 2.0),
            (x_cradle_outer_front, y_cradle_outer_front, 3.0),
            (x_pocket_front, y_pocket_front, 2.0),
            (x_cradle_back, y_cradle_back, 2.0),
            (x_spine, y_arm_top, 2.5),
            (x_spine, y_top, 1.5),
            (x_spine, y_spine_bottom, 2.0),
        ]
        for tx, ty, rad in round_targets:
            match = [
                v for v in sk.vertices()
                if math.hypot(v.X - tx, v.Y - ty) < 0.2
            ]
            if match:
                bd.fillet(match, radius=rad)

    body = bd.extrude(sk.sketch, amount=HOOK_WIDTH)

    part = bd.Part(body.wrapped)
    part.label = "mx_mechanical_hook"
    part.color = srgb("#2B313A")
    return part


@step(out="../STEP/mx_mechanical_hook.step")
@stl(out="../STL/mx_mechanical_hook.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/mx_mechanical_hook.3mf", mesh_tolerance=5e-4)
def mx_mechanical_hook():
    return make_mx_mechanical_hook()


if __name__ == "__main__":
    mx_mechanical_hook()
