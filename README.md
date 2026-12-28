# ADV Max

![Overview of the ADV Max wiring](hardware/diagrams/0-overview.png)

A home-built M5Stack Cardputer ADV work-alike: a LAFVIN retro game board, an ESP32-S3 N16R8 in a screw terminal
breakout, and an M5Stack Tab5 Keyboard (or CardKB2, or CardKB v1.1). Cardputer ADV apps that use the M5Cardputer
library can be rebuilt from source for it. Ready-made ADV `.bin` files do not run as they are; `docs/ready-made-apps.md`
sets out what it would take.

**State, 2026-12-28:** the firmware builds and its 11 unit tests pass. The schematic has no electrical rule errors and
matches the firmware's pins. Nothing has been flashed, wired or measured yet. Treat every drawing as a plan to check
with a meter, not as a tested build. Start with `docs/build-checklist.md`.

Not affiliated with M5Stack or LAFVIN. Their names are used only to say what this fits.

## What it costs to start: about $33
The whole starting point is one kit: the [LAFVIN Retro Game Console Kit](https://www.amazon.com/dp/B0GXFQGJFJ), listed at
$32.99 on 2026-12-28. Prices move, so check the listing. Per [LAFVIN's own component list](https://lafvin-retro-game-kit.readthedocs.io/en/latest/component_list.html)
the kit holds:

- the ESP32-S3 N16R8 board (16 MB flash, 8 MB PSRAM)
- the game board with its sockets, a 2.4 inch 320 x 240 screen, an amplifier module and an 8 ohm speaker
- a TFCard module, a memory card and a card reader
- two 830-point breadboards, jumper wires, buttons and caps, a USB-C cable, screws, standoffs and a screwdriver

That is the processor, screen, sound and storage of the ADV Max in one box, with no soldering to begin.

**What the full ADV Max adds.** The $33 is the entry point, not the finished build. Prices are M5Stack's shop prices on
2026-12-28, before shipping, unless the row says otherwise; `---` means no price is given.

| Part | Job | Price |
|---|---|---|
| [M5Stack Keyboard for Tab5](https://shop.m5stack.com/products/keyboard-for-tab5) | Keyboard | $11.00 |
| [M5Stack Atomic Audio 3.5 Base](https://shop.m5stack.com/products/atomic-audio-3-5-base) | Microphone, sound chip, headphone jack | $7.50 |
| [M5Stack 9-DoF IMU Unit](https://shop.m5stack.com/products/9-dof-imu-unit-bmi270-bmm350) | Motion sensor | $8.50 |
| ESP32-S3 screw terminal breakout | Holds the ESP32-S3 so each wire has a terminal | --- |
| Seeed Grove Infrared Emitter | Infrared | --- |
| NULLLAB PM11 battery board, 1200 mAh | Battery, charger, switch | $9.99 (the owner's listing, 2026-12-28) |
| Diode, two resistors, a capacitor, perfboard, sockets, antenna | Battery feed, expansion bay, antenna | --- |
| Optional: [M5Stack Atomic Voice Base](https://shop.m5stack.com/products/atomic-echo-base-with-microphone-and-speaker) | Takes the Audio 3.5 Base's place on the same wires. Same sound chip, but no headphone jack | $5.95 |
| Optional: [M5Stack 1 to 3 Hub](https://shop.m5stack.com/products/mini-hub-module) | Splits one Grove port into three | $3.50 |

The four priced required add-ons come to $36.99, so the kit plus keyboard, audio, motion and battery is about $70. `docs/build-checklist.md`
has the full parts list.

## What is here
| Folder | What |
|---|---|
| `src/` | The firmware: a home screen with a check for each part |
| `examples/upstream_keyboard/` | M5Stack's own keyboard example, source unchanged, as a compatibility check |
| `hardware/schematic/` | KiCad 8 project, PDF, netlist and rules check report |
| `hardware/diagrams/` | Wiring diagrams to scale, one per build stage, LAFVIN's ports, a case layout and a pin comparison chart (PDF, PNG, SVG) |
| `docs/` | Parts and build checklist, the case and expansion bay, and a study of running ready-made ADV apps |
| `hardware/reference/` | Index of every maker schematic, datasheet, drawing and photo used, with links. The files themselves are not copied here |
| `hardware/wiring.py` | Every wire, once. The schematic and most diagram wires are drawn from it |
| `CHANGELOG.md` | What changed, and the latest audit |
| `lib`, `test` | Libraries, unit tests |

## Flash
Do the meter checks in the wiring plan first. Take the ESP32-S3 out of the LAFVIN board, put it in the breakout, and
connect only USB. Build the firmware first (next section): no built images are kept in this repository. Replace `COM5`
with your port.

    pip install esptool
    esptool --chip esp32s3 --port COM5 read-flash 0 0x1000000 lafvin-stock-backup.bin
    esptool --chip esp32s3 --port COM5 write-flash 0 .pio/build/advmax/firmware.factory.bin

The first command keeps a copy of what is on the board now. To go back, write that copy to address 0 and put the board
back in the LAFVIN sockets. If the port does not appear, hold BOOT, press RST, then release BOOT.

Serial output is on the port marked USB, not UART.

## Build and test
Needs [PlatformIO](https://platformio.org) 6.2 or newer (6.1.19 refuses the pinned platform). If an older PlatformIO is
kept for other projects, install a second copy in `%USERPROFILE%\.platformio-advmax` and use `.\pio.ps1` in place of
`pio`. The unit tests also need `g++` on PATH.

    pio run -e advmax
    pio run -e compat-keyboard
    pio test -e native
    python tools/check_init_order.py .pio/build/advmax/firmware.elf
    sh hardware/schematic/build.sh        (needs KiCad 8 or newer)
    python hardware/diagrams/make_diagrams.py
    node hardware/diagrams/render.js      (needs Playwright)

## Known limits
- The LAFVIN board is cut 75 mm from its top edge (`hardware/diagrams/1-lafvin-ports.png`; the line was measured on LAFVIN's product photo, which is not copied here). MENU and OPTION stay, wired as
  RESET and GO. UP's pads stay for later. The rest of the buttons are cut off; the keyboard does their jobs.
- The schematic is in KiCad 8 format. If KiCad 10 saves it, KiCad 8 can no longer open it.
- Sound data goes to LAFVIN position 3 in LAFVIN's source but 8 in its web guide. Meter check 1 settles it.
- Infrared is on GPIO21, not the ADV's GPIO44, so infrared apps need that one number changed. GPIO21 is also the ADV's
  RGB LED pin in M5Unified, so an app that drives the LED would also drive infrared.
- Without the battery divider on GPIO10, the battery level is meaningless.
- The M5Stack Cap LoRa-1262 may share I2C address 0x43 with the audio base.
- The headphone jack is on an M5Stack Atomic Audio-3.5 Base, which needs 5 V. Its bass is weaker than the ADV's: a 1 uF
  output capacitor where the ADV has 22 uF (calculated, not heard).
- The ADV charges and flashes through one USB-C socket. The ADV Max has separate ones: the PM11's to charge, the
  ESP32-S3's to flash.
- The PM11 has no low-battery cutoff: its maker says so. The seller's picture names a protection circuit on the cell
  itself. That kind is a last-resort cutoff at a voltage low enough to wear the cell, and its level is not published,
  so do not rely on it. Recharge when one light is left, and switch off when idle.
- The case is a layout plan, not a printable model (`hardware/diagrams/8-case-layout.png`, `hardware/diagrams/8c-top-cover.png`, `hardware/diagrams/8d-top-cover-clean.png`, `docs/case-layout.md`). It has
  the 14-pin EXT header on the top edge in a seat for ADV Caps, centred over the LAFVIN board, two M5Stack units side by
  side on LEGO Technic pegs at the front, and the speaker grille in the back cover. Cap and unit sizes are scaled from
  M5Stack's drawings and must be measured before printing.
- Which antenna the ESP32-S3 board uses as delivered is not known (`docs/case-layout.md`).
- The breakout in the diagrams is a typical 44-terminal one. Go by the printed labels, not by position.

## Sizes in the diagrams
Tab5 Keyboard: M5Stack's dimension drawing. LAFVIN board (cut to 84.6 x 75 mm), screen and sockets: measured from photos, using the 2.54 mm
pin pitch as the ruler, so expect about 1 mm of error. Audio base: M5Stack's page. Breakout and
BMI270 module: representative. PM11 battery board: the maker's dimension drawing.

## Credits
- [M5Cardputer](https://github.com/m5stack/M5Cardputer) 1.1.1 and its keyboard example, M5Stack, MIT. Copied into
  `lib/M5Cardputer` and changed: a new screen driver and keyboard reader. The licence is kept there.
- [M5Unified](https://github.com/m5stack/M5Unified) 0.3.1 and M5GFX, M5Stack, MIT.
- [Arduino-ESP32](https://github.com/espressif/arduino-esp32), Espressif, LGPL-2.1, through
  [pioarduino](https://github.com/pioarduino/platform-espressif32).
- Schematic symbols for the standard parts: KiCad library, CC-BY-SA 4.0 with KiCad's design exception.
- LAFVIN pin map: [LAFVIN-Retro-Game-Kit](https://github.com/lafvintech/LAFVIN-Retro-Game-Kit), read only, no code copied.

## Licence
The ADV Max's own code, schematic, drawings and documents are under the MIT licence: see `LICENSE`. That covers only
this project's own work. The libraries in `lib/M5Cardputer` and the example in `examples/upstream_keyboard` keep their
own licences, kept beside them. The maker documents listed in `hardware/reference/` are not part of this repository
and stay their makers' property.
