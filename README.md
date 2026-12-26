# skadis-vertical

A parametric, 100% support-free 3D-printable mounting ecosystem for **90°-rotated (vertical) IKEA SKÅDIS pegboards** (e.g., 76 × 56 cm mounted 56 cm wide × 76 cm tall), where the pegboard slots run **horizontally** (`15 × 5 mm` on a `40 mm` staggered grid).

Built with [build123d](https://build123d.readthedocs.io/) and [cadgen](https://github.com/earthtojake/text-to-cad).

---

## The Horizontal-SKÅDIS Dovetail Standard

Standard IKEA SKÅDIS hooks assume vertical slots (`5 × 15 mm`). Rotating a SKÅDIS board 90° breaks every off-the-shelf hook. This system solves that with a single universal interface:

1. **Universal Side-Printed Hook ([`src/skadis_h_hook.py`](src/skadis_h_hook.py))**
   - Prints flat on its side (`Z = 0..14.2 mm`) with **continuous XY perimeters** around both the rear SKÅDIS L-hook and the front `60°` dovetail rail — maximum shear/bending strength, zero supports.
   - Fits `15.0 × 5.0 mm` horizontal SKÅDIS slots (`14.2 × 4.4 mm` neck, `5.4 mm` board gap, `6.5 mm` locking drop).
2. **Standard Horizontal Dovetail Backplate ([`src/lib/skadis_hooks.py`](src/lib/skadis_hooks.py))**
   - Any accessory cuts a `60°` horizontal dovetail channel on its flat back face (`Z = 0`) using `cut_horizontal_dovetail_slot(body, y_center, x_span)`.
   - Slide 2–4 `skadis_h_hook`s sideways into the channel, align them to any `40 mm` slot positions, and hang the accessory. Once seated in the board's `15 mm` slot walls, sideways motion is locked.

---

## Included Parts

### Core System & Wall Mounting
| Part | Source | Notes |
| --- | --- | --- |
| **Universal Horizontal SKÅDIS Hook** | [`src/skadis_h_hook.py`](src/skadis_h_hook.py) | Side-printed (`14.2 mm` wide), fits all dovetail accessories below. |
| **Top-Rail Replacement Wall Blocks** | [`src/skadis_rail_block.py`](src/skadis_rail_block.py) | Compact self-tapping wall standoff blocks (`20 mm` standoff) reusing stock IKEA M4 front bolts + bottom rubber spacers. |
| **Hidden-Screw Edge-Clamp Mounts** | [`src/corner_base.py`](src/corner_base.py), [`src/corner_cap.py`](src/corner_cap.py), [`src/side_base.py`](src/side_base.py), [`src/side_cap.py`](src/side_cap.py) | Heavy-duty 2-piece dovetail corner & mid-side edge clamps with hidden `#8/#10` wall screws. |

### Desk, Keyboard & Storage Accessories
| Part | Source | Notes |
| --- | --- | --- |
| **Logitech MX Mechanical Keyboard Hook** | [`src/mx_mechanical_hook.py`](src/mx_mechanical_hook.py) | Single-piece side-printed `20°` downward-angled display hook (`52 mm` arm + `10.5 mm` front lip matched to the `10 mm` front edge / `132 mm` depth) so the keyboard leans back cleanly and shows the full keycap layout without blocking bottom-row keys. Print 2–3×. |
| **Modular Slide-Off Storage Bins (Small / Medium / Wide)** | [`src/skadis_bin.py`](src/skadis_bin.py) | 2-piece tool-free interlocking system: upright-printed bin (`80×65×60`, `120×80×80`, `160×90×90 mm`) slides vertically onto a flat-printed horizontal-dovetail rail (`skadis_h_hook` compatible). Lift bins straight off the board to carry to your workbench! |

### Sim-Racing, Gaming & Audio Mounts
| Part | Source | Notes |
| --- | --- | --- |
| **MOZA Quick Release Split Wall Mount** | [`src/moza_qr_split.py`](src/moza_qr_split.py), [`src/moza_qr_split_assembly.py`](src/moza_qr_split_assembly.py) | Longitudinal-print 2-half MOZA QR hub (6+4 asymmetric ball dimples) bolted to a 4-hook horizontal-dovetail backplate via 4× M3 screws + rectangular alignment key. |
| **SteelSeries Arctis Nova 7X Hanger** | [`src/adapt_imported_mounts.py`](src/adapt_imported_mounts.py) | Adapted curved headset saddle fused to a flush horizontal-dovetail backplate (2 hooks). |
| **Xbox Elite Series 2 Holder** | [`src/adapt_imported_mounts.py`](src/adapt_imported_mounts.py) | Sculpted cradle rotated upright (`8,365 mm²` flat bed contact) with horizontal-dovetail backplate (2 hooks). |
| **Google Stadia Controller Holder** | [`src/adapt_imported_mounts.py`](src/adapt_imported_mounts.py) | Adapted screwless cradle with horizontal-dovetail backplate (2 hooks). |

---

## Building Models

Every script under `src/` is standalone and exports `STEP/`, `STL/`, and `3MF/` outputs automatically via `cadgen` and [`uv`](https://docs.astral.sh/uv/):

```bash
# Universal horizontal SKADIS hook
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/skadis_h_hook.py

# Logitech MX Mechanical angled hooks
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/mx_mechanical_hook.py

# Modular storage bins (Small, Medium, Wide + matching rails)
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/skadis_bin.py

# MOZA QR split mount + colored assembly STEP
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/moza_qr_split_assembly.py
```

---

## Designing Your Own Accessory

Import `cut_horizontal_dovetail_slot` from `src/lib/skadis_hooks.py` to make any flat-backed model compatible with `skadis_h_hook`:

```python
from cadgen import build123d as bd
from lib.skadis_hooks import cut_horizontal_dovetail_slot

# Start with a backplate resting flat on Z = 0 (at least 9 mm thick)
plate = bd.Box(80, 24, 10, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
plate = cut_horizontal_dovetail_slot(plate, y_center=0.0, x_span=82.0)
```

---

## Recommended Print Settings

- **Material:** PLA or PETG
- **Layer Height:** `0.20 mm` (SPEED / Structural)
- **Perimeters / Walls:** `3` (use `4` for heavy loads like steering wheels)
- **Infill:** `20%` Cubic or Gyroid
- **Supports:** **None** — all parts are pre-oriented support-free.
