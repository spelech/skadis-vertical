"""Downward-angled display hook for Logitech MX Mechanical keyboard on horizontal SKADIS (use 2-3x).

Print flat on its side (Z = 0..14.2 mm, already oriented print-ready) for
continuous XY perimeters from the rear SKADIS L-hook through the downward-angled
support arm and front retaining lip — zero supports, maximum strength.

Designed for the Logitech MX Mechanical (Full-Size 433.85 x 131.55 x 26.10 mm,
828 g; Mini 312.60 x 131.55 x 26.10 mm, 612 g):
- Arm slopes DOWNWARD at 20 deg from horizontal so the keyboard leans back at a
  clean 20 deg display angle against the SKADIS board, showing the full keycap layout.
- Keyboard's 26.1 mm bottom edge sits flush against the sloped cradle floor and is
  locked in place by the 16 mm front retaining hook.
- Mount 2 hooks spaced 200-240 mm apart (or 3 hooks spaced 120-160 mm apart)
  in any row of 40 mm pitch horizontal SKADIS slots.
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

# Display-angle keyboard cradle parameters (measured Logitech MX Mechanical:
# 10 mm front/bottom edge, ~17 mm top/rear edge, 132 mm front-to-back depth).
# At 20 deg display lean from vertical:
#   back-bottom corner sits at X = 132 * sin(20 deg) = 45.1 mm from SKADIS board;
#   front-bottom corner sits at X = 45.1 + 10 * cos(20 deg) = 54.5 mm from board;
#   arm length from 6.5 mm spine to inner front lip = (54.5 - 6.5) / cos(20 deg) ~= 51.1 -> 52.0 mm.
KB_DISPLAY_ANGLE_DEG = 20.0   # Downward slope of arm (= backward display lean of keyboard)
KB_ARM_LENGTH = 52.0          # Arm length along -20 deg slope from spine to inner front lip
KB_ARM_THICKNESS = 7.0        # Rigid support arm thickness
KB_LIP_HEIGHT = 10.5          # Matches 10 mm front edge cleanly without hitting bottom-row keycaps
KB_LIP_THICKNESS = 5.5        # Front retaining lip thickness
BACK_SPINE_DROP = 34.0        # Spine below slot pressing flat against board face
BACK_SPINE_THICKNESS = 6.5    # Spine thickness on front face of SKADIS board


def make_mx_mechanical_hook() -> bd.Part:
    """Build one side-printed downward-angled keyboard display hook (Z = 0..HOOK_WIDTH).

    Print-ready XY plane:
    - X < 0: behind the SKADIS board (L-hook locking leg)
    - X = 0: front face of the SKADIS board
    - X > 0: protruding forward into the room (downward-angled display cradle)
    - Y: vertical on the board (+Y = up, -Y = down)
    - Z: hook width (0..14.2 mm, fits 15.0 mm wide horizontal SKADIS slot)
    """
    # Downward angle: arm unit vector is (ca, -sa), perpendicular upward is (sa, ca)
    ang = math.radians(KB_DISPLAY_ANGLE_DEG)
    ca, sa = math.cos(ang), math.sin(ang)

    # Kinematically verified angled upward-hooking rear tab (tilt nose-up ~45 deg to insert
    # through the 15x5 mm horizontal slot, then swing down so the 34 mm spine braces on the board).
    y_top = HOOK_NECK_HEIGHT / 2.0
    y_bot = -HOOK_NECK_HEIGHT / 2.0
    x_board_back = -HOOK_BOARD_GAP
    rise = HOOK_LEG_DROP
    leg_t = HOOK_LEG_THICKNESS

    # Spine on front face of SKADIS board (X = 0..BACK_SPINE_THICKNESS), flush at y_top (no upper nub)
    x_spine = BACK_SPINE_THICKNESS
    y_arm_root_top = -6.0  # Upper root of the downward-sloping arm

    # Inner cradle floor slopes DOWNWARD along (ca, -sa) for KB_ARM_LENGTH
    x_pocket_front = x_spine + KB_ARM_LENGTH * ca
    y_pocket_front = y_arm_root_top - KB_ARM_LENGTH * sa

    # Front retaining lip rises perpendicular to arm along (sa, ca)
    x_lip_inner_top = x_pocket_front + KB_LIP_HEIGHT * sa
    y_lip_inner_top = y_pocket_front + KB_LIP_HEIGHT * ca

    x_lip_outer_top = x_lip_inner_top + KB_LIP_THICKNESS * ca
    y_lip_outer_top = y_lip_inner_top - KB_LIP_THICKNESS * sa

    # Outer bottom corner of the front arm/lip
    x_arm_outer_front = (
        x_pocket_front + KB_LIP_THICKNESS * ca - KB_ARM_THICKNESS * sa
    )
    y_arm_outer_front = (
        y_pocket_front - KB_LIP_THICKNESS * sa - KB_ARM_THICKNESS * ca
    )

    # Under-arm gusset connects from lower arm back to the bottom of the board spine
    gusset_dist = 18.0
    x_gusset_root = x_spine + gusset_dist * ca - KB_ARM_THICKNESS * sa
    y_gusset_root = y_arm_root_top - gusset_dist * sa - KB_ARM_THICKNESS * ca
    y_spine_bottom = -BACK_SPINE_DROP

    tip_inner = (x_board_back - leg_t * 0.4 - rise * 0.5, y_top + rise)
    tip_outer = (x_board_back - leg_t - rise * 0.5, y_top + rise - 0.8)

    pts = [
        # Top of hook neck -> smooth rounded angled upward rear hook -> bottom of hook neck
        (0.0, y_top),
        (x_board_back, y_top),
        tip_inner,
        tip_outer,
        (x_board_back, y_bot),
        (0.0, y_bot),
        # Spine down the front face of the SKADIS board
        (0.0, y_spine_bottom),
        (x_spine, y_spine_bottom),
        # Under-arm gusset -> arm underside -> outer front corner
        (x_gusset_root, y_gusset_root),
        (x_arm_outer_front, y_arm_outer_front),
        # Front retaining lip outer -> inner
        (x_lip_outer_top, y_lip_outer_top),
        (x_lip_inner_top, y_lip_inner_top),
        # Inner cradle floor -> back spine -> flush top of spine (y_top)
        (x_pocket_front, y_pocket_front),
        (x_spine, y_arm_root_top),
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
            # Front cradle & lip fillets
            (x_lip_inner_top, y_lip_inner_top, 2.0),
            (x_lip_outer_top, y_lip_outer_top, 2.0),
            (x_arm_outer_front, y_arm_outer_front, 3.0),
            (x_pocket_front, y_pocket_front, 2.5),
            (x_spine, y_arm_root_top, 2.5),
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
