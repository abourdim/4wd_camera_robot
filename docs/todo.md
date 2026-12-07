# To do: make the design ready to sell

What the 4WD camera robot design still needs before it is attractive to buyers of the design files
(digital download on Etsy, Gumroad or similar). Started 7 December 2026.

☐ = open · ☑ = done

## 1. Must have

Without these, few people will buy.

| | Item | Why | Notes |
|---|---|---|---|
| ☐ | **Build and test a real robot** | Buyers pay for a design that is proven to work. No board has been built yet. | Order the 5-board batch ([order_and_cost.html](order_and_cost.html)), build at least one, run the acceptance tests in section 15 of the [spec](4wd_camera_robot_spec.html). Fix what is wrong, then call it v1.0. |
| ☐ | **Photos and a short video** | Today there are only KiCad renders. | 30–60 s clip: driving, OLED eyes, LED rings, camera stream. |
| ☐ | **Firmware** | An ESP32-CAM board without code is just a board. There is no code in the repo. | Motors, OLED eyes, LED rings, buzzer, VL53L1X, IMU, bumpers, buttons, battery level, camera stream on a web page with on-screen drive controls. |
| ☐ | **Mounting holes** | Buyers cannot fix the board to a chassis. | Open item in [kicad/README.md](../kicad/README.md#open-items). |
| ☐ | **Schematic PDF for v1** | The PDF in `kicad/outputs/` is out of date. | |
| ☐ | **Production files refreshed** | Gerbers and BOM/positions must match the v1 schematic. | *Update PCB from Schematic* (F8), then Fabrication Toolkit with *Exclude DNP*. |
| ☐ | **IMU orientation decided** | Footprint has the module standing; the spec had it flat. | |
| ☐ | **Second source for BT1** | The 18650 holder (MPD BH-18650-PC) is out of stock at LCSC. | Give buyers a link where they can buy it. |
| ☐ | **License file** | The repo has none; buyers need to know what they may do. | For example: personal use only, no reselling boards or files. A commercial license can be sold separately. |
| ☐ | **Check third-party content** | Everything in the zip must be yours to sell. | KiCad library parts are fine in designs; check any footprint, 3D model or code taken from elsewhere. |
| ☐ | **Clean buyer package** | The repo is a workshop, not a product. | Ship: KiCad project + parts library, Gerber zip, BOM/positions, schematic PDF, firmware, guides, a "start here" README. Leave out: generator scripts, session export, conversation explainer, DRC/ERC reports, `archive/`. |

## 2. Should have

What makes it worth paying for instead of a free robot.

| | Item | Notes |
|---|---|---|
| ☐ | **Step-by-step ordering guide** | Based on [order_and_cost.html](order_and_cost.html), with screenshots of the JLCPCB order and the cost per robot. |
| ☐ | **List of parts bought separately** | ESP32-CAM, OLEDs, VL53L1X, GY-521, N20 motors, wheels, 18650 cell and holder, caster: links and prices. |
| ☐ | **Assembly guide** | Soldering order, photo per step, first power-on checks (rail voltages before plugging in modules), flashing (hold BOOT while switching on). |
| ☐ | **Chassis or mounting** | 3D-printable chassis or motor brackets (STL/STEP), or a named commercial chassis that fits. |
| ☐ | **Troubleshooting and FAQ** | ESP32-CAM brown-outs, upload mode, expected I²C scan, battery safety and charging. |
| ☐ | **Pinout / I²C map card** | One-page PDF or image from the spec tables. |

## 3. Nice to have

| | Item | Notes |
|---|---|---|
| ☐ | **Three price tiers** | Files only · files + firmware + guides · commercial license. |
| ☐ | **Version history** | Changelog and free updates within v1.x. |
| ☐ | **Support channel** | Buyer-only email or Discord, with a stated response time. |
| ☐ | **Example projects** | Obstacle avoidance, face tracking with the camera, phone control. |
| ☐ | **Build log** | Hackaday.io or YouTube; free attention that leads to the shop page. |
| ☐ | **Better renders** | Top view, 3D view with modules fitted, exploded view, for the listing photos. |

## 4. Product page

| | Item |
|---|---|
| ☐ | Say clearly that it is a **digital download**, not hardware. |
| ☐ | List what is in the zip. |
| ☐ | Skill level (SMD soldering?), tools needed, KiCad version (9). |
| ☐ | Realistic cost per robot built from the files. |
| ☐ | Short license summary and refund policy for digital files. |

## 5. Done or decided

| | Item | Date |
|---|---|---|
| ☑ | U16 part note corrected: PCA9546A I²C switch is at **0x71**, not 0x70 (schematic, board, BOM, netlist, `circuit.py`). | 7 Dec 2026 |
| ☑ | Rotary encoder **dropped**. Cheapest usable EC11 with push was ALPS EC11E09244BS (LCSC C470742, $2.23); cheap SMD ones had no push button or too little stock. XL9535 pins P05, P06, P10, P12, P13, P15 stay free. | 7 Dec 2026 |
