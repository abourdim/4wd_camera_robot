# ESP32-C3 SuperMini plug-in adapter

A small board that takes the place of the AI-Thinker ESP32-CAM in the main board's U1 sockets and carries an
**ESP32-C3 SuperMini** instead. **Nothing changes on the main board.** The background and trade-offs are in
[docs/esp32c3_supermini_study.md](../../docs/esp32c3_supermini_study.md) (option A).

![top](render_top.png)

| | |
|---|---|
| Outline | 27 × 40.5 mm, the ESP32-CAM outline, 2 layers |
| J1, J2 | 1×8 male headers **on the bottom side**, at the ESP32-CAM pin geometry (rows 22.86 mm apart) |
| Logo (G2) | WORKSHOP DIY in gold (copper with the mask open), copied from the main board. **Parked to the right of the board, under the QR code: place it by hand** |
| QR code (G1) | Links to the project page, https://github.com/abourdim/4wd_camera_robot. 11.5 × 11.5 mm on the back silkscreen, reading correctly from below (white background, dark modules show the mask; 0.35 mm modules with a 2-module border). **Parked to the right of the board: place it by hand** |
| J3, J4 | 1×8 female sockets on top for the SuperMini (rows 15.24 mm apart), mounted crosswise |
| JP1 | solder jumper, bridged: robot 3V3 rail ↔ SuperMini 3V3 |
| State | schematic and placement done (ERC 0 / 0). **Not routed**, no copper zones (one keep-out rule area); route by hand. |

The board uses the main board's coordinates, so J1 pin 1 sits exactly on U1 pin 1 (143.2, 59.08).

## Pin map

| ESP32-CAM pin (main board net) | Adapter | SuperMini |
|---|---|---|
| 2 IO2 (/BUZZ) | J1.2 | GPIO4 |
| 3 IO14 (/SDA) | J1.3 | GPIO6 |
| 4 IO15 (/SCL) | J1.4 | GPIO7 |
| 5 IO13 (/INT_N) | J1.5 | GPIO5 |
| 6 IO12 (/NEO_IO) | J1.6 | GPIO10 |
| 7 GND, 12 GND | J1.7, J2.4 | GND |
| 9 3V3 (+3V3) | J2.1 → JP1 | 3V3 |
| 11 IO0 (/IO0) | J2.3 | GPIO9 (BOOT) |
| 14 U0R (/ESP_RX) | J2.6 | GPIO20 (RX) |
| 15 U0T (/ESP_TX) | J2.7 | GPIO21 (TX) |
| 1 IO4, 8 5V, 10 IO16, 13 VCC, 16 GND_3 | — | not connected |

SuperMini 5V and GPIO0–3, GPIO8 are left free.

## Mounting

- The SuperMini sits **component side up** (chip, buttons and USB-C visible), with **USB-C toward the right
  edge** (main board +x, ESP32-CAM pin 1 side) and the ceramic antenna toward the left edge. Its GPIO5…21 row
  is J4 (front edge), its 5V/GND/3V3/GPIO4…0 row is J3. The silkscreen shows the GPIO number at each socket pin.
- Every pin is labelled on both sides: GPIO number at each SuperMini socket pin, and ESP32-CAM pin number +
  signal at each header pin (`nc` = not connected).
- Fit J1/J2 on the bottom (short pins up through the adapter, soldered on top), J3/J4 on top.
- **JP1:** bridged by default, so the robot's TPS63001 powers the SuperMini. With the jumper bridged and USB
  plugged in, the SuperMini's LDO also drives the robot's 3V3 rail. Cut JP1 if that matters. The SuperMini
  then runs from USB only, so flash it with the robot switched off, or bridge JP1 again for normal use.

## Wi-Fi antenna

The SuperMini's ceramic chip antenna is at the module's end opposite USB-C, between the two pin rows. Two things
keep it as free as possible:

- **Board cut away under it.** The adapter has a notch at its front-left corner and a slot between the socket
  rows (x < 124.6), so there is no FR4 and no copper under the antenna. A keep-out rule area (both layers, up to
  x 127.5) keeps tracks and pours away from what is left of the board there.
- **Main board.** The antenna lands over the main board's existing `ANTENNA_KEEPOUT` (x 115.8–147.8,
  y 37.3–52.8), the copper-free area made for the ESP32-CAM antenna. The main board needs no change.

Many SuperMini boards also have a weak, badly matched antenna. They fail to connect (`AUTH_EXPIRED`) or
drop out at full transmit power. The usual cure is in firmware: lower the TX power just after
`WiFi.begin()`:

```cpp
WiFi.begin(ssid, pass);
WiFi.setTxPower(WIFI_POWER_8_5dBm);
```

If that is not enough, buy a newer revision or a "SuperMini Plus". Some users also solder a ~31 mm wire
antenna to the antenna feed. Results with the wire mod are mixed.

## Not verified yet

- **Which row is which.** The row assignment follows the ProtoSupplies pinout drawing, a component-side view
  with USB-C up: GPIO5…21 on the left, 5V…GPIO0 on the right. SuperMini clones print their pin labels on the
  back, and a mirrored drawing would put +3V3 and GND on signal pins. Before the first power-up, check the
  module's back labels against the J3/J4 silkscreen.
- SuperMini dimensions (22.5 × 18 mm, rows 15.24 mm apart, USB/antenna ends) come from public pinout pages,
  not from a measured board. Check them with a real module before ordering.
- Clearance of the USB-C plug next to the VL53L0X / OLED area of the main board, and the total height
  (header + 1.6 mm + 8.5 mm socket + module) under the top deck.
- No DRC was run.

## Files

- `adapter_c3_supermini.kicad_sch` / `.kicad_pcb` / `.kicad_pro`: the KiCad 9 project
- `adapter_c3_supermini.pdf`: schematic
- `erc.rpt`: ERC report (0 errors, 0 warnings)
- `render_top.png`, `render_bottom.png`, `render_iso.png`

The project is generated by [`../scripts/make_c3_adapter.py`](../scripts/make_c3_adapter.py)
(`sch`, then `pcb`, with KiCad's Python). Running `pcb` again overwrites the board, including any routing
done since, so after the first hand edits, edit in KiCad instead.
