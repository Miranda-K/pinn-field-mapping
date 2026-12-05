# Hardware parts list (Stage 2 rig + Stage 3 gantry)
 
Updated 2026-12-05. The board design behind this list is in the "Sensor PCB design plan" doc. Prices are DigiKey.ca CAD from the cart on 2026-12-05.
 
## How the pieces fit
 
- A **coil** (the field source) sits under the measurement grid. A custom "rig controller" board holds its current steady and flips it between +I and −I.
- A **3-axis magnetometer** (MLX90393) sits at the end of a 40 cm STEMMA QT cable, about 30 cm from the board, so nothing on the board disturbs the field it measures.
- A **Seeed XIAO ESP32-S3** on the board reads the sensor and talks to the laptop over USB.
- The **gantry** (Stage 3, on hold) has its own GRBL controller. Python on the laptop sends it G-code, waits, then asks the XIAO for a reading.
## Already have
 
- Adafruit MLX90393 breakout (4022), bought from DigiKey.ca
- Small neodymium disc magnets, nylon screws
- At home (Toronto, from Dec 15): Arduino kit with breadboard, jumper wires, button, LEDs, common resistors
- Access to: flux pen, multimeter
## Ordered 2026-12-05 (DigiKey.ca, one order, free shipping over C$100)
 
| Block | Part | Mfr # | Qty | Why |
| --- | --- | --- | --- | --- |
| Controller | Seeed XIAO ESP32-S3 | 113991114 | 2 | Native USB, 11 GPIO, socketable. 1 spare. |
| Controller | 7-pin female header (straight) | PPPC071LFBN-RC | 2 | Socket so the XIAO can be pulled out |
| Sensor | Adafruit MLX90393 breakout | 4022 | 1 | Spare sensor; or a reference sensor later if drift shows up |
| Sensor | STEMMA QT cable, 400 mm | Adafruit 5385 | 2 | Sensor to board. 1 spare. |
| Sensor | JST SH 4-pin socket (SMD) | SM04B-SRSS-TB | 3 | STEMMA QT port on the PCB. 2 spares, it's tiny. |
| Current monitor | INA219 breakout | Adafruit 904 | 1 | Logs the real coil current over I²C |
| Coil driver | MCP6002 op-amp, DIP-8 | MCP6002-I/P | 3 | Constant-current feedback loop. 2 spares. |
| Coil driver | DIP-8 socket | A 08-LC-TT | 1 | |
| Coil driver | IRLZ44N logic-level MOSFET, TO-220 | IRLZ44NPBF | 1 | Burns off ~1.8 W at 0.5 A |
| Coil driver | TO-220 heatsink | 507302B00000G | 1 | |
| Coil driver | 1 Ω 2 W resistor | FMP200JR-52-1R | 1 | Current sense: 1 V per amp |
| Reversal | DPDT relay, 5 V coil | G5V-2-H DC5 | 1 | Swaps the coil leads for ±I |
| Reversal | 2N7000 MOSFET | 2N7000 | 2 | Relay driver. 1 spare. |
| Reversal | 1N4148 diode | 1N4148 | 2 | Flyback diode across the relay coil. 1 spare. |
| Power in | USB-C breakout | Adafruit 4090 | 1 | Coil power from a 5 V ≥2 A phone charger |
| Power in | Resettable fuse, 1.35 A hold | RXEF135 | 1 | Cuts current on a short, resets when cool |
| Coil out | 2-pin screw terminal, 5 mm | 1935161 | 1 | Coil leads |
| Passives | 100 nF ceramic capacitor | FG28X7R1H104KNT06 | 10 | Decoupling, one per chip |
| Passives | 10 µF electrolytic capacitor | ECA-1HM100 | 5 | Bulk decoupling, setpoint filter |
| Passives | 1 nF C0G capacitor | FG28C0G1H102JNT06 | 2 | Op-amp loop compensation if it oscillates |
| Passives | 4.7 kΩ and 100 Ω resistors | CF14JT4K70, CF14JT100R | 5 each | Setpoint divider, I²C pull-ups, MOSFET gate |
| Prototyping | Solderable breadboard (breadboard layout) | DKS-SOLDERBREAD-02 | 2 | Perfboard step if the breadboard is too flaky |
| Extra | 10 kΩ NTC thermistor | NTCLE100E3103JB0 | 2 | Optional coil temperature logging |
 
## Still to get
 
- **Magnet wire**, 26 AWG (0.4 mm), at least 15 m. The example coil uses about 12.6 m. DigiKey only sells big spools; AliExpress (about C$2) or a small spool locally.
- **PCB**, ordered from a board maker (e.g. JLCPCB) once the KiCad design is done.
- From the Arduino kit: button, 2 LEDs, 220 Ω (LEDs), 1 kΩ, 10 kΩ resistors.
## What changed from the 2026-11-19 plan
 
- **QT Py → XIAO ESP32-S3.** The QT Py ESP32-S3 was out of stock in Canada. The XIAO has the same footprint, and the board brings its own STEMMA QT port.
- **Bench supply → constant-current driver on the board.** Saves C$54 and the current stays fixed as the coil warms up.
- **H-bridge → relay.** The current driver's sense resistor must sit where the coil current returns to ground, and most small H-bridge chips need that pin tied straight to ground.
- **No reference sensor.** The ±I readings are seconds apart, so the flip already cancels background drift.
## Sensor choice: MLX90393 over TLV493D
 
- TLV493D (Adafruit 4366) measures up to ±130 mT with 12-bit data, roughly 0.1 mT per count. Too coarse for a weak coil.
- MLX90393 resolves about 0.16 to 0.8 µT per count on X/Y (SparkFun hookup guide, gain tables), around 100× finer.
- Rough check for a 100-turn, 2 cm radius coil at 0.5 A (on-axis Biot-Savart): about 268 µT at 3 cm, 80 µT at 5 cm, 12 µT at 10 cm. Earth's field is about 50 µT.
- That coil is about 12.6 m of 0.4 mm wire, about 1.7 Ω, so 0.5 A needs under 1 V and about 0.4 W.
## Design rules (physics)
 
- **Keep ferrous metal, motors and the rig board far from the sensor.** Any field made by coil current on the board flips with ±I, so the subtraction can't remove it. Run coil current out and back on side-by-side traces and twist the coil leads.
- **Reverse the coil current to cancel the background.** (B₊ − B₋) / 2 is the coil field alone; Earth's field and the gantry's field cancel.
- **Motors off while reading** (Stage 3). Stepper drive current makes its own field.
- **Average many samples per point.** The Hackaday build got point-to-point variation down to about 0.1 µT by averaging about 64 samples.
## Gantry options (Stage 3, on hold for cost)
 
| Option | Price | Notes |
| --- | --- | --- |
| **A. Assembled XY pen plotter, GRBL on ESP32** | C$98.38 + C$38.04 shipping | [AliExpress](https://www.aliexpress.com/item/1005007462361592.html). Working area not listed; check the manual. |
| B. A4 XY plotter kit, Arduino + CNC shield, GRBL | C$151.69 + C$84.50 shipping | [AliExpress](https://www.aliexpress.com/item/1005012942790484.html) |
| C. Mini CoreXY drawbot kit, GRBL | C$67.99 | [AliExpress](https://www.aliexpress.com/item/1005005620634751.html). Small area. |
| D. Used 3D printer (e.g. Ender 3, Marlin) | varies | Gives a Z axis too. Avoid magnetic bed sheets. |
 
Prices checked 2026-11-19.
 
## Sources
 
- [Adafruit MLX90393](https://www.adafruit.com/product/4022), [Adafruit TLV493D](https://www.adafruit.com/product/4366)
- [SparkFun MLX90393 hookup guide](https://learn.sparkfun.com/tutorials/qwiic-magnetometer-mlx90393-hookup-guide) (resolution tables)
- [Hackaday: measuring magnetic fields in a volume](https://hackaday.io/project/5030/log/16020-measuring-magnetic-fields-in-a-volume)
- [PhysicsForums: will motors and metal frame interfere?](https://physicsforums.com/threads/measuring-magnetic-fields-will-motors-and-metal-frame-interfere.715141)
 