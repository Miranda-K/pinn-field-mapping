"""Generate the laser-cut files for the Hall sensor bench-test jig.

A flat plate that holds the MLX90393 breakout at a fixed spot, with rows of
keyed holes at known distances along +X and +Y from the chip. A magnet carrier
plugs into any hole, so every reading is taken at a known (x, y, z) relative to
the chip. Comparing those readings to the dipole formula checks the sensor, its
axes and its scale before the coil rig is built.

Outputs (next to this script):
  test-jig-cut-sheet.dxf         all parts on one sheet, cut lines kerf-compensated
  test-jig-cut-sheet-nokerf.dxf  same sheet at nominal size
  test-jig-cut-sheet.pdf/.svg/.png  preview rendered from the DXF
  test-jig-assembly.pdf/.png     side section with the chip and magnet heights
  test-jig-positions.csv         magnet-centre position relative to the chip for
                                 every hole and carrier (feed this to the fit)

Run:  pip install ezdxf matplotlib shapely
      python hardware/laser-cut/make_test_jig_dxf.py

Reuses the drawing helpers and conventions of make_rig_dxf.py (mm, 3 mm acrylic,
CUT / SCORE / ENGRAVE layers, D-holes Ø6 keyed toward -Y).
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import ezdxf
from shapely.geometry import box
from shapely import affinity

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_rig_dxf as rig  # noqa: E402
from make_rig_dxf import (  # noqa: E402
    Part, rrect, hole, disc, dshape, text, line, arrow, emit,
    T, KERF, HOLE_D, D_FLAT, PEG_D,
)

OUT = Path(__file__).resolve().parent

# ---------------------------------------------------------------- parameters
# MAGNET: ASSUMED 6 mm diameter x 3 mm thick disc, magnetised through its
# thickness (the usual kind). Measure yours and change these two numbers.
MAGNET_D = 6.0
MAGNET_T = 3.0
MAGNET_CLEAR = 0.2       # pocket = magnet + this (snug; add blu-tack if loose)

# Adafruit 4022 breakout outline (1.0" x 0.7"). The MLX90393 chip is ASSUMED to
# be at the board centre. Measure your board.
BOARD_W, BOARD_H = 25.4, 17.8
BOARD_T = 1.6
CHIP_ABOVE_PCB = 0.5     # centre of the 1 mm QFN package above the PCB top
BOARD_CLEAR = 0.4        # pocket = board + this
HOLDER_WALL = 4.0
LEDGE_X, LEDGE_Y = 2.7, 1.5   # what the board rests on; the window under it
                              # clears the header-pin solder stubs
QT_NOTCH_W = 10.0        # notch at the -X end for the STEMMA QT plug / wires

# Distances from the chip (mm). Holes need >= ~10 mm spacing (Ø6 holes).
DISTANCES = [25, 35, 45, 55, 70, 85, 100, 120]

MARGIN_LO = 32.0         # plate edge to chip, on the -X and -Y sides
MARGIN_HI = 14.0         # last hole to plate edge
PLATE_R = 4.0

SHEET_W, SHEET_H = 400.0, 185.0
GAP = 6.0

# derived
HOLDER_W = BOARD_W + BOARD_CLEAR + 2 * HOLDER_WALL
HOLDER_H = BOARD_H + BOARD_CLEAR + 2 * HOLDER_WALL
PLATE = MARGIN_LO + max(DISTANCES) + MARGIN_HI
CARRIER_D = max(MAGNET_D, MAGNET_T) + 6.0

# z levels, from the bottom of the BASE plate
Z_TOP_SURF = 2 * T                       # top face of the TOP plate
Z_BOARD = Z_TOP_SURF + T                 # board rests on holder layer 2
Z_CHIP = Z_BOARD + BOARD_T + CHIP_ABOVE_PCB


# ------------------------------------------------------------- polygon parts
def poly(part, geom):
    """Arbitrary solid region (shapely), kerf applied by buffering."""
    part.add("poly", "CUT", g=geom)


def rbox(w, h, r, cx=0.0, cy=0.0):
    return box(cx - w / 2 + r, cy - h / 2 + r, cx + w / 2 - r, cy + h / 2 - r).buffer(r, 16)


def emit_poly(msp, part, ox, oy, kerf):
    rest = Part(part.name)
    for kind, layer, d in part.ents:
        if kind != "poly":
            rest.ents.append((kind, layer, d))
            continue
        g = d["g"].buffer(kerf / 2, join_style="mitre") if kerf else d["g"]
        g = affinity.translate(g, ox, oy)
        for ring in [g.exterior, *g.interiors]:
            msp.add_lwpolyline(list(ring.coords)[:-1], close=True, dxfattribs={"layer": layer})
    emit(msp, rest, ox, oy, kerf)


# ------------------------------------------------------------------- parts
def hole_positions():
    """[(label, axis, r, x, y)] relative to the chip."""
    out = [(f"X{r}", "X", r, float(r), 0.0) for r in DISTANCES]
    out += [(f"Y{r}", "Y", r, 0.0, float(r)) for r in DISTANCES]
    return out


def plate_centre():
    """Chip position relative to the plate centre."""
    return -PLATE / 2 + MARGIN_LO


def top_plate():
    p = Part("TOP plate")
    c = plate_centre()          # chip at (c, c) in plate coordinates
    rrect(p, 0, 0, PLATE, PLATE, PLATE_R)
    rrect(p, c, c, HOLDER_W + 0.1, HOLDER_H + 0.1, 1.0, inner=True)  # holder key
    for lab, axis, r, x, y in hole_positions():
        dshape(p, c + x, c + y, HOLE_D, D_FLAT, inner=True)
        if axis == "X":
            text(p, str(r), c + x, c + y - 7.0, 3.0)
        else:
            text(p, str(r), c + x - 8.0, c + y, 3.0)
    # axis arrows from the chip along the rows
    for x1, y1, x2, y2 in ((HOLDER_W / 2 + 1, 0, DISTANCES[0] - 5, 0),
                           (0, HOLDER_H / 2 + 1, 0, DISTANCES[0] - 5)):
        arrow(p, c + x1, c + y1, c + x2, c + y2, head=1.6)
    text(p, "+X  (mm from chip)", c + DISTANCES[-1] - 8, c + 9.0, 3.0, align="MIDDLE_RIGHT")
    text(p, "+Y", c + 8.0, c + DISTANCES[-1], 3.0)
    # 50 mm scale bar to check the laser's scale with calipers
    sx, sy = c + 40, c + 75
    line(p, sx, sy, sx + 50, sy)
    line(p, sx, sy - 2, sx, sy + 2)
    line(p, sx + 50, sy - 2, sx + 50, sy + 2)
    text(p, "50 mm", sx + 25, sy + 4.0, 2.6)
    text(p, "HALL SENSOR TEST JIG", c + 65, c + 50, 4.0)
    text(p, f"magnet {MAGNET_D:g} x {MAGNET_T:g} mm  |  one magnet at a time", c + 65, c + 43, 2.6)
    return p


def base_plate():
    p = Part("BASE plate")
    rrect(p, 0, 0, PLATE, PLATE, PLATE_R)
    c = plate_centre()
    rrect(p, c, c, HOLDER_W, HOLDER_H, 1.0, inner=False, layer="SCORE")
    text(p, "BASE", 0, -PLATE / 2 + 8.0, 3.0)
    return p


def holder_layer(n):
    """Sensor holder, bottom (1) to top (3)."""
    names = {1: "Holder 1 (key, sits in TOP plate)", 2: "Holder 2 (ledge)", 3: "Holder 3 (board pocket)"}
    p = Part(names[n])
    outer = rbox(HOLDER_W, HOLDER_H, 1.0)
    pw, ph = BOARD_W + BOARD_CLEAR, BOARD_H + BOARD_CLEAR
    if n == 1:
        poly(p, outer)
        text(p, "1", 0, 0, 4.0)
    elif n == 2:
        poly(p, outer.difference(box(-pw / 2 + LEDGE_X, -ph / 2 + LEDGE_Y,
                                     pw / 2 - LEDGE_X, ph / 2 - LEDGE_Y)))
    else:
        g = outer.difference(box(-pw / 2, -ph / 2, pw / 2, ph / 2))
        g = g.difference(box(-HOLDER_W, -QT_NOTCH_W / 2, -pw / 2 + 0.01, QT_NOTCH_W / 2))
        poly(p, g)
    return p


def carrier_layers(kind):
    """Carrier for one magnet orientation. Returns (parts, z_centre_of_magnet).

    kind: "Z"  magnet lying flat, moment along Z
          "X"  magnet on edge, moment along X (slot long side along Y)
          "Y"  magnet on edge, moment along Y (slot long side along X)
    """
    if kind == "Z":
        mag_h = MAGNET_T
        pocket_layers = max(1, math.ceil(MAGNET_T / T))
    else:
        mag_h = MAGNET_D
        pocket_layers = max(1, math.ceil(MAGNET_D / (2 * T)))
    # solid layers under the magnet (first one holds the peg): pick the count
    # that puts the magnet centre closest to the chip height
    best = min(range(1, 6), key=lambda k: abs(Z_TOP_SURF + k * T + mag_h / 2 - Z_CHIP))
    z_mag = Z_TOP_SURF + best * T + mag_h / 2
    parts = []
    for i in range(best):
        p = Part(f"Carrier {kind} base {i + 1}")
        disc(p, 0, 0, CARRIER_D)
        if i == 0:
            dshape(p, 0, 0, HOLE_D, D_FLAT, inner=True)
        parts.append(p)
    for i in range(pocket_layers):
        p = Part(f"Carrier {kind} pocket {i + 1}")
        disc(p, 0, 0, CARRIER_D)
        if kind == "Z":
            hole(p, 0, 0, MAGNET_D + MAGNET_CLEAR)
        else:
            sw, sl = MAGNET_T + MAGNET_CLEAR, MAGNET_D + MAGNET_CLEAR
            w, h = (sw, sl) if kind == "X" else (sl, sw)
            rrect(p, 0, 0, w, h, 0.3, inner=True)
        # flat edge mark toward -Y, matching the D key, so layers line up
        line(p, -2.0, -CARRIER_D / 2 + 1.0, 2.0, -CARRIER_D / 2 + 1.0)
        if i == pocket_layers - 1:
            text(p, kind, CARRIER_D / 2 - 2.2, CARRIER_D / 2 - 2.2, 2.0)
        parts.append(p)
    return parts, z_mag


def peg():
    p = Part("D-peg")
    dshape(p, 0, 0, PEG_D, D_FLAT, inner=False)
    return p


def layout():
    placed = []
    y = GAP + PLATE / 2
    placed.append((top_plate(), GAP + PLATE / 2, y))
    placed.append((base_plate(), 2 * GAP + 1.5 * PLATE, y))
    x0 = 3 * GAP + 2 * PLATE
    yy = SHEET_H - GAP - HOLDER_H / 2
    for n in (1, 2, 3):
        placed.append((holder_layer(n), x0 + HOLDER_W / 2, yy - (n - 1) * (HOLDER_H + 4)))
    # carriers: one column per orientation, then pegs
    yc = yy - 3 * (HOLDER_H + 4) + HOLDER_H / 2 - CARRIER_D / 2 + 2
    for col, kind in enumerate("ZXY"):
        parts, _ = carrier_layers(kind)
        for r, p in enumerate(parts):
            placed.append((p, x0 + CARRIER_D / 2 + col * (CARRIER_D + 3), yc - r * (CARRIER_D + 3)))
    yp = GAP + PEG_D / 2
    for k in range(8):  # 2 per carrier + 2 spares, in two rows
        r, cidx = divmod(k, 4)
        placed.append((peg(), x0 + PEG_D / 2 + cidx * (PEG_D + 2.5), yp + r * (PEG_D + 2.5)))
    return placed


def build(kerf, filename):
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    doc.header["$MEASUREMENT"] = 1
    doc.layers.add("CUT", color=1)
    doc.layers.add("SCORE", color=3)
    doc.layers.add("ENGRAVE", color=5)
    msp = doc.modelspace()
    for part, x, y in layout():
        emit_poly(msp, part, x, y, kerf)
    doc.saveas(OUT / filename)
    return doc


def check_layout():
    """Fail loudly if any part runs off the sheet."""
    for part, x, y in layout():
        for kind, layer, d in part.ents:
            if kind in ("rrect",) and not d.get("inner") and layer == "CUT":
                w, h = d["w"] / 2, d["h"] / 2
            elif kind == "circle" and not d.get("inner"):
                w = h = d["d"] / 2
            elif kind == "poly":
                minx, miny, maxx, maxy = d["g"].bounds
                w, h = max(-minx, maxx), max(-miny, maxy)
            else:
                continue
            assert 0 <= x - w and x + w <= SHEET_W and 0 <= y - h and y + h <= SHEET_H, part.name


def preview(doc):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.config import BackgroundPolicy, Configuration, LineweightPolicy

    fig = plt.figure(figsize=(SHEET_W / 25.4 * 0.75, SHEET_H / 25.4 * 0.75 + 0.6))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.88])
    cfg = Configuration(lineweight_policy=LineweightPolicy.ABSOLUTE, min_lineweight=0.15,
                        background_policy=BackgroundPolicy.WHITE)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(
        doc.modelspace(), finalize=True)
    ax.add_patch(plt.Rectangle((0, 0), SHEET_W, SHEET_H, fill=False, ls="--", lw=0.6, ec="0.6"))
    ax.set_xlim(-5, SHEET_W + 5)
    ax.set_ylim(-5, SHEET_H + 5)
    ax.set_facecolor("white")
    fig.patch.set_facecolor("white")
    fig.suptitle(
        f"Hall sensor test jig  |  {SHEET_W:g} x {SHEET_H:g} mm, {T:g} mm acrylic  |  "
        "red = cut, green = score, blue = engrave", fontsize=9)
    for ext in ("pdf", "svg"):
        fig.savefig(OUT / f"test-jig-cut-sheet.{ext}")
    fig.savefig(OUT / "test-jig-cut-sheet.png", dpi=200)
    plt.close(fig)


def assembly(z_mags):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    acr = dict(fc="#cfe8f3", ec="#3c6e8f", lw=0.8)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    left = -MARGIN_LO
    right = DISTANCES[0] + 20
    ax.add_patch(Rectangle((left, 0), right - left, T, **acr))
    ax.text(right + 2, 1, "BASE", fontsize=7)
    hw = HOLDER_W / 2
    ax.add_patch(Rectangle((left, T), -hw - left, T, **acr))
    ax.add_patch(Rectangle((hw, T), right - hw, T, **acr))
    ax.text(right + 2, T + 1, "TOP", fontsize=7)
    pw = (BOARD_W + BOARD_CLEAR) / 2
    # holder 1, 2 (ledge), 3 (pocket, notch on -X)
    ax.add_patch(Rectangle((-hw, T), 2 * hw, T, **acr))
    ax.add_patch(Rectangle((-hw, 2 * T), hw - pw + LEDGE_X, T, **acr))
    ax.add_patch(Rectangle((pw - LEDGE_X, 2 * T), hw - pw + LEDGE_X, T, **acr))
    ax.add_patch(Rectangle((pw, 3 * T), hw - pw, T, **acr))
    ax.add_patch(Rectangle((-BOARD_W / 2, Z_BOARD), BOARD_W, BOARD_T, fc="#1f2a44", ec="k", lw=0.5))
    ax.add_patch(Rectangle((-1.5, Z_BOARD + BOARD_T), 3, 1.0, fc="k"))
    ax.plot([-12, 12], [Z_CHIP, Z_CHIP], color="#c0392b", lw=0.6, ls="--")
    ax.text(-hw - 1, Z_CHIP + 3.5, f"chip ≈ {Z_CHIP:.1f} mm above base bottom", fontsize=7,
            color="#c0392b", ha="left")
    # carrier Z at the first X hole
    r0 = DISTANCES[0]
    parts, zm = carrier_layers("Z")
    nb = sum(1 for p in parts if "base" in p.name)
    ax.add_patch(Rectangle((r0 - PEG_D / 2, T), PEG_D, 2 * T, fc="#9fc7da", ec="#3c6e8f", lw=0.6))
    for i in range(len(parts)):
        zz = Z_TOP_SURF + i * T
        if i < nb:
            ax.add_patch(Rectangle((r0 - CARRIER_D / 2, zz), CARRIER_D, T, **acr))
        else:
            md = (MAGNET_D + MAGNET_CLEAR) / 2
            ax.add_patch(Rectangle((r0 - CARRIER_D / 2, zz), CARRIER_D / 2 - md, T, **acr))
            ax.add_patch(Rectangle((r0 + md, zz), CARRIER_D / 2 - md, T, **acr))
    ax.add_patch(Rectangle((r0 - MAGNET_D / 2, zm - MAGNET_T / 2), MAGNET_D, MAGNET_T, fc="#888", ec="k", lw=0.5))
    ax.annotate("", xy=(r0, -2.5), xytext=(0, -2.5), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text(r0 / 2, -5.5, f"r = {r0} mm", fontsize=7, ha="center")
    txt = "  ".join(f"{k}: {z - Z_CHIP:+.1f}" for k, z in z_mags.items())
    ax.set_title(f"Side section along +X, flat (Z) carrier in the {r0} mm hole. "
                 f"Magnet centre minus chip height (mm), per carrier: {txt}", fontsize=7.5)
    ax.set_xlim(left - 2, right + 14)
    ax.set_ylim(-8, Z_CHIP + 8)
    ax.set_aspect("equal")
    ax.set_xlabel("mm from chip")
    fig.tight_layout()
    fig.savefig(OUT / "test-jig-assembly.pdf", bbox_inches="tight")
    fig.savefig(OUT / "test-jig-assembly.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def positions_csv(z_mags):
    with open(OUT / "test-jig-positions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["hole", "carrier_moment_axis", "x_mm", "y_mm", "z_mm"])
        for lab, axis, r, x, y in hole_positions():
            for kind, zm in z_mags.items():
                w.writerow([lab, kind, f"{x:.2f}", f"{y:.2f}", f"{zm - Z_CHIP:.2f}"])


if __name__ == "__main__":
    check_layout()
    z_mags = {k: carrier_layers(k)[1] for k in "ZXY"}
    doc = build(KERF, "test-jig-cut-sheet.dxf")
    build(0.0, "test-jig-cut-sheet-nokerf.dxf")
    preview(doc)
    assembly(z_mags)
    positions_csv(z_mags)
    print(f"plate {PLATE:g} mm, chip z {Z_CHIP:.1f} mm, magnet z offsets "
          + ", ".join(f"{k} {z - Z_CHIP:+.1f}" for k, z in z_mags.items()))
