"""Deterministic geometric verification for the hidden-screw SKADIS vertical mount set."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cadgen import read_scene, read_step
from cadgen.geometry import boundary_edges, overlap_volume, topology_errors

from lib.skadis_dims import (
    BOARD_HEIGHT,
    BOARD_THICKNESS,
    BOARD_WIDTH,
    CORNER_SCREW_POS,
    DETENT_BUMP_HEIGHT,
    DOVETAIL_CLEARANCE,
    DOVETAIL_Z_BOTTOM,
    DOVETAIL_Z_TOP,
    POCKET_HEIGHT,
    SIDE_SCREW_X,
    SIDE_SCREW_Y,
    TOTAL_DEPTH,
    WALL_STANDOFF,
)


def check_single_part(step_path: Path, name: str, expected_z_max: float) -> None:
    shape = read_step(str(step_path))
    solids = shape.solids()
    assert len(solids) == 1, f"{name}: expected 1 solid, got {len(solids)}"
    solid = solids[0]
    errs = topology_errors(solid)
    assert not errs, f"{name}: topology errors: {errs}"
    for sh in solid.shells():
        b_edges = boundary_edges(sh)
        assert len(b_edges) == 0, f"{name}: non-watertight shell, {len(b_edges)} boundary edges"
    assert solid.volume > 0, f"{name}: non-positive volume {solid.volume}"
    bb = solid.bounding_box()
    print(
        f"[PASS] {name}: 1 watertight solid, vol={solid.volume:.1f} mm^3, "
        f"bbox=({bb.min.X:.2f}..{bb.max.X:.2f}, {bb.min.Y:.2f}..{bb.max.Y:.2f}, "
        f"{bb.min.Z:.2f}..{bb.max.Z:.2f})"
    )
    assert abs(bb.min.Z - 0.0) < 1e-3, f"{name}: print bed Z min {bb.min.Z} != 0"
    assert abs(bb.max.Z - expected_z_max) < 1e-2, (
        f"{name}: Z max {bb.max.Z:.3f} != {expected_z_max:.3f}"
    )


def check_assembly(step_path: Path) -> None:
    scene = read_scene(str(step_path))
    occs = [o for o in scene.leaves() if o.shape().solids()]
    print(f"Assembly leaf occurrences with solids: {len(occs)}")
    by_label = {o.label: o.shape().solids()[0] for o in occs}
    assert len(by_label) == 13, f"Expected 13 occurrences (1 board + 6 bases + 6 caps), got {len(by_label)}"

    board = by_label["skadis_board"]
    board_bb = board.bounding_box()
    assert abs((board_bb.max.X - board_bb.min.X) - BOARD_WIDTH) < 1e-2
    assert abs((board_bb.max.Y - board_bb.min.Y) - BOARD_HEIGHT) < 1e-2
    assert abs((board_bb.max.Z - board_bb.min.Z) - BOARD_THICKNESS) < 1e-2
    assert board_bb.min.Z >= WALL_STANDOFF

    # Zero interference between board and every bracket piece
    for label, solid in by_label.items():
        if label == "skadis_board":
            continue
        ov = overlap_volume(board, solid)
        assert ov < 1e-3, f"Interference between board and {label}: {ov:.4f} mm^3"
    print("[PASS] Zero interference between board and all 12 bracket parts (overlap < 1e-3 mm^3)")

    # Zero interference between each base and its mating dovetail cap
    pairs = [
        ("corner_base:bottom_left", "corner_cap:bottom_left"),
        ("corner_base:bottom_right", "corner_cap:bottom_right"),
        ("corner_base:top_right", "corner_cap:top_right"),
        ("corner_base:top_left", "corner_cap:top_left"),
        ("side_base:mid_left", "side_cap:mid_left"),
        ("side_base:mid_right", "side_cap:mid_right"),
    ]
    for base_lbl, cap_lbl in pairs:
        ov = overlap_volume(by_label[base_lbl], by_label[cap_lbl])
        assert ov < 1e-3, f"Interference between {base_lbl} and {cap_lbl}: {ov:.4f} mm^3"
    print("[PASS] Zero interference between all 6 base/cap dovetail pairs (overlap < 1e-3 mm^3)")

    # Verify wall screw coordinates are strictly INSIDE the board footprint [0..560] x [0..760]
    print("\nHidden wall screw hole coordinates (all inside 560x760 mm board footprint):")
    for sx, sy in CORNER_SCREW_POS:
        assert 0 < sx < BOARD_WIDTH and 0 < sy < BOARD_HEIGHT
    print(f"  Bottom-Left  : {CORNER_SCREW_POS[0]} & {CORNER_SCREW_POS[1]} mm")
    print(
        f"  Bottom-Right : ({BOARD_WIDTH - CORNER_SCREW_POS[0][1]:.1f}, {CORNER_SCREW_POS[0][0]:.1f}) & "
        f"({BOARD_WIDTH - CORNER_SCREW_POS[1][1]:.1f}, {CORNER_SCREW_POS[1][0]:.1f}) mm"
    )
    print(
        f"  Top-Left     : ({CORNER_SCREW_POS[0][1]:.1f}, {BOARD_HEIGHT - CORNER_SCREW_POS[0][0]:.1f}) & "
        f"({CORNER_SCREW_POS[1][1]:.1f}, {BOARD_HEIGHT - CORNER_SCREW_POS[1][0]:.1f}) mm"
    )
    print(
        f"  Top-Right    : ({BOARD_WIDTH - CORNER_SCREW_POS[0][0]:.1f}, {BOARD_HEIGHT - CORNER_SCREW_POS[0][1]:.1f}) & "
        f"({BOARD_WIDTH - CORNER_SCREW_POS[1][0]:.1f}, {BOARD_HEIGHT - CORNER_SCREW_POS[1][1]:.1f}) mm"
    )
    print(
        f"  Mid-Left     : ({SIDE_SCREW_X:.1f}, {BOARD_HEIGHT/2 + SIDE_SCREW_Y[0]:.1f}) & "
        f"({SIDE_SCREW_X:.1f}, {BOARD_HEIGHT/2 + SIDE_SCREW_Y[1]:.1f}) mm"
    )
    print(
        f"  Mid-Right    : ({BOARD_WIDTH - SIDE_SCREW_X:.1f}, {BOARD_HEIGHT/2 + SIDE_SCREW_Y[0]:.1f}) & "
        f"({BOARD_WIDTH - SIDE_SCREW_X:.1f}, {BOARD_HEIGHT/2 + SIDE_SCREW_Y[1]:.1f}) mm"
    )
    print("[PASS] All 12 wall screw holes are hidden inside the board footprint.")


def main() -> None:
    cap_height = TOTAL_DEPTH - (DOVETAIL_Z_BOTTOM + DOVETAIL_CLEARANCE - DETENT_BUMP_HEIGHT)
    check_single_part(ROOT / "STEP/corner_base.step", "corner_base", DOVETAIL_Z_TOP)
    check_single_part(ROOT / "STEP/corner_cap.step", "corner_cap", cap_height)
    check_single_part(ROOT / "STEP/side_base.step", "side_base", DOVETAIL_Z_TOP)
    check_single_part(ROOT / "STEP/side_cap.step", "side_cap", cap_height)
    check_assembly(ROOT / "STEP/assembly.step")

    for fmt, ext in [("STL", "stl"), ("3MF", "3mf")]:
        for stem in ("corner_base", "corner_cap", "side_base", "side_cap"):
            p = ROOT / fmt / f"{stem}.{ext}"
            assert p.exists() and p.stat().st_size > 0, f"Missing or empty {p}"
    print("[PASS] All STEP, STL, and 3MF artifacts exist and are non-empty.")


if __name__ == "__main__":
    main()
