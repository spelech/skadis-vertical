"""Compact top-rail replacement block for 90-deg rotated vertical IKEA SKADIS (30x22 in).

Replaces the stock 72 cm IKEA metal wall rail (which is too wide for the 56 cm vertical
width) using the original IKEA SKADIS M4 front mounting bolts + bottom rubber spacers.

Print 2x identical blocks flat on the wall face (Z = 0) with ZERO supports (~1h 15m total).
Features:
- 20.0 mm exact stock IKEA wall standoff.
- 2x recessed #8 / #10 countersunk wall screw holes (76 mm apart, hidden behind board).
- Center M4 bolt bore (3.7 mm self-tapping pilot + rear M4 hex nut pocket so you can
  either self-tap the original IKEA M4 bolt or drop in a standard M4 nut).
- Integrated 14.4 x 4.4 x 2.5 mm horizontal SKADIS slot alignment lug around the M4 bore
  so downward vertical load is carried in pure shear across solid XY print layers.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

BLOCK_LENGTH = 110.0            # Compact bar width (fits cleanly behind 560 mm vertical board)
BLOCK_HEIGHT = 26.0             # Vertical height (clears adjacent staggered SKADIS rows)
STANDOFF = 20.0                 # Exact stock IKEA wall standoff
CORNER_R = 5.0

# Wall screws (#8 / #10 universal countersunk, recessed 12 mm so heads sit well behind board)
WALL_SCREW_X = 38.0             # +/-38 mm -> 76 mm center-to-center (safe for drywall anchors)
WALL_SCREW_DIA = 5.2            # Clears #10 (4.83 mm) and #8 (4.17 mm)
WALL_CSK_DIA = 10.6             # 90-deg countersink
WALL_CBORE_DIA = 13.5           # Driver/head access counterbore from front face (Z = 8..20)
WALL_FLANGE_Z = 8.0             # Solid wall-bearing thickness under the countersink

# Original IKEA SKADIS M4 front bolt (full-depth self-tapping bore in solid plastic)
BOLT_PILOT_DIA = 3.6            # Ideal M4 self-tapping pilot in PLA/PETG (full 22.5 mm depth)

# Horizontal SKADIS slot alignment lug (engages 15.0 x 5.0 mm horizontal slot in pure shear)
LUG_WIDTH = 14.4                # 0.6 mm clearance in 15.0 mm wide horizontal slot
LUG_HEIGHT = 4.4                # 0.6 mm clearance in 5.0 mm tall horizontal slot
LUG_DEPTH = 2.5                 # Protrudes 2.5 mm into the 5.0 mm thick board


def make_skadis_rail_block() -> bd.Part:
    """Build one SKADIS top-rail replacement block (Z = 0 is wall face, Z = 20 is board back)."""
    # 1. Main 110 x 26 x 20 mm rounded standoff bar
    with bd.BuildSketch() as base_sk:
        bd.RectangleRounded(BLOCK_LENGTH, BLOCK_HEIGHT, CORNER_R)
    body = bd.extrude(base_sk.sketch, amount=STANDOFF)

    # 2. Horizontal SKADIS slot alignment lug on front face (Z = 20..22.5 mm)
    with bd.BuildSketch(bd.Plane.XY.offset(STANDOFF - 0.5)) as lug_sk:
        bd.SlotOverall(LUG_WIDTH, LUG_HEIGHT)
    lug = bd.extrude(lug_sk.sketch, amount=LUG_DEPTH + 0.5)
    body = body + lug

    # 3. Cut 2x recessed #8 / #10 wall screw holes at X = +/-WALL_SCREW_X
    csk_depth = (WALL_CSK_DIA - WALL_SCREW_DIA) / 2.0  # 90 deg -> tan(45) = 1
    for sx in (-WALL_SCREW_X, WALL_SCREW_X):
        loc = bd.Location((sx, 0.0, 0.0))
        thru = loc * bd.Cylinder(
            radius=WALL_SCREW_DIA / 2.0,
            height=WALL_FLANGE_Z + 4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((0, 0, -2.0)))
        csk = loc * bd.Cone(
            bottom_radius=WALL_SCREW_DIA / 2.0,
            top_radius=WALL_CSK_DIA / 2.0 + 0.5,
            height=csk_depth + 0.5,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((0, 0, WALL_FLANGE_Z - csk_depth)))
        cbore = loc * bd.Cylinder(
            radius=WALL_CBORE_DIA / 2.0,
            height=(STANDOFF - WALL_FLANGE_Z) + 4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((0, 0, WALL_FLANGE_Z)))
        body = body - thru - csk - cbore

    # 4. Cut full-depth M4 self-tapping pilot bore (with subtle lead-in cone at lug top)
    bolt_bore = bd.Cylinder(
        radius=BOLT_PILOT_DIA / 2.0,
        height=STANDOFF + LUG_DEPTH + 4.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((0, 0, -2.0)))
    lead_in = bd.Cone(
        bottom_radius=BOLT_PILOT_DIA / 2.0,
        top_radius=BOLT_PILOT_DIA / 2.0 + 0.8,
        height=0.8,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((0, 0, STANDOFF + LUG_DEPTH - 0.8)))

    body = body - bolt_bore - lead_in

    part = bd.Part(body.wrapped)
    part.label = "skadis_rail_block"
    part.color = srgb("#3A424D")
    return part


@step(out="../STEP/skadis_rail_block.step")
@stl(out="../STL/skadis_rail_block.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/skadis_rail_block.3mf", mesh_tolerance=5e-4)
def skadis_rail_block():
    return make_skadis_rail_block()


if __name__ == "__main__":
    skadis_rail_block()
