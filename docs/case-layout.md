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
| 5 | Antenna socket | Top, outside the Cap seat | SMA or RP-SMA bulkhead on a short IPEX pigtail, usually a 6.5 mm hole. Match the antenna to the socket type |
| 6 | Infrared window | Top, outside the Cap seat | In front of the Grove emitter's LED |
| 7 | microSD card | Right | LAFVIN's reader faces the board's right edge |
| 8 | RESET and GO buttons | Front | LAFVIN's MENU and OPTION |
| 9 | Expansion bay | Front, left of the screen | Grove ports and the peg field. See below |
| 10 | Speaker grille | Back cover | Over LAFVIN's speaker, which stays where it is glued |
| 11 | EXT header, 14 pins | Top | In an 84 mm seat so ADV Caps fit as on the ADV. See "Cap seat" |
| | Microphone pinhole | Back | The microphone is on the audio base |

## Expansion bay
The LAFVIN board is 84.6 mm wide and the keyboard 128 mm, which left about 43 x 75 mm beside the screen. The case is now 8 mm wider, so the space is about 51 x 75 mm. A small
soldered board under it carries everything and replaces the breadboard.

| In the bay | Wired to |
|---|---|
| EXT header, 2 x 7, 2.54 mm, ADV pin order, on the top edge | 1 RESET: terminal 3. 3 INT: 4. 5 BUSY: 6. 7 SCK: 40. 9 MOSI: 14. 11 MISO: 39. 13 CS: 5. 2 5VIN: left empty for now. 4 GND. 6 5VOUT: 5V. 8 SDA: 8. 10 SCL: 9. 12 TX: 13. 14 RX: 15 |
| Grove port, G1 and G2 | Black GND, red 5V, yellow G2 (terminal 2), white G1 (terminal 1) |
| Two Grove I2C ports | Black GND, red 5V, yellow SDA (8), white SCL (9). The 1 to 3 hub can do this job |
| Peg field: 4.8 mm holes on an 8 mm pitch | M5Stack units pinned on with LEGO Technic pins. Two 24 mm units sit side by side at the top, working ends toward the top edge, Grove sockets toward the bay. The 1 to 3 Hub and spare pegs are below |

- **Peg field, sources.** M5Stack's Unit Hub page lists "LEGO-compatible mounting holes". Its dimension drawings for the
  Hub and the DoF9 unit show two round holes and a screw hole between them. Scaled from those drawings against the
  24 mm body width, the two holes are 16 mm apart and 12 mm above the unit's lower edge; the printed numbers did not
  render, so measure a real unit before printing. 16 mm is two steps of LEGO Technic's 8 mm pitch, and a Technic pin is
  4.8 mm across; those two LEGO figures are the commonly published ones, not taken from a LEGO document.
- **Two units side by side (the owner, 2026-12-28).** Two units need 48 mm. The bay is 48.4 mm wide and its peg field
  six holes across, so both fit inside it, clear of the LAFVIN board. The Cap seat is over the LAFVIN board, so a
  fitted Cap does not cover the units. They share the top edge above the bay with the antenna socket and the infrared
  window.
- **Speaker.** It stays where LAFVIN glued it, on the back of the board. The grille goes in the back cover over it, so
  the lead needs no extension.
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
Inside 138 x 138 mm, about 143 x 143 mm outside (8 mm wider than before, so that the bay's sixth column of peg holes is clear of the LAFVIN board): Tab5 Keyboard 128 x 59.4, LAFVIN board cut to 84.6 x 75, breakout about 62 x 86 (typical, measure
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

## Top cover

`hardware/diagrams/8c-top-cover.png` shows the assembled case from the front with its top cover on (the owner,
2026-12-28: "Render top case display bezel and features. Build Grove/Unit Expansion boundary to fit visual astetic.").

- **One frame, three times.** The display bezel, the expansion bay and the keyboard surround share one raised frame: a
  1.2 mm dark rim, a thin orange inlay line and a 1.6 mm outer chamfer.
- **Display bezel.** It surrounds the screen module's glass, 54 x 40 mm, taken from LAFVIN's front photo.
- **Expansion bay boundary.** A plain rectangle 48.8 mm wide, as wide as two 24 mm units side by side. The peg holes
  are six across (the owner, 2026-12-28: "Increased lego pin holes one row in width too." and "One row to the right…
  under the right hand M5 unit."), with 24 spare holes below the Grove sockets. To keep every hole clear of the LAFVIN
  board, so that a Technic pin can go its full depth, the case grew 8 mm wider: 138 mm inside, about 143 mm outside.
  The LAFVIN board, screen, EXT header and Cap seat moved 8 mm to the right and the keyboard is centred. The bay and
  the bezel line up along the top, about 10 mm apart.
- **Clean render.** `hardware/diagrams/8d-top-cover-clean.png` is the same view with shading and no callouts.
- **Keyboard.** Only its body shows. The cover hides its pin header and clips. Legends follow M5Stack's product
  pictures: lower-case words, and symbols on the last column.
- **Not settled.** Rim height and button cap travel depend on the case depth. The screen picture is a mock-up. It is a design render, not a printable model.

## Cap seat (the owner, 2026-12-28: "Caps need to be able to connect in traditional way.")
M5Stack's Cardputer ADV page calls the 14-pin EXT header "the Cap-Bus expansion interface for connecting Cap series
modules". Its dimension drawings for the ADV and for the Cap LoRa-1262 show how a Cap attaches:

- The Cap is a bar as wide as the ADV (84 mm) that sits along the top edge.
- Its 2 x 7 connector is in the middle of its underside.
- Two small pegs on that face locate it, and two tabs hang down the back for screws. The Cap's box includes two
  M2 x 4 mm screws.

So the case's top edge has a flat seat 84 mm wide with the EXT header in its middle, two screw points on the back
cover, and nothing else inside that width. The owner's placement (2026-12-28): the header is centred over the LAFVIN
board, which is 84.6 mm wide, so a Cap sits over the board and leaves the top edge above the bay free. The antenna
socket and infrared window are on the other 54 mm, above the bay. The header is then not on the bay board: it sits
on its own small carrier behind the LAFVIN board's top edge, with 13 wires to the bay board. The antenna socket ends
about 2 mm from the seat's end, which is tight.

**Not given by the drawings, so measure a real ADV or Cap before printing:** the printed dimensions did not render in
the PDFs, so the 56 mm screw spacing is scaled from the drawings; the peg size and position; how far below the top edge
the screws sit; the seat's depth front to back (the ADV's thickness); which way pin 1 faces; and whether the ADV's
header is a socket or pins. The case is thicker than an ADV, so the seat must be stepped to the ADV's thickness.

**Electrical:** the Cap LoRa-1262 may share I2C address 0x43 with the audio base (README, known limits). Not resolved.
Its page warns never to power it without its antenna.

Sources: docs.m5stack.com/en/core/Cardputer-Adv and docs.m5stack.com/en/cap/Cap_LoRa-1262, with their dimension PDFs.
