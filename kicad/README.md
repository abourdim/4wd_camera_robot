# 4WD camera robot (4wd_camera_robot): KiCad project, v1

One 2-layer board, 84 × 130 mm, routed. Design intent and background are in the spec,
[../docs/4wd_camera_robot_spec.html](../docs/4wd_camera_robot_spec.html) (draft 0.27). The top-level
overview is [../README.md](../README.md).

## Files

| Path | What |
|---|---|
| `4wd_camera_robot.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 9 project. Open the `.kicad_pro` |
| `fp-lib-table`, `sym-lib-table` | Project library tables (`4wd_camera_robot` symbol and footprint libraries) |
| `kicad_parts/` | Project symbols, footprints (copies from v5.2/v8 plus hand-solder variants) and 3D models |
| `outputs/4wd_camera_robot_schematic.pdf` | Schematic, one A0 sheet: a framed section per function, a dashed box per circuit group |
| `outputs/4wd_camera_robot_bom.csv` | BOM grouped by value, with `LCSC`, `LCSC status` (ok = checked, check = proposed) and `MPN / note`. **Not yet refreshed for v1** (still lists the removed sensor-bar parts) |
| `outputs/4wd_camera_robot.net` | Netlist |
| `outputs/erc.rpt`, `outputs/drc.rpt` | Check reports |
| `outputs/renders/` | 3D renders: `routed_top.png`, `routed_bottom.png`, module and charge-port views |
| `scripts/` | Python scripts that generated the first schematic and board, plus helpers (see below) |

## What is on the board (v1)

| Function | Parts |
|---|---|
| Brain | ESP32-CAM (U1) on two 1 × 8 sockets, camera at the front |
| USB and programming | USB-C data port J3 (rear) → USBLC6-2SC6 (U2) → CH340C (U5); BOOT button SW1 on IO0. No EN pin on the ESP32-CAM header, so no reset or auto-boot: flashing needs a power cycle |
| Charging | Second USB-C J2 (charge only); each port feeds the TP4056 (U3) through its own B5819W; red CHG / green FULL LEDs |
| Battery | 1 × 18650 holder BT1 (bottom) or LiPo on J1 (JST-PH); DW01A (U4) + 2 × AO3400A protection |
| Power switching | Soft power button SW2 or slide switch SW3 (fit one); AO3401A P-FETs for reverse block, load sharing and the main switch; power hold from the XL9535 |
| 3.3 V | TPS63001 buck-boost (U6, VSON-10) with 1.5 µH L1 |
| Motors | 4 × N20 on brackets M3–M6; 4 × L9110S drivers (U14, U15, U17, U18); motor pads J5, J6, J10, J11. The 3D view shows 43 mm mecanum wheels (top rollers form an X seen from above: FL and RR hand A, FR and RL hand B); `scripts/set_mecanum.py plain` switches back to the plain wheels, `scripts/make_mecanum_wrl.py` rebuilds the models. Renders: `outputs/renders/render_mecanum_top.png`, `render_mecanum_iso.png` |
| PWM | PCA9685 (U8, 0x40): channels 0–7 drive the motors, 8–15 go to the PWM header J4 |
| I/O expander | XL9535 (U13, 0x20): bumpers, user buttons, IMU interrupt, power sense and hold, ToF XSHUT; interrupt to IO13 |
| ADC | ADS7830 (U7, 0x48): CH5 light sensor, CH6 battery voltage, CH7 system voltage, CH0–CH4 free |
| Light sensor | GL5528 LDR (R78) from 3V3 to CH5 with a 10k pull-down (R79) and 100 nF filter (C47). The ADS7830 uses its internal 2.5 V reference, so readings clip in bright light. R78 sits at (151.5, 56.5), with R79 and C47 just below it; the AIN5 track runs to U7 pin 6 |
| LED rings | 4 rings of 8 × 3 mm LEDs, each driven by its own PCF8574AM (U9–U12, 0x38–0x3B), 330 Ω per LED; LED → chip/pin map in [../docs/ring_channels.csv](../docs/ring_channels.csv) |
| NeoPixels | 8 × XL-5050RGBC-2812B: one at each ring centre on top, one under it on the bottom; data from IO12 |
| Displays | 2 × 0.96" OLED (J7 left, J8 right, both 0x3C) behind a PCA9546A I²C switch (U16, 0x71). J17 and J18 are spare vertical 1x4 sockets wired in parallel with J7 and J8, for mounting an OLED flat; fit one socket per side. They sit just in front of J7 and J8 and are routed to them; the VSYS track now runs in front of them. Their courtyards overlap J7 and J8 on purpose (fit one socket per side). |
| Sensors | 1 × VL53L0X time-of-flight on a right-angle socket at the front edge (J14, 0x29); GY-521 / MPU-6050 IMU (J9, 0x68); 4 × bumper micro switches (SW6–SW9) |
| User I/O | USER1/USER2 buttons (SW4, SW5), buzzer BZ1 on IO2 |
| Servos | 2 × SG90 in through-board cut-outs M1, M2; headers J12 (M1, PCA9685 ch 14) and J13 (M2, ch 15), spare headers J15 (ch 12) and J16 (ch 13); all also on J4; servo + is VSYS |

ESP32-CAM pins: IO14 SDA, IO15 SCL, IO13 XL9535 interrupt, IO12 NeoPixel data, IO2 buzzer, IO0 boot,
U0R/U0T to the CH340C. IO4 (flash LED) and IO16 (PSRAM) are left alone.

## Check results

- **ERC (8 December 2026): 0 violations.** One error is excluded on purpose: U1 pin 16 (`GND_3`) reaches GND
  only through solder jumper **JP1**, which is open by default, so ERC sees an undriven power pin. The exclusion
  and its comment are stored in `4wd_camera_robot.kicad_pro`.
- **DRC (8 December 2026, after placing the light sensor and routing the servo headers):
  0 errors, 0 schematic parity issues, 0 unconnected items** (light sensor moved and rerouted; servo headers
  J12, J13, J15 and J16 routed: PWM, VSYS and GND).
- **87 warnings**, all cosmetic: 33 silkscreen past the board edge (the edge-mounted parts' own outlines),
  26 silkscreen overlaps, 15 silkscreen over copper, 12 text-height warnings (the 0.5 mm NO/NC/COM labels on SW6–SW9) and one
  footprint-library note (H1).
- **Re-annotation (8 December 2026):** the schematic was re-annotated and the board follows it: VL53L0X J12 → J14,
  servo headers J13/J14 → J12/J13, SG90 cut-outs M5/M6 → M1/M2. The board-only N20 motor footprints moved from
  M1–M4 to M3–M6 (FL, FR, RL, RR) to stay unique.

## Routing

- **Net classes:** Power (BAT±, VIN, VBUS, VSYS, motor outputs) 0.8 mm, VSYS 0.6 mm, 3V3 0.4 mm, USB pair 0.3 mm,
  default 0.25 mm; clearance 0.2 mm; vias 0.6 mm / 0.3 mm drill. Board minimums 0.15 mm, copper to edge 0.5 mm.
- **How (re-routed 7 December 2026 after the placement rework):** Freerouting 2.6 from the command line
  (20 passes, optimizer off), then a second Freerouting pass that routed GND as tracks instead of relying on the
  pours, then a clearance-checked grid router for the last connections. 2714 track segments, 320 vias.
- **Chassis outline (7 December 2026):** Edge.Cuts imported from `chassis10.svg`. The bumper switches SW6–SW9
  sit on the four corner ears; SW6–SW9, C20/C21 and J2 were moved by hand to fit. BUMP_FL/FR/RL/RR run down the
  middle of each ear's 4 mm arm; USB_DM's bottom run was lifted above the rear-right notch. Ball caster CST1
  (W420 rhomboid on 2 × M3 × 6.5 mm standoffs) sits on the two chassis holes 40 mm apart at the front.
- **Placement changes made for routing:** L1 rotated 90° in place, so both pads face U6; R25/R26 (VSYS sense
  divider) moved up 0.7 mm to clear L1's courtyard.
- **U6 switch nodes:** hand-routed and locked. U6 pin 4 → L1 upper pad, pin 2 → L1 lower pad, 0.35 mm neck off the
  0.5 mm-pitch pins, then 0.8 mm.
- **USB-C VBUS (Net-(D1-A), J3 A4/B9 and A9/B4):** 0.4 mm, necking to 0.3 mm at the J3 pads, the widest that fits
  between the connector pins. Vias stay outside the pads and clear of J3's plastic pegs. Fine for charging
  current up to about 1.5 A.
- **BAT+:** the Q2/R7 end reaches the rest of BAT+ the long way round L1: 24.8 mm at 0.8 mm with 6 vias.
- **Board edge:** no copper within 0.5 mm of Edge.Cuts. Tracks Freerouting put closer were removed and re-routed
  inside a temporary keep-out.
- **GND:** pours on F.Cu and B.Cu plus GND tracks. Five GND pads where the pour could not fit 2 thermal spokes
  are set to a solid connection: J4 pin 10, J14 pin 2, R26 pin 2, SW6 pin 3, SW9 pin 3, U8 pin 14.
- **Antenna:** copper keep-out on both layers under the ESP32-CAM antenna, plus a board cut-out there.
- **Check by eye:** a few short necks remain where Freerouting narrowed a track to reach a fine-pitch pad
  (six default-class segments at 0.15–0.19 mm, short 3V3/VSYS stubs at 0.24 mm). Look at BAT+ around L1 and at
  the J3 VBUS necks before ordering.
- **Renders** in `outputs/renders/` show the old routing and still need regenerating.

### Ring LED colours

Car-style groups, angle clockwise from the front seen from above. Yellow is XL-302UYD (590 nm, the turn-signal
amber colour; there is no orange in the XL-302 3 mm range), red XL-302SURD (C2895470), yellow-green XL-302SYGD.
All three run at about 2 V, so they stay lit as the cell runs down; white, blue and pure green would not.

| Ring | Yellow: headlight / turn signal | Red: tail / brake | Yellow-green: status |
|---|---|---|---|
| FL | D20, D8, D21 (front), D17, D18 (left side) | – | D19, D10, D9 |
| FR | D16, D22, D15 (front), D23, D11 (right side) | – | D12, D13, D14 |
| RL | D43, D38 (left side) | D33, D32, D31 (rear) | D37, D39, D42 |
| RR | D35, D40 (right side) | D30, D29, D28 (rear) | D34, D36, D41 |

14 yellow, 6 red, 12 yellow-green. White headlights and blue status go on the ring-centre NeoPixels.

### Ring LED map (bit → LED → position)

Each ring is driven by one PCF8574AM, output low = LED on. The LED-to-bit assignment was permuted on the board to remove ratsnest crossings, so bit order is **not** the angular order; use this table in firmware. Angle is clockwise from the front of the robot, seen from above.

**FL ring (U10, front left)**

| bit | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| LED | D8 | D9 | D10 | D17 | D18 | D19 | D20 | D21 |
| angle | 346° | 166° | 121° | 211° | 256° | 76° | 301° | 31° |

**FR ring (U12, front right)**

| bit | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| LED | D11 | D12 | D13 | D14 | D15 | D16 | D22 | D23 |
| angle | 121° | 166° | 211° | 256° | 31° | 301° | 346° | 76° |

**RL ring (U9, rear left)**

| bit | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| LED | D31 | D32 | D33 | D37 | D38 | D39 | D42 | D43 |
| angle | 211° | 166° | 121° | 346° | 301° | 31° | 76° | 256° |

**RR ring (U11, rear right)**

| bit | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| LED | D28 | D29 | D30 | D34 | D35 | D36 | D40 | D41 |
| angle | 211° | 166° | 121° | 301° | 31° | 256° | 76° | 346° |

## Hand-solder footprints

- **Passives and LEDs:** 0805 `_HandSolder`.
- **Small transistors and chips:** SOT-23 / SOT-23-6 `_Handsoldering`.
- **Driver, charger, USB-serial:** so-8, ESOP-8 and SOIC-16 `_HandSolder`.
- **Made for this board** (pads 0.7–0.9 mm longer outward): TSSOP-16/24/28 (ADS7830, PCA9546A, XL9535,
  PCA9685); VSON-10 (TPS63001) with its thermal-pad vias enlarged to 0.3 mm drill / 0.6 mm pad; USB-C 16P; JST-SH.
- **Through-hole:** everything else.

## Design notes

1. **No EN pin on the ESP32-CAM header.** No reset button, no auto-reset, and (since v1) no auto-boot
   transistor either: CH340C DTR/RTS are left unconnected. To flash, hold BOOT (or let the tool wait) and power-cycle.
2. **I²C switch at 0x71.** U16's A0 is tied to 3.3 V so the PCA9546A does not answer at 0x70, the PCA9685
   all-call address. The firmware writes 0x01 (left OLED) or 0x02 (right OLED) to 0x71 before drawing.
3. **One VL53L0X** (range about 2 m, was 4 m with the VL53L1X). It keeps the default address 0x29; its XSHUT is on XL9535 P11, so the firmware can still
   reset it.
4. **18650 holder crosswise on the bottom,** between the front and rear motors; it does not fit lengthwise
   (an N20 with gearbox is 29 mm long).
5. **TPS63001 is leadless (VSON-10).** It needs hot air, a hot plate, or solder fed through the back vias.
6. **Battery protection uses 2 × AO3400A** instead of an FS8205A, as on v5.2 (easier to hand-solder);
   FS8205A (SOT-23-6) is a drop-in alternative.
7. **Ring LED leads sit over the motors.** Most ring LEDs have their through-hole leads above a motor body or
   bracket: trim them flush.
8. **Bottom NeoPixels sit over the gearboxes.** Their 1.6 mm height is close to the gearbox top; check the gap
   on the prototype.
9. **Decoupling:** 14 capacitors sit about 2 mm from their supply pins; C2 at the TP4056 stays at 5 mm (no room).
   The TP4056 exposed pad has 6 GND vias for heat.
10. **Two USB-C ports at the rear:** J3 for data and programming, J2 for charging only. Each feeds the charger
    through its own Schottky, so two sources never back-feed.

## Open items

- **No mounting holes** on the v1 board yet.
- **BOM** (`outputs/4wd_camera_robot_bom.csv`) and the schematic PDF need regenerating for v1.
- **IMU orientation:** the socket is the v8 footprint (module standing up); the spec had it lying flat.
- **Courtyard overlaps** J7/D8 and J8/D23 are accepted; check the OLED modules clear D8/D23 when fitted.
- **LCSC numbers** still marked `check` in the BOM.

## Scripts (`scripts/`)

The `gen_*.py` scripts built the first schematic and board from `circuit.py`. **Do not rerun `run_all.sh`
on the v1 files:** the board and schematic have been edited by hand and by routing since, and a rebuild would
overwrite that work. The scripts also still contain the Windows paths they were written with.

| Script | Purpose |
|---|---|
| `circuit.py` | The circuit as Python data (parts, nets, LCSC numbers) |
| `gen_sch.py`, `gen_fp.py`, `gen_pcb.py` | Generate the schematic, project footprints and board |
| `place_opt.py`, `pinswap.json` | Placement optimiser and the pin swaps it chose |
| `route.py`, `textfit.py`, `silk.py`, `silkclip.py` | Schematic wiring, text placement, silkscreen placement and clipping |
| `fill_zones.py` | Refill the GND pours |
| `review.py`, `analyze.py` | Placement and board checks |
| `md2html.py` | Make the `.html` version of every Markdown doc. Run it after editing any `.md` file |
