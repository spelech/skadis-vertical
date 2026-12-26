"""Heavy-duty MOZA Quick Release wall mount for 90-deg rotated horizontal-slot SKADIS.

Print 2x mounts flat on the backplate (Z = 0) with ZERO supports (+ 4x skadis_h_hook each).

Key dimensions derived directly from STEP/imported/MozaQR_v4.step:
- Female QR bore diameter = 45.50 mm -> male shaft OD = 45.10 mm (0.40 mm clearance)
- Female QR depth to electrical pins = 26.50 mm -> male shaft length = 25.00 mm (clears pins)
- 10x 8.00 mm locking balls at 16.00 mm from mouth -> 360-deg toroidal groove at 16.00 mm
- 4x horizontal-slot SKADIS hooks on exact 40 x 40 mm staggered grid (Y = +/-20, X = +/-20)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step, stl, threemf

from lib.skadis_hooks import cut_horizontal_dovetail_slot

# Backplate (holds 4x hooks on 40 x 40 mm SKADIS grid)
PLATE_WIDTH = 86.0
PLATE_HEIGHT = 86.0
PLATE_THICKNESS = 12.0
PLATE_CORNER_R = 12.0

# MOZA QR stepped male shaft (matched directly to STEP/imported/MozaQR_v4.step)
COLLAR_DIA = 56.0
COLLAR_HEIGHT = 6.0
PILOT_DIA = 45.10               # 0.40 mm clearance inside 45.50 mm QR mouth (Y=50..38)
PILOT_LENGTH = 11.60            # 0.40 mm axial clearance before 40.00 mm step at 12.00 mm
FRONT_DIA = 39.60               # 0.40 mm clearance inside 40.00 mm inner ring (Y=38..31.5)
SHAFT_LENGTH = 25.00            # 1.50 mm short of 26.50 mm floor to clear wheel electrical pins
GROOVE_DIST_FROM_SHOULDER = 16.00  # Matches 8.00 mm ball plane (Y=50-34 = 16.00 mm)
GROOVE_RADIUS = 4.25            # Fits 4.00 mm ball radius with 0.25 mm clearance
GROOVE_DEPTH = 2.20             # Radial depth into 39.60 mm front shaft (35.20 mm solid core)
TIP_CHAMFER = 2.0


def make_moza_qr_mount() -> bd.Part:
    """Build one heavy-duty MOZA Quick Release SKADIS mount (Z = 0 is backplate)."""
    # 1. Rounded rectangular backplate
    with bd.BuildSketch() as plate_sk:
        bd.RectangleRounded(PLATE_WIDTH, PLATE_HEIGHT, PLATE_CORNER_R)
    body = bd.extrude(plate_sk.sketch, amount=PLATE_THICKNESS)

    # 2. Reinforced base collar + stepped male MOZA QR shaft (45.10 mm pilot -> 39.60 mm front)
    z0 = PLATE_THICKNESS
    z_shoulder = z0 + COLLAR_HEIGHT
    z_step = z_shoulder + PILOT_LENGTH
    z_tip = z_shoulder + SHAFT_LENGTH
    r_collar = COLLAR_DIA / 2.0
    r_pilot = PILOT_DIA / 2.0
    r_front = FRONT_DIA / 2.0

    collar = bd.Cylinder(
        radius=r_collar,
        height=COLLAR_HEIGHT + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((0, 0, z0 - 1.0)))

    pilot = bd.Cylinder(
        radius=r_pilot,
        height=PILOT_LENGTH + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((0, 0, z_shoulder - 1.0)))

    front = bd.Cylinder(
        radius=r_front,
        height=(SHAFT_LENGTH - PILOT_LENGTH) + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((0, 0, z_step - 1.0)))

    body = body + collar + pilot + front

    # 3. Cut 360-degree ball-bearing locking groove at 16.00 mm from collar shoulder
    z_groove = z_shoulder + GROOVE_DIST_FROM_SHOULDER
    r_groove_center = r_front - GROOVE_DEPTH + GROOVE_RADIUS
    with bd.BuildSketch(bd.Plane.XZ) as groove_sk:
        with bd.Locations([(r_groove_center, z_groove)]):
            bd.Circle(GROOVE_RADIUS)
    groove_torus = bd.revolve(groove_sk.sketch, axis=bd.Axis.Z, revolution_arc=360.0)
    body = body - groove_torus

    # 4. Lead-in chamfer at tip + strengthening fillet at collar-to-plate transition
    tip_edges = body.edges().filter_by(
        lambda e: abs(e.bounding_box().min.Z - z_tip) < 1e-3
        and abs(e.bounding_box().max.Z - z_tip) < 1e-3
    )
    body = bd.chamfer(tip_edges, TIP_CHAMFER)

    collar_base_edges = body.edges().filter_by(
        lambda e: abs(e.bounding_box().min.Z - z0) < 1e-3
        and abs(e.bounding_box().max.Z - z0) < 1e-3
        and e.bounding_box().size.X < COLLAR_DIA + 2.0
    )
    body = bd.fillet(collar_base_edges, 3.0)

    # 5. Cut 2 horizontal 60-deg dovetail channels at Y = +20 and Y = -20 mm
    # (Each channel takes 2x skadis_h_hook spaced 40 mm apart at X = +/-20 mm)
    for y_row in (-20.0, 20.0):
        body = cut_horizontal_dovetail_slot(body, y_center=y_row, x_span=PLATE_WIDTH + 4.0)

    part = bd.Part(body.wrapped)
    part.label = "moza_qr_mount"
    part.color = srgb("#C83E2B")
    return part


@step(out="../STEP/moza_qr_mount.step")
@stl(out="../STL/moza_qr_mount.stl", mesh_tolerance=5e-4)
@threemf(out="../3MF/moza_qr_mount.3mf", mesh_tolerance=5e-4)
def moza_qr_mount():
    return make_moza_qr_mount()


if __name__ == "__main__":
    moza_qr_mount()
