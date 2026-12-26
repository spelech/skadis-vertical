"""Sculpted curved-arch SteelSeries Arctis Nova 7X headphone hanger for horizontal-slot SKADIS.

Print 1x flat on the backplate (Z = 0) with ZERO supports (+ 2x skadis_h_hook).
Design:
- True curved cylindrical headband arch (R = 85 mm, 76 mm chord span) matches the
  natural curvature of the Arctis Nova 7X outer steel band without creasing the
  elastic ski-goggle strap.
- Matching curved front retaining lip (9 mm tall) follows the full R = 85 mm arch.
- 52 mm usable saddle depth forward of the sleek pill-shaped backplate.
- Sculpted curved gusset rib + generous fillets throughout -> prints 100% support-free.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_hooks import cut_horizontal_dovetail_slot

PLATE_WIDTH = 66.0
PLATE_HEIGHT = 56.0
PLATE_THICKNESS = 10.0
PLATE_CORNER_R = 16.0

# True curved headband arch geometry in XY (extruded straight in +Z -> 0 deg overhang!)
ARCH_RADIUS = 85.0              # Inner/top arch radius matching Arctis Nova 7X headband curve
ARCH_HALF_ANGLE_DEG = 26.0      # ~75 mm total span across the headband apex
ARCH_THICKNESS = 9.0            # Radial thickness of the curved saddle
SADDLE_DEPTH = 52.0             # Usable depth for the 35-43 mm Nova 7X band + elastic strap
LIP_HEIGHT = 9.0                # Curved front retaining lip height
LIP_THICKNESS = 6.0             # Front lip Z thickness
APEX_Y = 18.0                   # Top apex of the curved headband saddle


def _curved_arc_band(r_outer: float, r_inner: float, half_deg: float, cy: float) -> bd.Face:
    """Create a smooth circular arch band centered at (0, cy) symmetric about +Y."""
    n = 24
    angles = [
        math.radians(90.0 + half_deg - (2.0 * half_deg * i / n))
        for i in range(n + 1)
    ]
    outer_pts = [(r_outer * math.cos(a), cy + r_outer * math.sin(a)) for a in angles]
    inner_pts = [(r_inner * math.cos(a), cy + r_inner * math.sin(a)) for a in reversed(angles)]
    with bd.BuildSketch() as sk:
        bd.Polygon(outer_pts + inner_pts, align=None)
        bd.fillet(sk.vertices(), 2.0)
    return sk.sketch.faces()[0]


def make_arctis_nova_hanger() -> bd.Part:
    """Build the curved-arch SteelSeries Arctis Nova 7X SKADIS hanger (Z = 0 is backplate)."""
    cy = APEX_Y - ARCH_RADIUS  # Center of curvature below the arch

    # 1. Sleek pill-shaped backplate (Z = 0..PLATE_THICKNESS)
    with bd.BuildSketch() as plate_sk:
        bd.RectangleRounded(PLATE_WIDTH, PLATE_HEIGHT, PLATE_CORNER_R)
    body = bd.extrude(plate_sk.sketch, amount=PLATE_THICKNESS)

    # 2. True curved headband arch extruded straight in +Z (Z = PLATE_THICKNESS..Z_end)
    z_saddle_end = PLATE_THICKNESS + SADDLE_DEPTH
    arch_face = _curved_arc_band(ARCH_RADIUS, ARCH_RADIUS - ARCH_THICKNESS, ARCH_HALF_ANGLE_DEG, cy)
    saddle = bd.extrude(
        arch_face.moved(bd.Location((0, 0, PLATE_THICKNESS - 1.0))),
        amount=SADDLE_DEPTH + 1.0,
    )
    body = body + saddle

    # 3. Matching curved front retaining lip following the exact same R = 85 mm arch
    lip_face = _curved_arc_band(
        ARCH_RADIUS + LIP_HEIGHT,
        ARCH_RADIUS - ARCH_THICKNESS,
        ARCH_HALF_ANGLE_DEG,
        cy,
    )
    lip = bd.extrude(
        lip_face.moved(bd.Location((0, 0, z_saddle_end - LIP_THICKNESS))),
        amount=LIP_THICKNESS,
    )
    body = body + lip

    # 4. Sculpted curved gusset spine under the arch apex (45 deg self-supporting)
    z0 = PLATE_THICKNESS - 1.0
    y_arch_bot = APEX_Y - ARCH_THICKNESS
    gusset_pts = [
        (z0, -24.0),
        (z0, y_arch_bot + 2.0),
        (PLATE_THICKNESS + 36.0, y_arch_bot + 2.0),
        (PLATE_THICKNESS + 36.0, y_arch_bot - 1.0),
        (PLATE_THICKNESS + 16.0, -8.0),
        (PLATE_THICKNESS, -24.0),
    ]
    yz_plane = bd.Plane(
        origin=(0.0, 0.0, 0.0),
        x_dir=(0.0, 0.0, 1.0),
        z_dir=(-1.0, 0.0, 0.0),
    )
    with bd.BuildSketch(yz_plane) as gus_sk:
        bd.Polygon(gusset_pts, align=None)
    gusset = bd.extrude(gus_sk.sketch, amount=6.0, both=True)
    body = body + gusset

    # 5. Smooth front face chamfer on the curved retaining lip
    front_edges = body.edges().filter_by(
        lambda e: abs(e.bounding_box().min.Z - z_saddle_end) < 1e-3
        and abs(e.bounding_box().max.Z - z_saddle_end) < 1e-3
    )
    body = bd.chamfer(front_edges, 1.5)

    # 6. Horizontal 60-deg dovetail channel at Y = +8 mm (2x skadis_h_hook at X = +/-20 mm)
    body = cut_horizontal_dovetail_slot(body, y_center=8.0, x_span=PLATE_WIDTH + 4.0)

    part = bd.Part(body.wrapped)
    part.label = "arctis_nova_hanger"
    part.color = srgb("#3E4C5E")
    return part


@step(out="../STEP/arctis_nova_hanger.step")
@stl(out="../STL/arctis_nova_hanger.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/arctis_nova_hanger.3mf", mesh_tolerance=5e-4)
def arctis_nova_hanger():
    return make_arctis_nova_hanger()


if __name__ == "__main__":
    arctis_nova_hanger()
