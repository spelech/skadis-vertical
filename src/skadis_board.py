"""Reference IKEA SKADIS 76x56 cm (30x22 in) pegboard rotated 90 degrees vertical.

Used in the full wall-mount assembly for clearance and visual verification.
Board sits in X in [0, 560], Y in [0, 760], Z in [0, 5].
Slots are rotated 90 degrees (15 mm wide x 5 mm tall, staggered 40 mm pitch).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.skadis_dims import (
    BOARD_CORNER_RADIUS,
    BOARD_HEIGHT,
    BOARD_THICKNESS,
    BOARD_WIDTH,
    SLOT_HEIGHT,
    SLOT_MARGIN_X,
    SLOT_MARGIN_Y,
    SLOT_PITCH_X,
    SLOT_PITCH_Y,
    SLOT_ROW_OFFSET_X,
    SLOT_ROW_OFFSET_Y,
    SLOT_WIDTH,
)


def make_skadis_board() -> bd.Part:
    """Build the rotated 560x760x5 mm SKADIS reference board with perimeter & grid slots."""
    slot_centers: list[tuple[float, float]] = []
    row_idx = 0
    y = SLOT_MARGIN_Y
    while y <= BOARD_HEIGHT - SLOT_MARGIN_Y + 1e-6:
        x_start = SLOT_MARGIN_X + (SLOT_ROW_OFFSET_X if row_idx % 2 == 1 else 0.0)
        x = x_start
        while x <= BOARD_WIDTH - SLOT_MARGIN_X + 1e-6:
            slot_centers.append((x, y))
            x += SLOT_PITCH_X
        y += SLOT_ROW_OFFSET_Y
        row_idx += 1

    with bd.BuildSketch() as sk:
        with bd.Locations([(BOARD_WIDTH / 2.0, BOARD_HEIGHT / 2.0)]):
            bd.RectangleRounded(BOARD_WIDTH, BOARD_HEIGHT, BOARD_CORNER_RADIUS)
        with bd.Locations(slot_centers):
            bd.SlotOverall(SLOT_WIDTH, SLOT_HEIGHT, mode=bd.Mode.SUBTRACT)

    solid = bd.extrude(sk.sketch, amount=BOARD_THICKNESS)
    part = bd.Part(solid.wrapped)
    part.label = "skadis_board_30x22_vertical"
    part.color = srgb("#F0EDE6")
    return part


@step(out="../STEP/skadis_board.step")
def skadis_board():
    return make_skadis_board()


if __name__ == "__main__":
    skadis_board()
