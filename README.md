# 4WD camera robot (4wd_camera_robot)

A four-wheel-drive robot built around an ESP32-CAM: one 2-layer board (the chassis outline, about
135 × 152 mm with its corner ears) carries the battery, charger, power switch, four motor drivers, four LED
rings with NeoPixels, two OLED eyes, a time-of-flight or ultrasonic distance sensor, an IMU, bumpers and
buttons. Designed in KiCad 9, parts chosen for hand
soldering.

## Status: v1 (checked 10 December 2026)

- Schematic done: **ERC 0** (one intended error excluded: U1 pin 16 goes to GND through solder jumper JP1,
  open by default).
- Board placed and **fully routed** (re-routed 7 December 2026 after the placement rework; chassis outline
  from [`chassis/chassis10.svg`](chassis/chassis10.svg)): DRC shows **0 unconnected items and 0 schematic
  parity issues**. Its 5 errors are intended courtyard overlaps between either/or footprints (fit one of
  each pair); the warnings are silkscreen, four shared holes of the either/or capacitors, and one library note.
- Added 9 December 2026: an **HC-SR04P ultrasonic header J24** (either/or with the VL53L0X J23), **bulk
  capacitors on VSYS** (4700 µF C13/C14 or 10000 µF C15/C16, one per top corner), board labels renamed to
  the current references, and JLCPCB files in `kicad/production/`.
- **Add-on boards** in `kicad/`: an ESP32-C3 SuperMini adapter for the U1 sockets, and two risers that lift
  the HC-SR04P or the VL53L0X above the OLED eyes (the risers are not routed yet).
- v1 changes from the spec draft 0.26: the front sensor bar is gone (no floor IR sensors, one VL53L0X instead
  of three, no Qwiic socket), the LED rings use 4 × PCF8574AM, the I/O expander is an XL9535, the OLED
  I²C switch moved to 0x71, and the auto-boot transistor was removed.
- Still open: more mounting holes, `kicad/outputs/` BOM refresh (`kicad/production/bom.csv` is current),
  IMU orientation, routing the two risers. See
  [kicad/README.md](kicad/README.md#open-items).
- To make the design ready to sell (firmware, testing, guides, license, buyer package, a cheaper Lite version):
  see [docs/todo.md](docs/todo.md) and [docs/enhancements.md](docs/enhancements.md).

## Layout

| Folder | What |
|---|---|
| `kicad/` | The KiCad project: `4wd_camera_robot.kicad_pro / .kicad_sch / .kicad_pcb` and library tables. Open the `.kicad_pro`. Details in [kicad/README.md](kicad/README.md) |
| `kicad/kicad_parts/` | Project symbol library, footprint library and 3D models (`4wd_camera_robot`) |
| `kicad/outputs/` | Generated files: BOM, schematic PDF, netlist, ERC/DRC reports, renders |
| `kicad/scripts/` | Python scripts that generated the first schematic and board, plus helpers such as `md2html.py` |
| `docs/` | Spec ([4wd_camera_robot_spec.html](docs/4wd_camera_robot_spec.html)), [order and cost](docs/order_and_cost.html) (from the older v1 board, to regenerate), [to do before selling](docs/todo.md), [enhancements](docs/enhancements.md), [two-cell battery study](docs/battery_2cell_study.md), hardware explainers, design-session export, LED ring channel map |
| `kicad/adapter_c3_supermini/` | ESP32-C3 SuperMini plug-in adapter board |
| `kicad/adapter_sr04_riser/`, `kicad/adapter_vl53l0x_riser/` | Riser boards that lift the HC-SR04P and the VL53L0X above the OLEDs |
| `kicad/production/` | Fabrication Toolkit output for JLCPCB (gerber zip, BOM, positions) |
| `kicad/svg/` | SVG exports of board layers and LightBurn parts |
| `chassis/` | Laser-cut chassis: LightBurn file `chassis.lbrn2` and the outline iterations `chassis*.svg` (`chassis27.svg` is the latest) |
| `chassis/holes/` | Hole and cut-out templates (3.6 mm, 7 mm, 25 × 50 mm, M3 pairs) |
| `archive/` | Old snapshots and leftovers: zip snapshots, the 6 Dec `v1/` copy, KiCad 5 `.pro` (not tracked by git) |

## Docs

Every Markdown doc has an HTML twin next to it (`README.md` → `README.html`). After editing a `.md` file, run:

```bash
python3 kicad/scripts/md2html.py
```
