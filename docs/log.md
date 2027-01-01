# Lab log

Control K + V to view preview (VS code)

## 2027-01-01: Laid out the rig board & ordered it from JLCPCB

Placed and routed the rig board in KiCad (`hardware/rig-board/rig-board.kicad_pcb`), got DRC to 0 errors and ordered 5 boards from JLCPCB (2 layers, purple).

- Placement: drew a 10 × 19 mm box to check Q1's heatsink fits, turned J1/J2 so their cables come in from the edge, and moved parts next to what they work with (C5 by the op-amp, Q2 + R10 by the relay, J5 to the edge).
- Routing: coil wires are 1 mm using a Power net class. They stayed thin at first because KiCad puts a `/` in front of label nets (`/COIL_SINK`). Added a GND fill on the bottom layer, plus a via for J2's surface-mount GND pad.
- Last fixes: Q2's pins were too close for the Power clearance (switched to the wide TO-92 footprint), and my first upload showed "0 layers" because the gerbers weren't in the zip.

Next: buy magnet wire, magnets and 4.7k resistors while it ships, then check +5V polarity with a multimeter before fitting the XIAO and op-amp.

## 2026-12-26: First magnet test, sensor noise & noise model

Recorded the sensor sitting still near the laptop, ~1 m away, ~50 cm away and flipped (`measurements/`), got the stats w/ `scripts/analyze_static_noise.py`, then wrote the noise model (`src/pinnfield/noise.py`). Also ran the first real sensor test: moved a magnet from 30 to 140 mm away along +X, averaging 64 readings per point (`firmware/mlx90393_test_magnets/`, data in `measurements/2026-12-26-first-sensor-test.csv`).

- Jitter per reading (sigma) is about 0.45 µT on X and Y, 0.67 on Z, and basically the same near the laptop and 1 m away. These replace the 1 µT placeholder. Averaging 100 readings only gets Z to 0.11-0.14 µT, not the ideal 0.07, because of slow drift.
- Flipping the board changed the total field a lot, so the sensor has a big offset of its own (±I cancels it). It also kept drifting after I touched it, so on the rig I should let it settle before reading.
- The magnet's field drops off like 1/r³, as it should for a small magnet: the fitted slope is -3.09 from 40 to 100 mm (theory is -3). At 30 mm it reads below the line, and past ~120 mm the signal is too small to trust.

![Bz vs. distance from the magnet](img/bz-vs-distance.svg)

Next: pick a realistic position error for the noise model (still a guess), then the GP baseline.


## 2026-12-25: Finished the schematic, footprints & checked my parts
 
Finished the relay, UI and thermistor blocks, ERC came back clean, and I assigned a footprint to every part. Also checked my DigiKey packing slip against the parts list.
 
- Changed the pin map: SCL moved from D5 to D3 (D5 read stuck low on the breadboard), SDA stays on D4, thermistor on D10.
- The order had no 4.7k resistors and my kit only has 220, 1k and 10k, so I added R5B in series with R5. If I find 4.7k parts, R5B is a wire link; if not, R4 = 10k and R5B = 1k (about 0.55 A max).
- Checked footprints against datasheets (R3's body size, capacitor lead spacing, fuse spacing, the 12 mm button, the Phoenix 5.0 mm coil terminal).
 
Next: PCB layout.

## 2026-12-23: Drawing the rig board schematic in KiCad
 
Started the rig board schematic (`hardware/rig-board/rig-board.kicad_sch`) and split it into blocks: power in, XIAO, sensor + current monitor, coil driver, relay, UI, thermistor.
 
- Finished the power, XIAO, sensor + INA219 and coil driver blocks. Mistakes I fixed: INA219 pins shifted by one (no GND), using the op-amp's B half instead of A, and C3/C4 left unconnected. Also learned a symbol is just a box of pins (the XIAO's has all 25 pads) and the footprint is picked separately.
- Simulated the coil driver in Falstad (`firmware/coil-driver-falstad.txt`). At 50% PWM it settles at 283 mA, close to the ~289 mA I expected, and changing the coil's resistance doesn't change the current.
 
Next: lost the magnets :( so the bench-test jig waits until I find them. Meanwhile, finish the relay, UI and thermistor blocks, run ERC, then assign footprints.
 
## 2026-12-22: Sensor working! Debugging I²C
 
Got the MLX90393 reading X, Y, Z on the breadboard (`firmware/mlx90393_read/`). It took two fixes, written up in `docs/learning-notes.md`.
 
- SCL on D5 was stuck at 0, so the bus timed out (code 5). Moving SCL to D3 fixed it: `Wire.begin(5, 4)`. I never found out why D5 is stuck.
- The sensor answers at 0x18, not the 0x0C in Adafruit's examples, so it's now `begin_I2C(0x18)`. Wrote a diagnostic sketch and a scanner that tries every pin pair to find this.
- Multimeter lessons: under 1 Ω means connected, OL means not. The ~19 kΩ between SDA and SCL is just the two pull-ups, not a short.
 
Next: start the rig board schematic in KiCad.

## 2026-12-16: First circuit, soldering header pins & first sensor test
 
Built the first test circuit on the breadboard: XIAO ESP32-S3 + MLX90393 breakout, wired with jumpers (VIN→3V3, GND→GND, SDA→D4, SCL→D5). The XIAO has no STEMMA QT port, so I used the header pins.
 
- First time soldering header pins. The iron has to fully heat up, and the pin and pad need to be hot before the solder will melt onto them. Solder touched to the tip just balls up.
- Set up Arduino IDE (ESP32 board package, XIAO_ESP32S3, Adafruit MLX90393 library) and uploaded the test code. Output shows in Serial Monitor at 115200.
- Sensor's power light is on and the wiring is correct, but it still says "Sensor not found".
 
Next: update the code and keep debugging.
 

## 2026-12-05: Designed the rig board & ordered parts
 
Picked the ESP32 (Seeed XIAO ESP32-S3), planned a "rig controller" board around it, and ordered everything in one DigiKey.ca order (about C$102 + HST, free shipping over C$100).
 
- The board holds the coil current steady (op-amp + MOSFET + 1 Ω sense resistor), flips it ±I with a relay, and logs the real current with an INA219. Used a relay instead of an H-bridge because small H-bridge chips need their ground pin straight to ground, which is exactly where the sense resistor has to go.
- Dropped the second "reference" sensor. The +I and −I readings are only seconds apart, so the flip already cancels background drift. Bought a spare MLX90393 instead in case one dies.
- Coil gets its own power from a USB-C phone charger (laptop USB only gives ~0.5 A, coil alone wants ~0.5 A). Board sits ~30 cm from the sensor on a 40 cm cable, since any field from coil current on the board flips with ±I and the subtraction can't remove it.
Next: get magnet wire, finish Stage 1 sim, first sensor test with my Arduino kit's breadboard after Dec 15.
 
## 2026-12-3: Understanding electrical components
https://www.falstad.com/circuit/ 

## 2026-12-1: What the noise model has to do & hardware parts arrived
- Worked on visual dissection of noise model, and what the noise model must do: creates random error for simulation, so that fake readings awre wrong in same way real readings will be. 
- 2 kinds of error: Chip jitter (reading wobbles even when probe doesn't move), Position error (probe isn't in precise position).
- Position error has to go in before computing the field, not added on after. Its size depends on how steep the field is, so it's huge near the coil and tiny far away.
- In the explorer, 1 mm off near my coil ≈ 13 µT vs a 1 µT placeholder for sensor noise. Placement might matter more than the sensor. (Explorer estimate, not from my code yet.)
- Also, Magnetometer arrived!

## 2026-11-20: Planning the hardware, gantry is now a real goal
 
Started the mechanical side in parallel with the code since parts take a while to ship. Made the gantry a real goal instead of a stretch, wrote a parts list (`hardware/parts-list.md`) and drew a block diagram + mechanical sketch for the Stage 2 rig and Stage 3 gantry.
![Stage 2 Rig](img/stage2-mechanical-sketch.png)
![Stage 3 Gantry](img/stage3-mechanical-sketch.png)

- Picked the MLX90393 over the TLV493D. The TLV's ~0.1 mT/step is too coarse, since a small coil only gives ~80 µT at 5 cm.
- Full gantry setup came to ~C$200 (searching on Aliexpress for gantries), so I'm only buying the sensor + board for now. Adafruit shipping to Canada is $17, so planning to look at DigiKey.ca ($12 shipping) for the sensor and checking RidgidWare first for ESP32, cable, nylon screws, and copper wire. A used 3D printer could work as the gantry later.
- Flipping the coil current (+I/−I) and subtracting cancels Earth's field and the gantry's own field. Learned what all the arrows mean (I²C, G-code, GRBL, step/dir) in `docs/learning-notes.md`.
Next: check RidgidWare, order the MLX90393, finish the mechanical sketch, add both diagrams to the README.

## 2026-11-19: First code, Biot-Savart loop simulator & Parts research

Cleared up vector sizes in a layer, read up on Biot-Savart (notes + OpenStax figure in `docs/learning-notes.md`), then built my first real code: a simulator for the field of a single wire loop (`src/pinnfield/biot_savart.py`) with tests in `tests/test_biot_savart.py`.

- In z = Wx + b, b is a vector (1 bias per node). Wx + b is affine, and the activation is deliberately nonlinear, otherwise stacked layers collapse into 1 matrix.
- The simulator chops the loop into 1000 straight pieces and adds up each piece's field. The only exact answer to check against is on the loop's axis, so the tests compare to that.
- All 5 tests pass!: centre field, on-axis Bz, zero sideways field on axis, error shrinking with more pieces, chunking giving the same answer.
- A 5 cm, 1 A loop gives about 12.6 µT at the centre, weaker than Earth's field (~50 µT), which matters for picking a source and sensor in Stage 2. The field blows up on the wire itself, so measurement points have to stay away from the coil, the same rule the PINN needs anyway.

Required! parts to get:
- Adafruit: MLX90393 sensor, ESP32-S3 Dev Board (Check old inventory?), STEMMA QT / Qwiic JST SH 4-Pin Cable
    - OR sensor from DigiKey, Board & Cable from Pishop
- Nylon M3 Screws (Rigidware)
- Small neodymium disc magnets (from Dad)

Next: noise model (sensor noise + probe position error).


## 2026-11-18: How neural networks learn

Watched an intro video on how neural networks learn and reminded me of a polynomial-fitting activity from lin alg (notes in `docs/learning-notes.md`, diagram in `docs/img/`).

- Computing and learning are 2 separate steps. Each layer computes f(Wx + b), then gradient descent nudges W and b downhill on the error.
- The polynomial activity is the same matrix-vector product as a layer, but solved exactly with A⁻¹b.
- To make it a PINN specifically, I mostly change the error: data error + λ × physics error.

Next: 3Blue1Brown chapter 3 (backprop), then start the Biot-Savart generator.
 
## 2026-11-15: Neural networks and Hall sensors
 
Watched 3Blue1Brown's *But what is a neural network?* and read up on Hall sensors (notes in `docs/learning-notes.md`).
 
- A network is one big function. Each layer is a matrix times a vector, plus a bias, through an activation. My PINN needs a smooth activation (tanh or sine), since ReLU's second derivative is zero.
- A Hall sensor reads B from the sideways voltage a field creates in a current-carrying strip. Readings need calibration and background subtraction.
- Seeing my linear algebra class show up was a surprise. It's always felt like pure theory, and seeing it used for something real makes me want to learn more.
Next: 3Blue1Brown chapters 2-3 and the divergence and curl video.
 
## 2026-11-14: Project kickoff
 
Picked the project and wrote the PRD (`docs/PRD.md`) and first README.
 
- Staged plan with go/no-go gates. Stage 1 is simulation only, done by Dec 5-10 before co-op postings open.
- No results yet.
Next: Biot-Savart generator for a single circular coil, checked against the analytic on-axis field.
 