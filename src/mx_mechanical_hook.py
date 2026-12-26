"""Angled horizontal-slot SKADIS hook for Logitech MX Mechanical keyboard (use 2-3x).

Print flat on its side (Z = 0..14.2 mm, already oriented print-ready) for
continuous XY perimeters from the rear SKADIS L-hook through the angled
keyboard cradle and front retaining lip — zero supports, maximum strength.

Designed for the Logitech MX Mechanical (Full-Size 433.85 x 131.55 x 26.10 mm,
828 g; Mini 312.60 x 131.55 x 26.10 mm, 612 g) and any low-profile mechanical
keyboard up to 28.5 mm thick (including keycaps & feet).

Mount 2 hooks spaced 200-240 mm apart (or 3 hooks spaced 120-160 mm apart)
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

# Keyboard cradle parameters (Logitech MX Mechanical: 26.1 mm total height)
KB_CRADLE_DEPTH = 28.5      # Clear pocket depth for 26.1 mm keyboard + 2.4 mm clearance
KB_CRADLE_ANGLE_DEG = 10.0  # Upward tilt so keyboard rests securely against board
KB_ARM_THICKNESS = 6.5      # Rigid bottom support arm thickness
KB_LIP_HEIGHT = 14.0        # Front upward retaining lip height above cradle floor
KB_LIP_THICKNESS = 5.5      # Front retaining lip thickness
BACK_SPINE_DROP = 34.0      # Spine below slot pressing flat against board face
BACK_SPINE_THICKNESS = 6.0  # Spine thickness on front face of SKADIS board
GUSSET_DROP = 16.0          # Under-arm triangular gusset depth for zero flex


def make_mx_mechanical_hook() -> bd.Part:
    """Build one side-printed angled keyboard hook (Z = 0..HOOK_WIDTH).

    Print-ready XY plane:
    - X < 0: behind the SKADIS board (L-hook locking leg)
    - X = 0: front face of the SKADIS board
    - X > 0: protruding forward into the room (keyboard cradle)
    - Y: vertical on the board (+Y = up, -Y = down)
    - Z: hook width (0..14.2 mm, fits 15.0 mm wide horizontal SKADIS slot)
    """
    ang = math.radians(KB_CRADLE_ANGLE_DEG)
    ca, sa = math.cos(ang), math.sin(ang)

    # Rear SKADIS L-hook (same proven dimensions as skadis_h_hook.py)
    y_top = HOOK_NECK_HEIGHT / 2.0
    y_bot = -HOOK_NECK_HEIGHT / 2.0
    x_board_back = -HOOK_BOARD_GAP
    x_leg_back = x_board_back - HOOK_LEG_THICKNESS
    y_leg_tip = y_bot - HOOK_LEG_DROP

    # Front spine & angled cradle geometry
    # Inner back wall of keyboard pocket is at X = BACK_SPINE_THICKNESS (flat vertical
    # against the keyboard's underside), starting at Y = y_cradle_back.
    x_back_rest = BACK_SPINE_THICKNESS
    y_cradle_back = -18.0

    # Cradle floor runs forward along angle `ang` for KB_CRADLE_DEPTH
    x_pocket_front = x_back_rest + KB_CRADLE_DEPTH * ca
    y_pocket_front = y_cradle_back + KB_CRADLE_DEPTH * sa

    # Front retaining lip rises perpendicular to the tilted cradle floor
    # Perpendicular upward direction is (-sa, ca)
    x_lip_inner_top = x_pocket_front - KB_LIP_HEIGHT * sa
    y_lip_inner_top = y_pocket_front + KB_LIP_HEIGHT * ca

    x_lip_outer_top = x_lip_inner_top + KB_LIP_THICKNESS * ca
    y_lip_outer_top = y_lip_inner_top + KB_LIP_THICKNESS * sa

    # Outer bottom corner of the front lip/arm
    x_arm_outer_front = (
        x_pocket_front + KB_LIP_THICKNESS * ca + KB_ARM_THICKNESS * sa
    )
    y_arm_outer_front = (
        y_pocket_front + KB_LIP_THICKNESS * sa - KB_ARM_THICKNESS * ca
    )

    # Under-arm gusset tapers back down to the lower spine on the board face (X = 0)
    x_gusset_root = x_back_rest + 8.0 * ca + KB_ARM_THICKNESS * sa
    y_gusset_root = y_cradle_back + 8.0 * sa - KB_ARM_THICKNESS * ca
    y_spine_bottom = -BACK_SPINE_DROP

    pts = [
        # Top of hook neck -> rear L-hook
        (0.0, y_top),
        (x_leg_back, y_top),
        (x_leg_back, y_leg_tip + 1.5),
        (x_leg_back + 1.5, y_leg_tip),
        (x_board_back, y_leg_tip),
        (x_board_back, y_bot),
        (0.0, y_bot),
        # Spine down the front face of the SKADIS board
        (0.0, y_spine_bottom),
        (x_back_rest, y_spine_bottom),
        # Under-arm gusset to front arm underside
        (x_gusset_root, y_gusset_root),
        (x_arm_outer_front, y_arm_outer_front),
        # Front lip outer -> inner
        (x_lip_outer_top, y_lip_outer_top),
        (x_lip_inner_top, y_lip_inner_top),
        # Inner cradle floor -> back rest -> top of front spine
        (x_pocket_front, y_pocket_front),
        (x_back_rest, y_cradle_back),
        (x_back_rest, y_top + 4.0),
        (0.0, y_top + 4.0),
    ]

    with bd.BuildSketch() as sk:
        bd.Polygon(pts, align=None)
        # Round the exposed front-lip and cradle-pocket vertices for a smooth finish
        verts = sk.vertices()
        round_targets = [
            (x_lip_inner_top, y_lip_inner_top, 2.0),
            (x_lip_outer_top, y_lip_outer_top, 2.0),
            (x_arm_outer_front, y_arm_outer_front, 3.0),
            (x_pocket_front, y_pocket_front, 2.5),
            (x_back_rest, y_cradle_back, 2.5),
            (x_back_rest, y_top + 4.0, 2.0),
            (x_back_rest, y_spine_bottom, 2.0),
        ]
        for tx, ty, rad in round_targets:
            match = [
                v for v in sk.vertices()
                if math.hypot(v.X - tx, v.Y - ty) < 0.2
            ]
            if match:
                bd.fillet(match, radius=rad)

    body = bd.extrude(sk.sketch, amount=HOOK_WIDTH)

    # Subtle 0.6 mm chamfer on outer Z faces of the cradle for hand-feel (skip rear hook)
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
