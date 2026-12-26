"""Arrange the requested SKADIS vertical setup onto TWO 250x210 mm MK3.5S build plates.

Plate 1 (skadis_plate1_wall_bases_hooks_arctis.3mf/.stl) — 0 supports (19 parts):
  - 4x corner_base, 2x side_base, 2x side_cap, 10x skadis_h_hook, 1x arctis_hanger_adapted

Plate 2 (skadis_plate2_caps_moza_xbox.3mf/.stl) — auto organic supports (6 parts):
  - 4x corner_cap (2 nested pairs), 1x moza_qr_adapted, 1x xbox_elite_adapted
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import trimesh

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "plates"
OUT_DIR.mkdir(exist_ok=True)

BED_X, BED_Y = 250.0, 210.0


def load_zeroed(path: str | Path, rot_z_deg: float = 0.0) -> trimesh.Trimesh:
    m = trimesh.load(str(path), force="mesh")
    if rot_z_deg:
        m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(rot_z_deg), [0, 0, 1]))
    b = m.bounds
    m.apply_translation([-b[0][0], -b[0][1], -b[0][2]])
    return m


def place(m: trimesh.Trimesh, x: float, y: float, name: str) -> tuple[str, trimesh.Trimesh]:
    c = m.copy()
    c.apply_translation([x, y, 0.0])
    return name, c


def save_plate(items: list[tuple[str, trimesh.Trimesh]], stem: str) -> None:
    scene = trimesh.Scene()
    fig, ax = plt.subplots(figsize=(8, 6.7))
    ax.add_patch(plt.Rectangle((0, 0), BED_X, BED_Y, fill=False, edgecolor="#111", lw=2))

    for idx, (name, m) in enumerate(items):
        b = m.bounds
        assert b[0][0] >= 2.0 and b[1][0] <= BED_X - 2.0, f"{stem}/{name} X out of bed: {b[:,0]}"
        assert b[0][1] >= 2.0 and b[1][1] <= BED_Y - 2.0, f"{stem}/{name} Y out of bed: {b[:,1]}"
        assert abs(b[0][2]) < 0.05, f"{stem}/{name} not on Z=0: {b[0][2]}"
        scene.add_geometry(m, node_name=f"{name}_{idx}")

        v = m.vertices[::max(1, len(m.vertices) // 2500)]
        ax.scatter(v[:, 0], v[:, 1], s=0.5, alpha=0.6)
        cx, cy = 0.5 * (b[0][0] + b[1][0]), 0.5 * (b[0][1] + b[1][1])
        ax.text(cx, cy, name, fontsize=6, ha="center", va="center", color="#111")

    ax.set_xlim(-5, BED_X + 5)
    ax.set_ylim(-5, BED_Y + 5)
    ax.set_aspect("equal")
    ax.set_title(f"{stem} ({len(items)} parts on {int(BED_X)}x{int(BED_Y)} mm MK3.5S bed)")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(ROOT / "tmp" / f"{stem}_layout.png", dpi=130)
    plt.close()

    out_3mf = OUT_DIR / f"{stem}.3mf"
    out_stl = OUT_DIR / f"{stem}.stl"
    scene.export(str(out_3mf))
    trimesh.util.concatenate([m for _, m in items]).export(str(out_stl))
    print(f"[PASS] Saved {out_3mf} & {out_stl} ({len(items)} parts)")


def build_plate1() -> None:
    """Plate 1: 4x corner_base, 2x side_base, 2x side_cap, 10x hooks, 1x arctis (19 parts, 0 supports)."""
    cb = load_zeroed(ROOT / "STL/corner_base.stl", 0)
    sb = load_zeroed(ROOT / "STL/side_base.stl", 0)
    sc = load_zeroed(ROOT / "STL/side_cap.stl", 0)
    hk = load_zeroed(ROOT / "STL/skadis_h_hook.stl", 0)
    arc = load_zeroed(ROOT / "STL/arctis_hanger_adapted.stl", 0)

    items: list[tuple[str, trimesh.Trimesh]] = [
        # 2x2 grid of 4x corner_base: X=[6..156], Y=[6..156]
        place(cb, 6.0, 6.0, "c_base1"),
        place(cb, 84.0, 6.0, "c_base2"),
        place(cb, 6.0, 84.0, "c_base3"),
        place(cb, 84.0, 84.0, "c_base4"),
        # 2x side_base: X=[162..246], Y=[6..70]
        place(sb, 162.0, 6.0, "s_base1"),
        place(sb, 206.0, 6.0, "s_base2"),
        # 2x side_cap: X=[162..208], Y=[76..140]
        place(sc, 162.0, 76.0, "s_cap1"),
        place(sc, 188.0, 76.0, "s_cap2"),
        # 1x arctis_hanger_adapted (63 x 21 mm): top-right at X=[162..225], Y=[164..185]
        place(arc, 162.0, 164.0, "arctis"),
    ]
    # 10x skadis_h_hook (8 needed + 2 spares) in 2 rows of 5 at top-left (X=[8..98], Y=[164..202])
    for r in range(2):
        for c in range(5):
            items.append(place(hk, 8.0 + c * 20.0, 164.0 + r * 20.0, f"hk{r*5+c+1}"))

    save_plate(items, "skadis_plate1_wall_bases_hooks_arctis")


def build_plate2() -> None:
    """Plate 2: 4x corner_cap (2 nested pairs), 1x moza_qr_adapted, 1x xbox_elite_adapted (6 parts)."""
    cc0 = load_zeroed(ROOT / "STL/corner_cap.stl", 0)
    cc180 = load_zeroed(ROOT / "STL/corner_cap.stl", 180)
    mq = load_zeroed(ROOT / "STL/moza_qr_adapted.stl", 0)
    xb = load_zeroed(ROOT / "STL/xbox_elite_adapted.stl", 0)

    items: list[tuple[str, trimesh.Trimesh]] = [
        # Bottom-left: 1x xbox_elite_adapted (124.5 x 71.7 mm) at X=[6..130.5], Y=[6..77.7]
        place(xb, 6.0, 6.0, "xbox_elite"),
        # Bottom-right: 1x moza_qr_adapted (86 x 86 mm) at X=[148..234], Y=[6..92]
        place(mq, 148.0, 6.0, "moza_qr"),
        # Top row (Y=[104..200]): 4x corner_cap in 2 cleanly nested 0/180 pairs (28 mm X/Y offset = 8 mm gap!)
        place(cc0, 8.0, 128.0, "c_cap1"),
        place(cc180, 36.0, 102.0, "c_cap2"),
        place(cc0, 126.0, 128.0, "c_cap3"),
        place(cc180, 154.0, 102.0, "c_cap4"),
    ]
    save_plate(items, "skadis_plate2_caps_moza_xbox")


if __name__ == "__main__":
    build_plate1()
    build_plate2()
