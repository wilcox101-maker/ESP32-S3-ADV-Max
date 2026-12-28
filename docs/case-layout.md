# 3D printed case: what it has to allow for

A layout plan, 2026-12-28 (`hardware/diagrams/8-case-layout.png`). The second view is from the back with the cover off. Not a printable model. Nothing has been measured
on the real parts yet.

## Owner's requirements
- Charging USB and the headphone jack on the lower edge, in a generic position.
- Allow for an external antenna and for LAFVIN's own ports.

## Openings
| No. | Opening | Edge | Notes |
|---|---|---|---|
| 1 | ESP32-S3's two USB-C sockets | Lower | Only for flashing, so a cover is fine |
| 2 | Battery slide switch | Lower | On the PM11 |
| 3 | Charging USB-C | Lower | The PM11's own socket, or a panel-mount extension |
| 4 | 3.5 mm headphone jack | Lower | The audio base's own jack, or a panel-mount extension. A stereo (3-contact) extension loses the headset microphone |
| 5 | Antenna socket | Top | SMA or RP-SMA bulkhead on a short IPEX pigtail, usually a 6.5 mm hole. Match the antenna to the socket type |
| 6 | Infrared window | Top | In front of the Grove emitter's LED |
| 7 | microSD card | Right | LAFVIN's reader faces the board's right edge |
| 8 | RESET and GO buttons | Front | LAFVIN's MENU and OPTION |
| 9 | Expansion bay | Front, left of the screen | See below |
| | Microphone pinhole | Back | The microphone is on the audio base |

## Expansion bay
The LAFVIN board is 84.6 mm wide and the keyboard 128 mm, which leaves about 43 x 75 mm beside the screen. A small
soldered board under it carries everything and replaces the breadboard.

| In the bay | Wired to |
|---|---|
| EXT header, 2 x 7, 2.54 mm, ADV pin order | 1 RESET: terminal 3. 3 INT: 4. 5 BUSY: 6. 7 SCK: 40. 9 MOSI: 14. 11 MISO: 39. 13 CS: 5. 2 5VIN: left empty for now. 4 GND. 6 5VOUT: 5V. 8 SDA: 8. 10 SCL: 9. 12 TX: 13. 14 RX: 15 |
| Grove port, G1 and G2 | Black GND, red 5V, yellow G2 (terminal 2), white G1 (terminal 1) |
| Two Grove I2C ports | Black GND, red 5V, yellow SDA (8), white SCL (9). The 1 to 3 hub can do this job |
| Unit dock, 24 x 24 mm | A flat seat for one Grove unit, such as the motion unit. Measure the unit's holes first |
| Speaker grille | LAFVIN's speaker, moved from the board's back if its lead reaches, or a longer 2-wire lead |

- Drawn pin by pin in `hardware/diagrams/8b-expansion-bay.png` and on schematic page 6.
- Until now these signals existed only as screw terminals on the breakout. The ADV's own page gives the pin order but
  not where the header sits on the ADV.
- SCK, MOSI and MISO are shared with the microSD card, as on the ADV.
- 5VIN is left empty because the direction and limits of the ADV's 5VIN are not documented on that page.
- ADV Cap modules should match electrically. Whether one fits mechanically is not checked.
- Grove I2C units powered from 5 V must hold SDA and SCL at 3.3 V. Check each with a meter before plugging in.

## Antenna
- Espressif's layout guide asks for at least 15 mm of clear space in every direction round a printed antenna inside
  a housing. In this layout the printed antenna is boxed in by the keyboard, the wiring and the battery, so plan on the
  external antenna.
- Not known: whether the ESP32-S3 board uses its printed antenna or its IPEX socket as delivered. Espressif's own
  modules have one or the other. Boards with both usually choose with a tiny 0-ohm link beside the socket, but no
  source confirms that for this board. Look at the link under a magnifier before relying on either.
- Keep the battery and any metal away from whichever antenna is in use.

## Sizes used
Inside 130 x 138 mm: Tab5 Keyboard 128 x 59.4, LAFVIN board cut to 84.6 x 75, breakout about 62 x 86 (typical, measure
yours), PM11 56 x 40, audio base 24 x 48 x 17.5. Depth is not set: it depends on the stack of screen, LAFVIN board,
breakout terminals and jumper plugs, which needs measuring.

## Before printing
Replace the breadboard with the bay board below.
Measure the real breakout and the height of everything.

## Sources
- docs.espressif.com, ESP hardware design guidelines for ESP32-S3, PCB layout design (module positioning).
- ESP32-S3-WROOM-1 and WROOM-1U datasheet (printed antenna or connector).
- LAFVIN's assembly guide and photos, lafvin-retro-game-kit.readthedocs.io.
- Panel-mount parts of the kind meant: Adafruit 3319 (3.5 mm stereo, 6.4 mm hole) and 4218 (USB-C, 21.5 mm hole).
