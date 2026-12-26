"""Colored multi-part STEP assembly of the reworked split 2-half MOZA QR mount + 4 SKADIS hooks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step

from skadis_h_hook import skadis_h_hook

ROOT = Path(__file__).resolve().parent.parent
ASM_DIR = ROOT / "tmp/moza_asm_parts"


def _load_stl_part(stl_path: Path, label: str, hex_color: str) -> bd.Part:
    shape = bd.Mesher().read(str(stl_path))[0]
    part = bd.Part(shape.wrapped)
    part.label = label
    part.color = srgb(hex_color)
    return part


@step(out="../STEP/moza_qr_split_assembly.step")
def moza_qr_split_assembly():
    plate = _load_stl_part(ASM_DIR / "plate.stl", "moza_qr_backplate", "#3A424D")
    left = _load_stl_part(ASM_DIR / "half_left.stl", "moza_qr_half_left", "#C83E2B")
    right = _load_stl_part(ASM_DIR / "half_right.stl", "moza_qr_half_right", "#E05A47")
    key = _load_stl_part(ASM_DIR / "align_key.stl", "moza_qr_align_key", "#F59E0B")

    hook_src = skadis_h_hook()
    hooks: list[bd.Shape] = []
    for i, (hx, hy) in enumerate([(-20.0, 20.0), (20.0, 20.0), (-20.0, -20.0), (20.0, -20.0)], 1):
        h = hook_src.rotate(bd.Axis.Y, -90.0).moved(bd.Location((hx + 7.1, hy, 0.0)))
        h.label = f"skadis_h_hook:{i}"
        hooks.append(h)

    return bd.Compound(
        children=[plate, left, right, key, *hooks],
        label="moza_qr_split_assembly",
    )


if __name__ == "__main__":
    moza_qr_split_assembly()
