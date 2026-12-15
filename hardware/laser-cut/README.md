# Stage 2 rig: laser-cut files

The hand-placed template rig from the mechanical sketch: a grid plate the sensor puck drops into, with the coil fixed underneath on the coil axis.

![Cut sheet](rig-cut-sheet.png)
![Side section](rig-assembly.png)

## Files

| File | What it is |
| --- | --- |
| `rig-cut-sheet.dxf` | **Send this one.** All parts on one 480 × 300 mm sheet, mm units, cut lines already kerf-compensated (0.15 mm). |
| `rig-cut-sheet-nokerf.dxf` | Same sheet at nominal size, for when the laser operator / LightBurn applies its own kerf offset. Use one or the other, not both. |
| `rig-cut-sheet.pdf` / `.svg` / `.png` | Preview rendered from the DXF. |
| `rig-assembly.pdf` / `.png` | Side section of the stack with the sensor height. |
| `make_rig_dxf.py` | Generator. Change a parameter at the top and re-run (`pip install ezdxf matplotlib`). |

DXF is AutoCAD 2010 format, `$INSUNITS` = mm. Layers:

| Layer | Colour | Laser operation |
| --- | --- | --- |
| `CUT` | red | Vector cut through |
| `SCORE` | green | Light vector line (coil-axis ring, axis arrows, 50 mm scale bar) |
| `ENGRAVE` | blue | Filled raster engrave. Text is already outlines, so no fonts needed. |

## Parts (3 mm cast acrylic, one sheet)

| Part | Qty | Notes |
| --- | --- | --- |
| TOP template plate | 1 | 150 × 150, 11 × 11 D-holes Ø6 at 10 mm pitch, rows A–K / columns 1–11. F6 is on the coil axis. |
| LOCATOR plate | 1 | Ø50.3 hole that holds the bobbin's bottom flange centred under F6. |
| BASE plate | 1 | Solid, with a scored circle to line the bobbin up while gluing. |
| Spacer post | 32 | 16 × 16, 8 per corner. Sets the sensor height. |
| Bobbin flange | 2 | Ø50. The one marked TOP has two Ø1.2 holes for the coil leads. |
| Bobbin core | 2 | Ø40 = coil inner diameter (2 cm radius). Two stacked give a 6 mm winding width. |
| Sensor puck | 1 | Holds the MLX90393 breakout with 4 M2.5 nylon screws. |
| D-peg | 4 | 2 glued under the puck (6 mm tall), 2 spares. |

## Assembly

1. Glue the bobbin: flange, core, core, flange (TOP flange last), using an M3 screw through the centre holes to keep them concentric. Wind ~100 turns of 26 AWG, leads out through the two small holes, then twist the leads together.
2. Stack BASE, LOCATOR (bobbin's bottom flange drops into the hole), 8 posts per corner, TOP. Clamp with four M3 nylon or brass screws, ~40 mm, plus nuts (or M3 nylon threaded rod). Do not use steel.
3. Glue the two D-pegs together, push them through the puck's D-hole with the flats lined up, and glue. 3 mm sticks out below.
4. Screw the breakout on top of the puck with the chip over the peg.

The D-flat keys the puck, so the sensor axes point the same way in every hole. +X and +Y are marked on the template.

**Sensor height:** with 3 mm sheet and 8 post layers, the chip sits about **29 mm** above the coil's mid-plane. Each post layer you add or leave out moves it by 3 mm, down to 3 layers (about 14 mm) before the top plate hits the bobbin. Acrylic is rarely exactly 3.00 mm, so measure the built stack with calipers and record the real h in the log. That's the number the simulation should use.

## Assumptions to check before cutting

- **Material:** 3 mm cast acrylic, kerf 0.15 mm (a typical CO₂ value). Ask the laser operator for their kerf, or cut the 50 mm scale bar and one hole first and measure.
- **Breakout mounting holes:** Adafruit 4022 holes assumed on a 20.32 × 12.7 mm rectangle (0.8" × 0.5") around the board centre, with the MLX90393 chip at the centre. Adafruit doesn't publish these as numbers, so **measure your board** and edit `SENSOR_HOLE_DX/DY` if they differ.
- **Coil:** 100 turns, 2 cm inner radius, from the parts list. Its mean radius ends up about 21–22 mm. Measure it for the simulation.
- **Grid:** 11 × 11 = 121 points so there's a hole right on the coil axis. Skip outer rows if you want 50–100 points.
- **Sheet:** 480 × 300 mm. The three plates can also be cut from separate pieces.
