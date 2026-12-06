# 4WD camera robot (4wd_camera_robot): schematic and routed board (v0)

Generated from `new_robot_spec.html` draft 0.26. The board is **routed**: every net is connected (Freerouting plus scripted fixes), with GND pours on both layers and stitching vias.

## Files

| File | What |
|---|---|
| `4wd_camera_robot.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 9 project (file formats of KiCad 9.0; opens in 9.0.x and later) |
| `4wd_camera_robot_schematic.pdf` | Schematic, one A0 sheet: a framed section per function, and inside it a dashed box with a title for each circuit group |
| `4wd_camera_robot_bom.csv` | BOM grouped by value, with `LCSC`, `LCSC status` (ok = checked, check = proposed) and `MPN / note` |
| `renders/routed_top.png`, `renders/routed_bottom.png` | 3D renders of the routed board (`renders/` also holds module and charge-port views) |
| `erc.rpt`, `drc.rpt` | Check reports |
| `kicad_parts/` | Project symbol library and footprint library `4wd_camera_robot` (copies from v5.2/v8, plus generated hand-solder variants), plus 3D models |
| `_generator/` | Python scripts that rebuild everything: `circuit.py` (the circuit), `gen_fp.py`, `gen_sch.py`, `gen_pcb.py`, with `place_opt.py` (placement optimiser), `fill_zones.py` (GND pour fill), `silk.py` (reference placement) and `silkclip.py` (footprint silk kept off pads) (run with KiCad 9 python; they read the KiCad 9.0 symbol and footprint libraries) |

## Check results

- **ERC: 0 violations** (250 parts).
- **DRC (with schematic parity): 2 errors, 0 unconnected pads.** The 2 errors are the accepted courtyard overlaps J7/D8 and J8/D23. 143 warnings: silkscreen (over copper, overlapping, past the board edge), text height, and 8 dangling track or via stubs.
- **Schematic drawing:** GND, +3V3, VSYS and VBUS are power symbols. A 2-pin part whose net goes only to one other pin is drawn touching that pin (47 of them: LED + resistor in the rings, CC resistors, PROG, decoupling of V3/REF and so on), so those nets need no label. Inside each dashed box the pins of a net are joined by real wires (a grid router in `_generator/route.py`: 2.54 mm grid, never over a pin, body or label, crossings only at right angles; 322 wires, 22 junctions). A label stays where a net leaves its box, on nets with a PWR_FLAG, and on the 16 pins the router could not reach. Labels: about 870 at first, now 270.
- **Schematic texts:** every visible reference and value is placed by script (`_generator/textfit.py`) where it overlaps no wire, label, symbol or other text; 19 power-symbol names in tight spots take the spot with the least overlap.
- **Placement optimised for routing:** connectors, switches, modules, LED rings and other mechanical parts stay where they are. `_generator/place_opt.py` places everything else: the 146 small parts (resistors, capacitors, diodes, SOT-23 transistors), the 16 SMD ICs and the PWM header J4. It uses simulated annealing (3 million moves, fixed seed, so the result repeats), then a polish pass where each small part tries every spot within 8 mm of where it is and 5 mm of the pads it connects to. Moves are:
  - a small part moved, turned or swapped with a twin;
  - an IC turned, nudged, or sent on a long jump;
  - an IC with its own group's small parts moved or turned as one block, so its decoupling and pull-ups stay with it.

  The cost is the ratsnest length:
  - GND is left out, since it goes to the plane through a via.
  - A signal net counts its spanning tree on each board; the IDC cable between the boards is not counted.
  - Nets where length matters weigh more: USB D+/D- x8, buck-boost switch nodes BB_L1/BB_L2 x5, charger and battery nets and motor outputs x2.
  - For VSYS and +3V3, each part counts its distance to its own group's IC supply pin.
  - A capacitor to GND counts x6 its distance to the IC pin it serves, on any net (supply, charger input, reference).

  Every part keeps 0.45 mm between courtyards for tracks and vias, stays off the ESP32-CAM outline except the area between its header rows, and stays clear of through-hole pads. U2 (CH340C) starts by the USB-C data port, so the USB pair stays short and the slow UART lines take the long run to the module. U7 (PCA #1) starts under the module, between the PWM header and the motor drivers. The ESP32-CAM decoupling C1/C2 is fixed next to the module's 3V3 pin.

  Result, counted without the cable: ratsnest 7167 -> 5418 mm (-24 %), crossings 1820 -> 1013 (-44 %), with no courtyard overlaps. The 8-pin PWM header J4 moves too, but stays in front of the 18650 holder (its pins go through the board).
- **Pin swaps for routing:** `gen_pcb.py` with `OPT_SWAP=1` also lets the optimiser exchange the nets of equivalent pins: PCA9685 #1 channels 0-7 (motor inputs) and 8-15 (PWM header), all 16 channels of PCA9685 #2 and #3 (rings), the 16 TCA9535 I/Os, the 8 ADS7830 inputs, and sensor-bar cable pins 5-13 (J13 and J14 alike). The result is `_generator/pinswap.json`; `circuit.py` applies it, so the schematic, the board and the netlist agree (ERC 0, schematic parity 0). PWM header nets are named after the PCA #1 channel that drives them. The pin tables are in the spec (section 6, "Pin assignments"); firmware must use them. `_generator/run_all.sh swap` reruns the search and rebuilds everything; `run_all.sh` alone rebuilds with the current pins.
- **NeoPixel chain** now runs ring by ring (top FL, bottom FL, bottom FR, top FR, top RR, bottom RR, bottom RL, top RL): about 200 mm of data track instead of about 400 mm.
- **Placement review** (`_generator/review.py`, closest pad to pad):
  - USB: U2 to U3 3.0 mm (was 78 mm); U3 to J2 2.8 mm.
  - Power: buck-boost U6 to L1 3.8 mm; protection U5 to U4 7.5 mm.
  - Motor drivers to their connectors: 2.8-10.1 mm.
  - Decoupling capacitors sit within 4 mm of their IC's pin (the charger input C4 included), except C1 at the ESP32-CAM (4.5 mm: the module's supply pin is on its header) and C10 at U6 (6.7 mm).
  - Left for routing:
    - the charger input: U4 is 22 mm from the charge port J18; the VBUS trace from both USB ports should be wide;
    - J4 (PWM header) to U7 (PCA #1): about 320 mm of ratsnest for the 8 lines (was 363 mm). U7 ends up on the left, between J4 and the motor drivers it also drives;
    - the sensor-bar cable to U10/U11, now in a matching pin order.
- **GND planes:** a GND pour on F.Cu and B.Cu of the main board and of the sensor bar (0.3 mm clearance, thermal reliefs, 0.25 mm minimum width), filled by `_generator/fill_zones.py`, which also joins solid any GND pad left with fewer than 2 thermal spokes (the USB-C GND pads and C14). A no-copper rule area keeps both layers clear under the ESP32-CAM antenna end (28.5–55.5 × 22–29 mm). The exposed pads of U6 (TPS63001) and U4 (TP4056) and their vias join the plane solid, for heat. With the pours, the unrouted count drops from 499 to 448.
- **Schematic parity: 0 issues**, warnings included. Net names (`/NAME` for labels; `GND`, `+3V3`, `VSYS`, `VBUS` for power symbols; KiCad's own name for nets drawn pin to pin), unconnected-pin nets and footprint library names match the schematic, so *Update PCB from Schematic* changes nothing.
- **Silkscreen:** references are 0.6 mm (as on v5.1), each placed by script where it touches no pad, silk line or other label. Values are on the fab layer, and the ESP32-CAM outline is on F.Fab because it would cross the parts under the module. What remains are the edge-mounted parts' own outlines running past the board edge (OLED sockets, USB-C, bumpers, slide switch) and the bumpers' small NO/NC/COM pin labels.

## Hand-solder footprints

- **Passives and LEDs:** 0805 `_HandSolder`.
- **Small transistors and chips:** SOT-23 / SOT-23-6 `_Handsoldering`.
- **Driver, charger, USB-serial:** so-8, ESOP-8 and SOIC-16 `_HandSolder`.
- **Made for this board** (pads 0.7–0.9 mm longer outward):
  - TSSOP-16/24/28 (ADS7830, PCA9546A, TCA9535, PCA9685);
  - VSON-10 (TPS63001), with the 4 thermal-pad vias enlarged to 0.3 mm drill / 0.6 mm pad;
  - USB-C 16P;
  - JST-SH.
- **Through-hole:** everything else.

## Design findings

1. **The ESP32-CAM header has no EN (reset) pin.** EN is not used: the RESET button SW1, the EN wire pad J1, the auto-reset transistor and the EN pull-up are removed. The CH340C still pulls IO0 low through one MMBT3904 for boot mode; flashing then needs a power cycle (or the module's own reset). BOOT keeps the reference SW2. Resetting by cutting the 3.3 V rail was checked and rejected: the CH340C and the TCA9535 (power hold) run from that rail, so USB would drop and the robot would turn off on battery.
2. **The 18650 holder does not fit lengthwise.** An N20 with its gearbox is 29 mm long. With the wheels just outside the 84 mm board, only 68 mm is free between the front and rear motors, and the holder is 77.6 mm. Crosswise between the motor pairs it fits (y 72–93, about 3.5 mm from the rear brackets).
3. **The ring LED leads sit over the motors.** In each ring, 6 of the 8 LEDs (24 in total) have their through-hole leads above a motor body or bracket. Trim the leads flush, move the rings inwards, or use SMD LEDs.
4. **Parts under the ESP32-CAM.** Only passives and the auto-boot transistor may sit between the module's header rows: the ESP32 pull-ups, battery divider, I²C switch pull-ups and 5 of the 8 FR ring resistors. They are SMD and lower than the 8.5 mm sockets, but cannot be reached once the module is plugged in. The CH340C (U2) moved to the right column (77.65, 57.5), between the Qwiic socket and the FR motor pads; J10 moved up 1.5 mm to make room. Its USB lines now run about 70 mm from J2 at the rear: route them as a pair.
5. **The TPS63001 is leadless (VSON-10).** Even with longer pads, its thermal pad needs hot air, a hot plate, or soldering through the back vias. It is the only part like this.
6. **Battery protection uses 2 × AO3400A instead of FS8205A**, as on v5.2: SOT-23 is easier to hand-solder. FS8205A (C2830320, SOT-23-6) is a drop-in alternative.
7. **CH340C V3 is tied to 3.3 V through a 0 Ω resistor.** This keeps ERC clean; the circuit is the same as a direct link.
8. **Motor wires solder to 2-pin pads** next to each driver, as the spec says. The in-stock MX128 terminal (C5188442) also fits the 2.54 mm pitch.
9. **The rear centre is full.** Q3, Q4 and C7 spilled a little out of their zones, with no overlap. Any extra part there needs room taken from somewhere else.
10. **The IMU socket is the v8 footprint (module standing up).** The spec says the module lies flat with an M3 screw; decide which one.
11. **Both OLEDs stay at 0x3C behind a PCA9546A I²C switch (U21, 0x70).** Left OLED on channel 0, right on channel 1, channels 2 and 3 spare. Each used channel has 4.7 kΩ pull-ups; the reset pin has a 10 kΩ pull-up. U21 sits at the front next to the right OLED (J7), so the two OLED buses are short; 3 FR ring resistors stay beside it. Its pull-ups and 100 nF go under the ESP32-CAM with the other small parts. The firmware selects a channel (0x01 or 0x02 to address 0x70) before drawing on a display.
12. **3D models.** The ESP32-CAM model now sits 8.5 mm up on its two 1 × 8 female headers (both shown). The USB-C (HRO TYPE-C-31-M-12) uses a project copy of the model, because KiCad's library has none for it. The 12 mm power button (SW5) uses the Würth 430476085716 footprint, which has the same pins as the KiCad SW_PUSH-12mm and a 3D model.
13. **Rear edge, left.** The battery connector J3 (JST-PH, side entry) used to open straight onto the slide switch SW6, so a plug could not go in. J3 moved to (19.1, 125.2) with its opening at the rear edge, and the M3 hole H3 moved to (28.5, 114.5) to make room. SW5 moved 0.4 mm right, clear of the USB-C, and H4 moved to (66.8, 126); later to (55.6, 110.8), see 17.
14. **Front edge.** The OLED right-angle sockets J6/J7 now open forward, with their mouths 0.25 mm inside the front edge, at x 27.5 and 56.5 (29 mm apart, for 27.3 mm modules). Each module stands upright just in front of the board, pins at the bottom, picture turned 180° in firmware. Seen from the front the module pins read SDA, SCL, VCC, GND, so socket pin 1 (the robot's right end of each socket) is SDA. The front bumpers SW7/SW8 are turned 180° so their pins are on the board and the lever reaches forward past the edge, like the rear ones. The FL ring resistors, the I²C switch U21 and the bumper capacitors moved back a little to make room.
15. **Motors moved out, as on v5.2.** The N20 bracket screws (2 × M2, 18 mm apart across the motor) landed on ring LEDs. Each motor now sits 5.5 mm further out: bracket centre 3.9 mm from the side edge, front motors at y 22.25 and rear at y 107.75. The screws now pass beside each ring, about 0.2 mm clear of the LEDs and bumpers. The bracket footprint now has the 2 M2 holes (2.2 mm) and a courtyard circle for each screw head, so DRC checks them. Wheels are 6.5 mm outside the board: about 135 mm across the wheels, 85.5 mm wheelbase. Drivers U12/U13 moved back 1 mm.
16. **Bottom NeoPixels, as on v5.2.** Each ring-centre NeoPixel now has a second one on the bottom, centred under it and turned 180° (D44–D47, each with its own 100 nF on the bottom). Chain: top FL → FR → RR → RL, then bottom RL → RR → FR → FL. The motors run under the rings, so the bottom NeoPixels sit over the gearboxes: they light the floor around each motor, and their 1.6 mm height is close to the gearbox top. Check the gap on the prototype.
17. **Second USB-C, charge only (J18), as on v5.2.** HRO TYPE-C-31-M-17, 6 pins (VBUS, GND, CC1/CC2 with 5.1 kΩ), on the rear edge at x 29, right next to the data port J2 (both shells level with the edge). To make room, the slide switch SW6 moved to the right of the power button (68.7, 127) and the M3 hole H4 moved inward to (55.6, 110.8); H3 moved 0.5 mm up to (28.5, 114.0). Each USB-C feeds the charger input through its own B5819W Schottky, so two plugged-in sources never back-feed. The charger then sees about 4.5–4.6 V at 1 A, which is still enough for the TP4056 to reach 4.2 V. The rear 16-pin port stays for programming. LCSC C283540 is to check.
