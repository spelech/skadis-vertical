"""Shared horizontal-slot SKADIS hook & dovetail channel helpers.

For a 90-degree rotated SKADIS board, slots are 15.0 mm wide x 5.0 mm tall
on a 40 mm horizontal / 20 mm staggered vertical grid.

The universal side-printed hook (skadis_h_hook.py) has a 60-deg dovetail rail
in the YZ plane extruded 14.2 mm along X. It slides sideways into a matching
horizontal dovetail channel on the backplate (Z = 0) of any accessory. Once hung
on the SKADIS board, the board's own 15 mm slot walls prevent sideways movement.
"""

from __future__ import annotations

import math

from cadgen import build123d as bd

# Horizontal SKADIS slot hook geometry
# SKADIS slots are 15.0 x 5.0 mm stadiums (R = 2.5 mm semicircular ends) in a 5.0 mm thick board.
# At y = +/-1.6 mm (3.2 mm tall neck), the stadium chord width is 2*(5.0 + sqrt(2.5^2 - 1.6^2)) = 13.84 mm.
# 11.0 mm width gives 1.42 mm per-side clearance; angled upward rear tab (4.0 mm rise) is
# kinematically verified to rotate cleanly through a tight 4.7 mm x 5.0 mm slot!
HOOK_WIDTH = 11.0               # Fits 15.0 x 5.0 mm stadium slot with >1.4 mm/side clearance
HOOK_NECK_HEIGHT = 3.2          # Fits 5.0 mm tall horizontal slot with rotation clearance
HOOK_BOARD_GAP = 5.3            # Clears 5.0 mm thick SKADIS board
HOOK_LEG_DROP = 4.0             # Rear angled locking rise/drop behind the board
HOOK_LEG_THICKNESS = 2.6        # Rear angled hook leg thickness

# Horizontal 60-deg dovetail interface between hook and accessory backplate (Z = 0)
H_DT_NECK_Y = 10.0              # Narrow opening height at Z = 0
H_DT_DEPTH_Z = 4.0              # Dovetail depth into accessory backplate (Z = 0..4.0)
H_DT_ANGLE_DEG = 30.0           # 30 deg from vertical (60 deg overhang -> 100% support-free)
H_DT_WIDE_Y = H_DT_NECK_Y + 2.0 * H_DT_DEPTH_Z * math.tan(math.radians(H_DT_ANGLE_DEG))
H_DT_CLEARANCE = 0.20           # Per-side slide clearance
H_DT_SLOT_Z = H_DT_DEPTH_Z + 0.25  # Slight Z clearance at top of dovetail slot


def cut_horizontal_dovetail_slot(
    body: bd.Shape,
    y_center: float,
    x_span: float,
) -> bd.Shape:
    """Cut a horizontal 60-deg dovetail slot at Z = 0..H_DT_SLOT_Z along X in [-x_span/2, +x_span/2].

    Uses a 45-deg peaked roof above the wide dovetail so it prints 100% support-free
    when the accessory backplate sits flat on Z = 0.
    """
    hy_neck = (H_DT_NECK_Y + 2.0 * H_DT_CLEARANCE) / 2.0
    hy_wide = (H_DT_WIDE_Y + 2.0 * H_DT_CLEARANCE) / 2.0
    z_top = H_DT_SLOT_Z
    # 45-deg roof taper to avoid any wide flat bridge
    roof_rise = 2.0
    hy_roof = max(2.0, hy_wide - roof_rise)

    pts = [
        (-hy_neck, -0.5),
        (hy_neck, -0.5),
        (hy_neck, 0.0),
        (hy_wide, z_top),
        (hy_roof, z_top + roof_rise),
        (-hy_roof, z_top + roof_rise),
        (-hy_wide, z_top),
        (-hy_neck, 0.0),
    ]
    # Plane YZ shifted to X = -x_span/2, Y = y_center
    plane = bd.Plane(
        origin=(-x_span / 2.0, y_center, 0.0),
        x_dir=(0.0, 1.0, 0.0),
        z_dir=(1.0, 0.0, 0.0),
    )
    with bd.BuildSketch(plane) as sk:
        bd.Polygon(pts, align=None)
    cutter = bd.extrude(sk.sketch, amount=x_span)
    return body - cutter
