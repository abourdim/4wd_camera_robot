# 4WD camera robot (4wd_camera_robot)

A four-wheel-drive robot built around an ESP32-CAM: one 2-layer board (84 × 130 mm) carries the
battery, charger, power switch, four motor drivers, four LED rings with NeoPixels, two OLED eyes, a
time-of-flight distance sensor, an IMU, bumpers and buttons. Designed in KiCad 9, parts chosen for hand
soldering.

## Status: v1 (6 December 2026)

- Schematic done: **ERC 0** (one intended error excluded: U1 pin 16 goes to GND through solder jumper JP1,
  open by default).
- Board placed and **fully routed** (re-routed 7 December 2026 after the placement rework, JP1 added the same
  day, chassis outline from `chassis10.svg` the same day): DRC shows 0 errors, 0 unconnected items and 0 schematic parity issues; the rest are silkscreen and text
  warnings.
- v1 changes from the spec draft 0.26: the front sensor bar is gone (no floor IR sensors, one VL53L0X instead
  of three, no Qwiic socket), the LED rings use 4 × PCF8574AM, the I/O expander is an XL9535, the OLED
  I²C switch moved to 0x71, and the auto-boot transistor was removed.
- Still open: mounting holes, BOM and schematic PDF refresh for v1, IMU orientation. See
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
| `docs/` | Spec ([4wd_camera_robot_spec.html](docs/4wd_camera_robot_spec.html)), [to do before selling](docs/todo.md), [enhancements](docs/enhancements.md), [two-cell battery study](docs/battery_2cell_study.md), hardware explainers, design-session export, LED ring channel map |
| `archive/` | Old zip snapshots of the KiCad folder (not tracked by git) |

## Docs

Every Markdown doc has an HTML twin next to it (`README.md` → `README.html`). After editing a `.md` file, run:

```bash
python3 kicad/scripts/md2html.py
```
