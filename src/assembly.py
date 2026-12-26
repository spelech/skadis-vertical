"""Full wall-mount assembly for a 30x22 in (560x760 mm) vertical IKEA SKADIS board.

Places:
- 1x reference SKADIS board at Z = WALL_STANDOFF + BOARD_CLEARANCE/2
- 4x identical corner bases + 4x sliding dovetail corner caps (BL, BR, TR, TL)
- 2x identical mid-side bases + 2x sliding dovetail mid-side caps (Mid-Left, Mid-Right)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import step

from corner_base import corner_base
from corner_cap import corner_cap
from lib.skadis_dims import (
    BOARD_CLEARANCE,
    BOARD_HEIGHT,
    BOARD_WIDTH,
    TOTAL_DEPTH,
    WALL_STANDOFF,
)
from side_base import side_base
from side_cap import side_cap
from skadis_board import skadis_board


def _place(shape: bd.Shape, loc: bd.Location, label: str) -> bd.Shape:
    placed = loc * shape
    placed.label = label
    return placed


@step(out="../STEP/assembly.step")
def assembly():
    board_src = skadis_board()
    c_base_src = corner_base()
    c_cap_print = corner_cap()
    s_base_src = side_base()
    s_cap_print = side_cap()

    # Caps are exported print-ready (front face on Z=0); flip back to installed frame
    unflip = bd.Location((0.0, 0.0, TOTAL_DEPTH), (180.0, 0.0, 0.0))

    board_z = WALL_STANDOFF + BOARD_CLEARANCE / 2.0
    board = _place(board_src, bd.Location((0.0, 0.0, board_z)), "skadis_board")

    children: list[bd.Shape] = [board]

    # 4x corners (BL, BR, TR, TL)
    corner_specs = [
        ("bottom_left", (0.0, 0.0, 0.0), 0.0),
        ("bottom_right", (BOARD_WIDTH, 0.0, 0.0), 90.0),
        ("top_right", (BOARD_WIDTH, BOARD_HEIGHT, 0.0), 180.0),
        ("top_left", (0.0, BOARD_HEIGHT, 0.0), 270.0),
    ]
    for name, pos, rot_z in corner_specs:
        loc = bd.Location(pos, (0.0, 0.0, rot_z))
        children.append(_place(c_base_src, loc, f"corner_base:{name}"))
        children.append(_place(c_cap_print, loc * unflip, f"corner_cap:{name}"))

    # 2x mid-sides (Mid-Left, Mid-Right)
    mid_y = BOARD_HEIGHT / 2.0
    side_specs = [
        ("mid_left", (0.0, mid_y, 0.0), 0.0),
        ("mid_right", (BOARD_WIDTH, mid_y, 0.0), 180.0),
    ]
    for name, pos, rot_z in side_specs:
        loc = bd.Location(pos, (0.0, 0.0, rot_z))
        children.append(_place(s_base_src, loc, f"side_base:{name}"))
        children.append(_place(s_cap_print, loc * unflip, f"side_cap:{name}"))

    return bd.Compound(
        children=children,
        label="skadis_vertical_wall_mount_assembly",
    )


if __name__ == "__main__":
    assembly()
