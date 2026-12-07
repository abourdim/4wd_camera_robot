# 4WD camera robot (4wd_camera_robot)

A four-wheel-drive robot built around an ESP32-CAM: one 2-layer board (84 × 130 mm) carries the
battery, charger, power switch, four motor drivers, four LED rings with NeoPixels, two OLED eyes, a
time-of-flight distance sensor, an IMU, bumpers and buttons. Designed in KiCad 9, parts chosen for hand
soldering.

## Status: v1 (6 December 2026)

- Schematic done: **ERC 0**.
- Board placed and **fully routed**: DRC with schematic parity shows 0 unconnected pads, 0 parity issues,
  and only the 2 accepted courtyard overlaps (J7/D8, J8/D23); the rest are silkscreen and text warnings.
- v1 changes from the spec draft 0.26: the front sensor bar is gone (no floor IR sensors, one VL53L1X instead
  of three, no Qwiic socket), the LED rings use 4 × PCF8574AM, the I/O expander is an XL9535, the OLED
  I²C switch moved to 0x71, and the auto-boot transistor was removed.
- BOM refreshed for v1 with LCSC numbers for JLCPCB assembly; order steps and costs for 5 to 100 boards in
  [docs/order_and_cost.html](docs/order_and_cost.html).
- Still open: mounting holes, schematic PDF refresh for v1, IMU orientation. See
  [kicad/README.md](kicad/README.md#open-items).
- To make the design ready to sell (firmware, testing, guides, license, buyer package): see
  [docs/todo.md](docs/todo.md).

## Layout

| Folder | What |
|---|---|
| `kicad/` | The KiCad project: `4wd_camera_robot.kicad_pro / .kicad_sch / .kicad_pcb` and library tables. Open the `.kicad_pro`. Details in [kicad/README.md](kicad/README.md) |
| `kicad/kicad_parts/` | Project symbol library, footprint library and 3D models (`4wd_camera_robot`) |
| `kicad/outputs/` | Generated files: BOM, schematic PDF, netlist, ERC/DRC reports, renders |
| `kicad/production/` | JLCPCB files from the Fabrication Toolkit plugin: Gerber zip, `bom.csv`, `positions.csv` |
| `kicad/scripts/` | Python scripts that generated the first schematic and board, plus helpers such as `md2html.py` |
| `docs/` | Spec ([4wd_camera_robot_spec.html](docs/4wd_camera_robot_spec.html)), [order and cost](docs/order_and_cost.html), [to do before selling](docs/todo.md), hardware explainers, design-session export, LED ring channel map |
| `archive/` | Old zip snapshots of the KiCad folder (not tracked by git) |

## Docs

Every Markdown doc has an HTML twin next to it (`README.md` → `README.html`). After editing a `.md` file, run:

```bash
python3 kicad/scripts/md2html.py
```
