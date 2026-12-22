"""Generate the laser-cut files for the Stage 2 hand-placed template rig.

Outputs (next to this script):
  rig-cut-sheet.dxf         all parts nested on one sheet, cut lines kerf-compensated
  rig-cut-sheet-nokerf.dxf  same sheet at nominal size (if the laser software applies kerf itself)
  rig-cut-sheet.pdf / .svg  preview of the sheet, rendered from the DXF
  rig-assembly.pdf          side-section of the stack with the sensor height worked out

Run:  pip install ezdxf matplotlib  then  python hardware/laser-cut/make_rig_dxf.py

All units are millimetres. Change the parameters below and re-run to regenerate.
Layers: CUT (red, vector cut through), SCORE (green, light vector line),
ENGRAVE (blue, filled raster engrave; text is already converted to outlines).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import ezdxf
from ezdxf import path as ezpath
from ezdxf.addons import text2path
from ezdxf.enums import TextEntityAlignment
from ezdxf.fonts import fonts

OUT = Path(__file__).resolve().parent

# ---------------------------------------------------------------- parameters
T = 3.0                 # sheet thickness (3 mm cast acrylic)
KERF = 0.15             # laser kerf width; cut paths move out/in by KERF/2

PLATE = 150.0           # square plate size (top, locator, base)
PLATE_R = 4.0           # plate corner radius
CORNER_HOLE_INSET = 8.0
M3_CLEAR = 3.4          # clearance hole for the M3 screw that aligns the bobbin
M4_CLEAR = 4.5          # corner clearance hole for M4 nylon/brass screw or rod

GRID_N = 11             # 11 x 11 = 121 points, centre hole sits on the coil axis
PITCH = 10.0
HOLE_D = 6.0            # D-shaped locating hole in the template
D_FLAT = 0.6            # how much of the circle the flat cuts off (keys the rotation)
PEG_D = 5.8             # D-peg under the sensor puck (0.1 mm clearance per side)

COIL_CORE_D = 40.0      # bobbin core = coil inner diameter (2 cm radius coil)
COIL_FLANGE_D = 50.0
LOCATOR_CLEAR = 0.3     # locator hole = flange + this

POST = 16.0             # corner spacer posts
POST_LAYERS = 8         # posts per corner; sets the sensor height (see assembly)

PUCK_W, PUCK_H = 34.0, 26.0
# Adafruit 4022 (STEMMA QT, 1.0" x 0.7") mounting holes: ASSUMED on a
# 0.8" x 0.5" rectangle around the board centre, with the MLX90393 chip at
# the board centre. Measure your board and change these if they differ.
SENSOR_HOLE_DX, SENSOR_HOLE_DY = 20.32, 12.7
M25_CLEAR = 2.7
M25_NUT_CLEAR = 6.5     # M2.5 nut is 5 mm across flats, ~5.8 across corners

SHEET_W, SHEET_H = 480.0, 300.0
GAP = 6.0

FONT = fonts.FontFace(family="DejaVu Sans")


# ------------------------------------------------------------- geometry model
@dataclass
class Part:
    name: str
    ents: list = field(default_factory=list)  # (kind, layer, data)

    def add(self, kind, layer, **data):
        self.ents.append((kind, layer, data))


def rrect(part, cx, cy, w, h, r, inner=False, layer="CUT"):
    part.add("rrect", layer, cx=cx, cy=cy, w=w, h=h, r=r, inner=inner)


def hole(part, cx, cy, d, layer="CUT"):
    part.add("circle", layer, cx=cx, cy=cy, d=d, inner=True)


def disc(part, cx, cy, d):
    part.add("circle", "CUT", cx=cx, cy=cy, d=d, inner=False)


def dshape(part, cx, cy, d, flat, inner):
    part.add("dshape", "CUT", cx=cx, cy=cy, d=d, flat=flat, inner=inner)


def text(part, s, x, y, h, align="MIDDLE_CENTER"):
    part.add("text", "ENGRAVE", s=s, x=x, y=y, h=h, align=align)


def line(part, x1, y1, x2, y2):
    part.add("line", "SCORE", p=[(x1, y1), (x2, y2)])


def arrow(part, x1, y1, x2, y2, head=2.0):
    line(part, x1, y1, x2, y2)
    a = math.atan2(y2 - y1, x2 - x1)
    for s in (+1, -1):
        b = a + math.pi + s * math.radians(28)
        line(part, x2, y2, x2 + head * math.cos(b), y2 + head * math.sin(b))


def corner_holes(part):
    c = PLATE / 2 - CORNER_HOLE_INSET
    for sx in (-1, 1):
        for sy in (-1, 1):
            hole(part, sx * c, sy * c, M4_CLEAR)


# ------------------------------------------------------------------- parts
def top_plate():
    p = Part("TOP template plate")
    rrect(p, 0, 0, PLATE, PLATE, PLATE_R)
    corner_holes(p)
    half = (GRID_N - 1) / 2
    rows = "ABCDEFGHIJKLMNOP"
    for i in range(GRID_N):
        for j in range(GRID_N):
            dshape(p, (i - half) * PITCH, (j - half) * PITCH, HOLE_D, D_FLAT, inner=True)
    edge = half * PITCH + HOLE_D / 2
    for i in range(GRID_N):
        text(p, str(i + 1), (i - half) * PITCH, edge + 5.0, 3.5)
    for j in range(GRID_N):
        # row A at the top (+Y), like reading a page
        text(p, rows[j], -(edge + 5.0), (half - j) * PITCH, 3.5)
    # ring round the centre hole: coil axis
    p.add("circle", "SCORE", cx=0, cy=0, d=9.6, inner=False)
    # axis triad in the right margin
    ox, oy = edge + 6.5, -edge + 6
    arrow(p, ox, oy, ox + 11, oy)
    arrow(p, ox, oy, ox, oy + 11)
    text(p, "+X", ox + 9, oy - 3.2, 2.6)
    text(p, "+Y", ox - 3.2, oy + 9, 2.6)
    # 50 mm scale bar to check the laser's scale with calipers
    sy = -edge - 5.0
    line(p, -25, sy, 25, sy)
    line(p, -25, sy - 1.5, -25, sy + 1.5)
    line(p, 25, sy - 1.5, 25, sy + 1.5)
    text(p, "50 mm", 0, sy - 3.0, 2.2)
    text(p, f"PINN field rig  |  template v1  |  pitch {PITCH:g} mm  |  F6 = coil axis",
         0, -PLATE / 2 + 5.0, 2.6)
    return p


def locator_plate():
    p = Part("LOCATOR plate")
    rrect(p, 0, 0, PLATE, PLATE, PLATE_R)
    corner_holes(p)
    hole(p, 0, 0, COIL_FLANGE_D + LOCATOR_CLEAR)
    text(p, "LOCATOR  (coil flange sits in the hole)", 0, -PLATE / 2 + 6.0, 3.0)
    return p


def base_plate():
    p = Part("BASE plate")
    rrect(p, 0, 0, PLATE, PLATE, PLATE_R)
    corner_holes(p)
    p.add("circle", "SCORE", cx=0, cy=0, d=COIL_FLANGE_D, inner=False)
    text(p, "BASE", 0, -PLATE / 2 + 6.0, 3.0)
    return p


def post():
    p = Part("Spacer post")
    rrect(p, 0, 0, POST, POST, 2.0)
    hole(p, 0, 0, M4_CLEAR)
    return p


def flange(with_lead_holes):
    p = Part("Bobbin flange")
    disc(p, 0, 0, COIL_FLANGE_D)
    hole(p, 0, 0, M3_CLEAR)
    if with_lead_holes:
        r = COIL_CORE_D / 2 + 1.2
        for ang in (0, 12):  # start and end lead of the winding
            a = math.radians(ang)
            hole(p, r * math.cos(a), r * math.sin(a), 1.2)
        text(p, "TOP", 0, -12, 3.0)
    return p


def core():
    p = Part("Bobbin core")
    disc(p, 0, 0, COIL_CORE_D)
    hole(p, 0, 0, M3_CLEAR)
    return p


def puck(riser=False):
    """Sensor puck. The riser goes underneath and has clearance holes so the
    M2.5 nuts under the puck don't stop it sitting flat on the template."""
    p = Part("Puck riser" if riser else "Sensor puck")
    rrect(p, 0, 0, PUCK_W, PUCK_H, 2.0)
    dshape(p, 0, 0, HOLE_D, D_FLAT, inner=True)  # peg goes through here
    for sx in (-1, 1):
        for sy in (-1, 1):
            hole(p, sx * SENSOR_HOLE_DX / 2, sy * SENSOR_HOLE_DY / 2,
                 M25_NUT_CLEAR if riser else M25_CLEAR)
    return p


def peg():
    p = Part("D-peg")
    dshape(p, 0, 0, PEG_D, D_FLAT, inner=False)
    return p


def layout():
    """Return [(Part, x, y)] nested on the sheet (origin bottom-left)."""
    placed = []
    y_top = SHEET_H - GAP - PLATE / 2
    for k, f in enumerate((top_plate, locator_plate, base_plate)):
        placed.append((f(), GAP + PLATE / 2 + k * (PLATE + GAP), y_top))
    # posts: 4 corners x POST_LAYERS, in two rows
    n = 4 * POST_LAYERS
    per_row = math.ceil(n / 2)
    y_posts = y_top - PLATE / 2 - GAP - POST / 2
    for k in range(n):
        r, c = divmod(k, per_row)
        placed.append((post(), GAP + POST / 2 + c * (POST + 4), y_posts - r * (POST + 4)))
    y_small = GAP + COIL_FLANGE_D / 2
    x = GAP + COIL_FLANGE_D / 2
    placed.append((flange(False), x, y_small)); x += COIL_FLANGE_D + GAP
    placed.append((flange(True), x, y_small)); x += (COIL_FLANGE_D + COIL_CORE_D) / 2 + GAP
    placed.append((core(), x, y_small)); x += COIL_CORE_D + GAP
    placed.append((core(), x, y_small)); x += COIL_CORE_D / 2 + GAP + PUCK_W / 2
    placed.append((puck(), x, y_small)); x += PUCK_W + GAP
    placed.append((puck(riser=True), x, y_small)); x += PUCK_W / 2 + GAP + PEG_D / 2
    for k in range(6):  # 3 per puck + 3 spares (they're tiny and easy to lose)
        placed.append((peg(), x + k * (PEG_D + 3), y_small))
    return placed


# ------------------------------------------------------------------ to DXF
def bulge(sweep_rad):
    return math.tan(sweep_rad / 4)


def emit(msp, part, ox, oy, kerf):
    for kind, layer, d in part.ents:
        attrs = {"layer": layer}
        k = 0.0
        if layer == "CUT":
            k = -kerf / 2 if d.get("inner") else kerf / 2
        if kind == "circle":
            msp.add_circle((ox + d["cx"], oy + d["cy"]), d["d"] / 2 + k, dxfattribs=attrs)
        elif kind == "rrect":
            w, h, r = d["w"] / 2 + k, d["h"] / 2 + k, d["r"] + k
            cx, cy = ox + d["cx"], oy + d["cy"]
            b = bulge(math.pi / 2)
            pts = [
                (cx + w - r, cy - h, 0, 0, b), (cx + w, cy - h + r, 0, 0, 0),
                (cx + w, cy + h - r, 0, 0, b), (cx + w - r, cy + h, 0, 0, 0),
                (cx - w + r, cy + h, 0, 0, b), (cx - w, cy + h - r, 0, 0, 0),
                (cx - w, cy - h + r, 0, 0, b), (cx - w + r, cy - h, 0, 0, 0),
            ]
            msp.add_lwpolyline(pts, format="xyseb", close=True, dxfattribs=attrs)
        elif kind == "dshape":
            r = d["d"] / 2 + k
            dist = d["d"] / 2 - d["flat"] + k  # flat's distance from centre, toward -Y
            x = math.sqrt(r * r - dist * dist)
            a0 = math.atan2(-dist, x)
            a1 = math.atan2(-dist, -x)
            sweep = (a1 - a0) % (2 * math.pi)
            cx, cy = ox + d["cx"], oy + d["cy"]
            pts = [(cx + x, cy - dist, 0, 0, bulge(sweep)), (cx - x, cy - dist, 0, 0, 0)]
            msp.add_lwpolyline(pts, format="xyseb", close=True, dxfattribs=attrs)
        elif kind == "line":
            (x1, y1), (x2, y2) = d["p"]
            msp.add_line((ox + x1, oy + y1), (ox + x2, oy + y2), dxfattribs=attrs)
        elif kind == "text":
            paths = text2path.make_paths_from_str(
                d["s"], FONT, size=d["h"], align=TextEntityAlignment[d["align"]])
            paths = [p.transform(ezdxf.math.Matrix44.translate(ox + d["x"], oy + d["y"], 0))
                     for p in paths]
            ezpath.render_lwpolylines(msp, paths, distance=0.02, dxfattribs=attrs)


def build(kerf, filename):
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    doc.header["$MEASUREMENT"] = 1
    doc.layers.add("CUT", color=1)       # red
    doc.layers.add("SCORE", color=3)     # green
    doc.layers.add("ENGRAVE", color=5)   # blue
    msp = doc.modelspace()
    for part, x, y in layout():
        emit(msp, part, x, y, kerf)
    doc.saveas(OUT / filename)
    return doc


# --------------------------------------------------------------- previews
def preview(doc):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.config import Configuration, LineweightPolicy

    fig = plt.figure(figsize=(SHEET_W / 25.4 * 0.75, SHEET_H / 25.4 * 0.75 + 0.6))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.9])
    cfg = Configuration(lineweight_policy=LineweightPolicy.ABSOLUTE, min_lineweight=0.15)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(
        doc.modelspace(), finalize=True)
    ax.add_patch(plt.Rectangle((0, 0), SHEET_W, SHEET_H, fill=False, ls="--", lw=0.6, ec="0.6"))
    ax.set_xlim(-5, SHEET_W + 5)
    ax.set_ylim(-5, SHEET_H + 5)
    ax.set_facecolor("white")
    fig.patch.set_facecolor("white")
    fig.suptitle(
        f"Stage 2 rig cut sheet  |  {SHEET_W:g} x {SHEET_H:g} mm, {T:g} mm acrylic  |  "
        "red = cut, green = score, blue = engrave", fontsize=9)
    labels = {"TOP template plate": "TOP", "LOCATOR plate": "LOCATOR", "BASE plate": "BASE"}
    for part, x, y in layout():
        if part.name in labels:
            ax.text(x, y + PLATE / 2 + 1.5, labels[part.name], ha="center", va="bottom",
                    fontsize=6, color="0.4")
    for ext in ("pdf", "svg"):
        fig.savefig(OUT / f"rig-cut-sheet.{ext}")
    fig.savefig(OUT / "rig-cut-sheet.png", dpi=200)
    plt.close(fig)


def assembly():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(8, 5))
    acr = dict(fc="#cfe8f3", ec="#3c6e8f", lw=0.8)
    z = 0.0
    c = PLATE / 2 - CORNER_HOLE_INSET
    ax.add_patch(Rectangle((-PLATE / 2, z), PLATE, T, **acr)); ax.text(PLATE / 2 + 3, z + 1, "BASE", fontsize=7)
    z += T
    ax.add_patch(Rectangle((-PLATE / 2, z), PLATE / 2 - COIL_FLANGE_D / 2 - 0.15, T, **acr))
    ax.add_patch(Rectangle((COIL_FLANGE_D / 2 + 0.15, z), PLATE / 2 - COIL_FLANGE_D / 2 - 0.15, T, **acr))
    ax.text(PLATE / 2 + 3, z + 1, "LOCATOR", fontsize=7)
    # bobbin: flange, 2 cores, flange
    fz = z
    ax.add_patch(Rectangle((-COIL_FLANGE_D / 2, fz), COIL_FLANGE_D, T, **acr))
    ax.add_patch(Rectangle((-COIL_CORE_D / 2, fz + T), COIL_CORE_D, 2 * T, **acr))
    ax.add_patch(Rectangle((-COIL_FLANGE_D / 2, fz + 3 * T), COIL_FLANGE_D, T, **acr))
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * COIL_CORE_D / 2 if s > 0 else -COIL_FLANGE_D / 2 + 1.5, fz + T),
                               (COIL_FLANGE_D - COIL_CORE_D) / 2 - 1.5, 2 * T, fc="#c8742c", ec="#7a3d0e", lw=0.6))
    coil_mid = fz + 2 * T
    # posts
    for k in range(POST_LAYERS):
        for s in (-1, 1):
            ax.add_patch(Rectangle((s * c - POST / 2, z + T + k * T), POST, T, fc="#e3f1f8", ec="#3c6e8f", lw=0.5))
    ax.text(PLATE / 2 + 3, z + T + POST_LAYERS * T / 2, f"{POST_LAYERS} posts per corner", fontsize=7)
    z_top = z + T + POST_LAYERS * T
    ax.add_patch(Rectangle((-PLATE / 2, z_top), PLATE, T, **acr))
    ax.text(PLATE / 2 + 3, z_top + 1, "TOP (template)", fontsize=7)
    # puck, PCB, chip
    ax.add_patch(Rectangle((-PUCK_W / 2, z_top + T), PUCK_W, T, fc="#e3f1f8", ec="#3c6e8f", lw=0.6))
    ax.text(-PUCK_W / 2 - 22, z_top + T + 0.5, "riser", fontsize=6)
    pz = z_top + 2 * T
    ax.add_patch(Rectangle((-PEG_D / 2, z_top), PEG_D, 3 * T, fc="#9fc7da", ec="#3c6e8f", lw=0.6))
    ax.add_patch(Rectangle((-PUCK_W / 2, pz), PUCK_W, T, **acr))
    ax.add_patch(Rectangle((-12.7, pz + T), 25.4, 1.6, fc="#1f2a44", ec="k", lw=0.5))
    chip_z = pz + T + 1.6 + 0.5
    ax.add_patch(Rectangle((-1.5, pz + T + 1.6), 3, 1.0, fc="k"))
    ax.text(16, pz + T + 1.0, "MLX90393 breakout", fontsize=7)
    # screws
    for s in (-1, 1):
        ax.plot([s * c, s * c], [-2, z_top + T + 2], color="0.35", lw=1.2, ls=":")
    h = chip_z - coil_mid
    ax.annotate("", xy=(-60, chip_z), xytext=(-60, coil_mid),
                arrowprops=dict(arrowstyle="<->", lw=0.8, color="#2c5aa0"))
    ax.text(-58, (chip_z + coil_mid) / 2, f"h ≈ {h:.1f} mm\n(coil mid-plane to chip)", fontsize=7, color="#2c5aa0", va="center")
    ax.axhline(coil_mid, xmin=0.3, xmax=0.7, color="#c0392b", lw=0.6, ls="--")
    ax.set_xlim(-PLATE / 2 - 5, PLATE / 2 + 45)
    ax.set_ylim(-5, chip_z + 12)
    ax.set_aspect("equal")
    ax.set_xlabel("mm")
    ax.set_title(f"Side section through the coil axis (3 mm sheet). Each post layer added/removed moves h by {T:g} mm.", fontsize=8)
    screw_len = 2 * T + POST_LAYERS * T + T
    ax.text(-PLATE / 2, -4, f"Corner fasteners: M4 nylon or brass, clamp length {screw_len:g} mm "
            f"(M4 x {math.ceil((screw_len + 5) / 5) * 5:g} screw + nut, or threaded rod)", fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "rig-assembly.pdf", bbox_inches="tight")
    fig.savefig(OUT / "rig-assembly.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    return h, screw_len


if __name__ == "__main__":
    doc = build(KERF, "rig-cut-sheet.dxf")
    build(0.0, "rig-cut-sheet-nokerf.dxf")
    preview(doc)
    h, L = assembly()
    print(f"sensor height h = {h:.1f} mm, stack clamp length {L:g} mm")
