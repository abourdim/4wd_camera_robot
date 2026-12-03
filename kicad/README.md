# New 4WD camera robot: schematic and placement check (draft 0.1)

Generated from `new_robot_spec.html` draft 0.26. This is a **placement check only**: there is no routing and no zones yet.

## Files

| File | What |
|---|---|
| `new_robot.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 9 project (file formats of KiCad 9.0; opens in 9.0.x and later) |
| `new_robot_schematic.pdf` | Schematic, one A0 sheet: a framed section per function, and inside it a dashed box with a title for each circuit group |
| `new_robot_bom.csv` | BOM grouped by value, with `LCSC`, `LCSC status` (ok = checked, check = proposed) and `MPN / note` |
| `render_top.png`, `render_bottom.png`, `render_iso.png` | 3D renders |
| `erc.rpt`, `drc.rpt` | Check reports |
| `kicad_parts/` | Project symbol library and footprint library `new_robot` (copies from v5.2/v8, plus generated hand-solder variants), plus 3D models |
| `_generator/` | Python scripts that rebuild everything: `circuit.py` (the circuit), `gen_fp.py`, `gen_sch.py`, `gen_pcb.py`, with `silk.py` (reference placement) and `silkclip.py` (footprint silk kept off pads) (run with KiCad 9 python; they read the KiCad 9.0 symbol and footprint libraries) |

## Check results

- **ERC: 0 violations** (250 parts).
- **DRC: no errors** apart from the unrouted connections. Warnings left: edge-mounted parts' silk outlines past the board edge (bumper levers, slide switch, USB-C) and the bumpers' small NO/NC/COM labels.
- **499 unconnected pads**: expected, because nothing is routed.
- **Schematic drawing:** GND, +3V3, VSYS and VBUS are power symbols. A 2-pin part whose net goes only to one other pin is drawn touching that pin (47 of them: LED + resistor in the rings, CC resistors, PROG, decoupling of V3/REF and so on), so those nets need no label. Inside each dashed box the pins of a net are joined by real wires (a grid router in `_generator/route.py`: 2.54 mm grid, never over a pin, body or label, crossings only at right angles; 322 wires, 22 junctions). A label stays where a net leaves its box, on nets with a PWR_FLAG, and on the 16 pins the router could not reach. Labels: about 870 at first, now 270.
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

1. **The ESP32-CAM header has no EN (reset) pin.** The CH340C auto-reset and the RESET button go to pad J1 ("EN wire"), which needs a wire to the module's reset. Auto-boot (IO0) works without it. Resetting by cutting the 3.3 V rail was checked and rejected: the CH340C and the TCA9535 (power hold) run from that rail, so USB would drop and the robot would turn off on battery.
2. **The 18650 holder does not fit lengthwise.** An N20 with its gearbox is 29 mm long. With the wheels just outside the 84 mm board, only 68 mm is free between the front and rear motors, and the holder is 77.6 mm. Crosswise between the motor pairs it fits (y 72–93, about 3.5 mm from the rear brackets).
3. **The ring LED leads sit over the motors.** In each ring, 6 of the 8 LEDs (24 in total) have their through-hole leads above a motor body or bracket. Trim the leads flush, move the rings inwards, or use SMD LEDs.
4. **Parts under the ESP32-CAM.** Only passives and the 2 auto-reset transistors sit between the module's header rows: the ESP32 pull-ups, battery divider, I²C switch pull-ups and 5 of the 8 FR ring resistors. They are SMD and lower than the 8.5 mm sockets, but cannot be reached once the module is plugged in. The CH340C (U2) moved to the right column (77.65, 57.5), between the Qwiic socket and the FR motor pads; J10 moved up 1.5 mm to make room. Its USB lines now run about 70 mm from J2 at the rear: route them as a pair.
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
