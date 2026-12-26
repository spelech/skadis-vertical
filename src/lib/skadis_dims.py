"""Shared dimensions for heavy-duty hidden-screw IKEA SKADIS vertical wall mounts.

Designed for IKEA SKADIS 76x56 cm (30x22 in) rotated 90 degrees vertical
(560 mm wide x 760 mm tall) to hold heavy loads (MOZA steering wheels + controllers).

All dimensions are in millimeters (mm).
Design highlights:
- Wall-mounting flanges and #8 countersunk screws are 100% hidden behind the board.
- 2-piece sliding 60-deg dovetail lock (Base + Front Cap) at all 6 mount points:
  all 4 printable parts sit flat on the build plate with ZERO supports.
- 12x #8 wall screws total (2 per bracket, spaced ~40 mm apart for drywall anchors).
"""

import math

# IKEA SKADIS 76x56 cm (30x22 in) rotated 90 degrees to vertical (22 in wide x 30 in tall)
BOARD_WIDTH = 560.0
BOARD_HEIGHT = 760.0
BOARD_THICKNESS = 5.0
BOARD_CORNER_RADIUS = 9.0

# Rotated SKADIS slot geometry (horizontal 15x5 mm slots on 40 mm staggered grid)
SLOT_WIDTH = 15.0
SLOT_HEIGHT = 5.0
SLOT_PITCH_X = 40.0
SLOT_PITCH_Y = 40.0
SLOT_ROW_OFFSET_X = 20.0
SLOT_ROW_OFFSET_Y = 20.0
SLOT_MARGIN_X = 20.0
SLOT_MARGIN_Y = 20.0

# Wall standoff and board pocket
WALL_STANDOFF = 20.0           # Stock IKEA clearance behind board
BOARD_CLEARANCE = 0.4          # Total Z clearance (0.2 mm per face)
POCKET_HEIGHT = BOARD_THICKNESS + BOARD_CLEARANCE  # 5.4 mm
POCKET_OVERLAP = 10.0          # Front/rear overlap onto board edge (clears slots by >= 2.5 mm)
POCKET_CORNER_RADIUS = 8.0     # < 9.0 mm board corner radius so straight edges seat flush

# Heavy-duty structural bezel & lip
OUTER_WALL = 10.0              # Clean uniform 10 mm outer bezel (no protruding ears)
FRONT_LIP_THICKNESS = 4.5      # Rigid 4.5 mm front retaining lip
TOTAL_DEPTH = WALL_STANDOFF + POCKET_HEIGHT + FRONT_LIP_THICKNESS  # 29.9 mm

# 60-degree sliding dovetail interlock (30 deg from vertical -> 100% support-free!)
DOVETAIL_NECK_WIDTH = 10.0     # Base slot neck width at Z = 20.0..25.4
DOVETAIL_DEPTH = 7.0           # Dovetail flare height (Z = 13.0..20.0 in base)
DOVETAIL_ANGLE_DEG = 30.0      # Angle from vertical (60 deg overhang)
DOVETAIL_BASE_WIDTH = DOVETAIL_NECK_WIDTH + 2.0 * DOVETAIL_DEPTH * math.tan(
    math.radians(DOVETAIL_ANGLE_DEG)
)  # ~18.08 mm
DOVETAIL_CLEARANCE = 0.20      # Per-side slide clearance for smooth FDM fit
DOVETAIL_Z_BOTTOM = WALL_STANDOFF - DOVETAIL_DEPTH  # 13.0 mm
DOVETAIL_Z_TOP = WALL_STANDOFF + POCKET_HEIGHT      # 25.4 mm

# Corner bracket geometry (4x identical bases + 4x identical caps)
CORNER_ARM_LENGTH = 62.0       # Arm length along X and Y from theoretical sharp corner
CORNER_OUTER_RADIUS = 8.0      # Sleek rounded outer corner
CORNER_FLANGE_INSET = 32.0     # Interior hidden wall flange width (X/Y extent behind board)
CORNER_SCREW_POS = ((18.0, 46.0), (46.0, 18.0))  # 39.6 mm apart, hidden behind board

# Mid-side bracket geometry (2x identical bases + 2x identical caps)
SIDE_BRACKET_LENGTH = 64.0     # Length along the 760 mm vertical board edge
SIDE_FLANGE_INSET = 30.0       # Interior hidden wall flange depth (+X behind board)
SIDE_SCREW_X = 19.0            # Screw X center (9 mm clear of the X=10 standoff wall)
SIDE_SCREW_Y = (-20.0, 20.0)   # 40.0 mm vertical spacing (safe for drywall anchors)

# Hidden interior wall-mounting flange & universal #8 / #10 (M5) countersunk screws
FLANGE_THICKNESS = 8.0         # Leaves 12.0 mm air gap behind board (Z=8..20 mm) for hooks
SCREW_CLEARANCE_DIA = 5.2      # Clears #10 (4.83 mm), M5 (5.0 mm), and #8 (4.17 mm) shanks
SCREW_CSK_DIA = 10.6           # 90-deg countersink for #10 (~10 mm) and #8 (~8.5 mm) heads
SCREW_CSK_ANGLE = 90.0
RIB_THICKNESS = 4.0            # Stiffening gusset ribs inside the hidden flange

# Integrated tool-free snap-fit detent on the dovetail floor/tongue
DETENT_BUMP_HEIGHT = 0.65      # Protrudes 0.45 mm below base floor (0.20 mm Z clearance)
DETENT_RECESS_DEPTH = 0.85     # Matching pocket in base dovetail floor (0.20 mm bottom clearance)
DETENT_LENGTH = 3.2            # Length along slide axis (with 25 deg entry / 45 deg lock ramps)
DETENT_WIDTH = 7.0             # Width across dovetail tongue
DETENT_RECESS_CLEARANCE = 0.35 # Per-side clearance around seated detent bump

# Edge finishing
EDGE_CHAMFER = 1.0
