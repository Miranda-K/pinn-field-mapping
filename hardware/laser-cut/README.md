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
| Sensor puck | 1 | Holds the MLX90393 breakout with 4 M2.5 × 8 mm nylon screws + nuts. |
| Puck riser | 1 | Glued under the puck. Its Ø6.5 holes clear the M2.5 nuts so the puck sits flat. |
| D-peg | 6 | 3 glued under the puck (9 mm tall), 3 spares. |

## Assembly

1. Glue the bobbin: flange, core, core, flange (TOP flange last), using an M3 screw through the centre holes to keep them concentric. Wind ~100 turns of 26 AWG, leads out through the two small holes, then twist the leads together.
2. Stack BASE, LOCATOR (bobbin's bottom flange drops into the hole), 8 posts per corner, TOP. Clamp with four M4 nylon or brass screws, 40 mm, plus nuts (or M4 nylon threaded rod). The corner holes are Ø4.5. Do not use steel.
3. Screw the breakout on top of the puck (chip over the D-hole) with 4 M2.5 × 8 mm nylon screws, nuts underneath.
4. Glue the riser under the puck, outlines lined up, so the nuts sit in its big holes. Glue three D-pegs together, push them through both D-holes with the flats lined up, and glue. 3 mm sticks out below.

The D-flat keys the puck, so the sensor axes point the same way in every hole. +X and +Y are marked on the template.

**Sensor height:** with 3 mm sheet and 8 post layers, the chip sits about **32 mm** above the coil's mid-plane. Each post layer you add or leave out moves it by 3 mm, down to 3 layers (about 17 mm) before the top plate hits the bobbin. Acrylic is rarely exactly 3.00 mm, so measure the built stack with calipers and record the real h in the log. That's the number the simulation should use.

## Assumptions to check before cutting

- **Material:** 3 mm cast acrylic, kerf 0.15 mm (a typical CO₂ value). Ask the laser operator for their kerf, or cut the 50 mm scale bar and one hole first and measure.
- **Breakout mounting holes:** Adafruit 4022 holes assumed on a 20.32 × 12.7 mm rectangle (0.8" × 0.5") around the board centre, with the MLX90393 chip at the centre. Adafruit doesn't publish these as numbers, so **measure your board** and edit `SENSOR_HOLE_DX/DY` if they differ.
- **Coil:** 100 turns, 2 cm inner radius, from the parts list. Its mean radius ends up about 21–22 mm. Measure it for the simulation.
- **Grid:** 11 × 11 = 121 points so there's a hole right on the coil axis. Skip outer rows if you want 50–100 points.
- **Sheet:** 480 × 300 mm. The three plates can also be cut from separate pieces.

---

# Hall sensor test jig

A small bench jig for the first sensor test, before the coil rig. The MLX90393 breakout sits in a pocket at a fixed spot. Rows of keyed holes run along +X and +Y at 25 to 120 mm from the chip. One magnet in a carrier plugs into any hole, so each reading is taken at a known position and can be compared with the dipole formula. The XIAO stays on the breadboard, and the sensor connects to it with about 20 cm of wire: female-to-male jumpers on its header pins, or an Adafruit 4209 STEMMA QT-to-pins cable.

![Test jig cut sheet](test-jig-cut-sheet.png)
![Test jig side section](test-jig-assembly.png)

## Files

| File | What it is |
| --- | --- |
| `test-jig-cut-sheet.dxf` | **Send this one.** 400 × 185 mm sheet, mm, kerf-compensated (0.15 mm). |
| `test-jig-cut-sheet-nokerf.dxf` | Nominal size, if the laser software applies kerf itself. |
| `test-jig-cut-sheet.pdf` / `.svg` / `.png` | Preview. |
| `test-jig-assembly.pdf` / `.png` | Side section with the chip and magnet heights. |
| `test-jig-positions.csv` | Magnet centre relative to the chip (x, y, z in mm) for every hole and carrier. |
| `make_test_jig_dxf.py` | Generator (`pip install ezdxf matplotlib shapely`). Uses the helpers in `make_rig_dxf.py`. |

Layers are the same as the rig: `CUT` red, `SCORE` green, `ENGRAVE` blue.

## Parts (3 mm acrylic)

| Part | Qty | Notes |
| --- | --- | --- |
| TOP plate | 1 | 166 × 166. Sensor-holder cutout, 8 D-holes along +X and 8 along +Y, distances engraved. |
| BASE plate | 1 | Solid, with the holder outline scored. |
| Holder 1 | 1 | Solid. Drops into the TOP plate's cutout, which fixes the sensor's position. |
| Holder 2 | 1 | Ledge frame. The board rests on it, and its window clears the header solder stubs. |
| Holder 3 | 1 | Board pocket, with a notch at the −X end for the STEMMA QT plug or wires. |
| Carrier Z | 2 discs | Magnet lying flat in a round pocket (moment along Z). |
| Carrier X | 2 discs | Magnet standing on edge in a slot (moment along X). |
| Carrier Y | 2 discs | Magnet standing on edge in a slot (moment along Y). |
| D-peg | 8 | 2 per carrier, 2 spares. |

## Assembly

1. Glue TOP onto BASE with the edges lined up (acrylic cement or thin double-sided tape).
2. Drop Holder 1 into the cutout, then glue Holder 2 and Holder 3 on top with the outlines lined up and the notch on the −X side (away from the X row).
3. For each carrier: glue the base disc (with the D-hole) under the pocket disc, lining up the score marks at −Y. Glue two D-pegs together and push them up through the D-hole with the flats lined up, so 3 mm sticks out below.
4. Drop the breakout into the pocket, chip up. If you plug in the STEMMA QT cable, use the connector on the −X end. Header pins point up, with the female jumpers plugged in from the top.

## Running the test

1. With no magnet on the jig, log about 50 readings. That's the background (mostly Earth's field), and you subtract it from every later reading.
2. Put the magnet in a carrier and plug the carrier into a hole. Read, then move to the next hole. Keep only one magnet within about 50 cm.
3. What to expect for a small dipole with moment m:
   - **On axis** (carrier X in the X row, or carrier Y in the Y row): B = μ₀m / (2πr³).
   - **Side-on** (any other pairing, and carrier Z everywhere): B = −μ₀m / (4πr³), half the size and opposite in sign.
   - Fit m once. Then check that log B against log r has a slope of −3, that on-axis is 2× side-on, and that the components which should be zero stay near zero.
   - Below about 25 mm a 6 mm magnet stops acting like a point dipole, so expect the closest holes to deviate a little.
4. The magnet centre sits within ±1 mm of the chip height (see the CSV). That leaves a small off-axis component, which the CSV's z column accounts for.

## Assumptions to check before cutting

- **Magnet size:** assumed **6 mm Ø × 3 mm**, magnetised through the thickness. Measure yours and edit `MAGNET_D` / `MAGNET_T`. Only the carriers change, plus the carrier stack height, which is picked automatically to match the chip height.
- **Breakout outline:** assumed 25.4 × 17.8 mm (1.0" × 0.7"), with the chip at the board centre and the STEMMA QT sockets on the short ends. Measure and edit `BOARD_W/H`.
- **Header row:** the window in Holder 2 is 20 × 14.8 mm. If your header solder stubs land outside it, widen `LEDGE_X/Y`.
- **Kerf:** 0.15 mm, the same as the rig. Cut the 50 mm scale bar and one D-hole first if you can.
