"""Mated fit-check assembly: moza_qr_mount + imported MozaQR_v4.step + 4x skadis_h_hook.

Shows the MOZA Quick Release (semi-transparent) locked onto the stepped male shaft
of moza_qr_mount so the bore fit, 10-ball locking groove alignment, and 1.5 mm
electrical pin clearance can be inspected directly in the CAD Viewer.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import read_step, srgb, step

from moza_qr_mount import moza_qr_mount
from skadis_h_hook import skadis_h_hook

ROOT = Path(__file__).resolve().parent.parent


@step(out="../STEP/moza_qr_fit_assembly.step")
def moza_qr_fit_assembly():
    mount = moza_qr_mount()
    mount.label = "moza_qr_mount"

    hook_src = skadis_h_hook()
    hooks: list[bd.Shape] = []
    for i, (hx, hy) in enumerate([(-20.0, 20.0), (20.0, 20.0), (-20.0, -20.0), (20.0, -20.0)], 1):
        h = hook_src.rotate(bd.Axis.Y, -90.0).moved(bd.Location((hx + 7.1, hy, 0.0)))
        h.label = f"skadis_h_hook:{i}"
        hooks.append(h)

    # Place imported MozaQR_v4.step (mouth at Y=50 -> Z=18 shoulder, balls at Y=34 -> Z=34 groove)
    qr_raw = read_step(str(ROOT / "STEP/imported/MozaQR_v4.step"))
    qr_solids = qr_raw.solids()
    qr_children: list[bd.Shape] = []
    for idx, sol in enumerate(qr_solids):
        placed = sol.rotate(bd.Axis.X, -90.0).moved(bd.Location((0.0, 0.0, 68.0)))
        part = bd.Part(placed.wrapped)
        if idx == 0:
            part.label = "moza_qr_housing"
            part.color = srgb("#8A95A5", 0.38)
        elif 1 <= idx <= 10:
            part.label = f"moza_qr_ball:{idx}"
            part.color = srgb("#E2E8F0")
        else:
            part.label = f"moza_qr_ring:{idx}"
            part.color = srgb("#F59E0B")
        qr_children.append(part)

    return bd.Compound(
        children=[mount, *hooks, *qr_children],
        label="moza_qr_fit_assembly",
    )


if __name__ == "__main__":
    moza_qr_fit_assembly()
