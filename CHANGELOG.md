# Change log

## 2026-12-28, version 8: speaker grille to the back, peg field on the front, Cap seat on top
- Case layout: the speaker stays where LAFVIN glued it and its grille moves to the back cover (opening 10).
- The front bay now has a 3 x 7 field of 4.8 mm holes on an 8 mm pitch, with the motion unit and the 1 to 3 Hub drawn
  to scale and pinned on with LEGO Technic pins. The Grove sockets moved to the bay's right edge to make room.
- The 14-pin EXT header moves to the top edge, in the middle of an 84 mm seat so ADV Caps attach as on the ADV, with two
  screw points on the back. The seat is centred over the LAFVIN board; the antenna socket and infrared window are
  above the bay. Cap dimensions are scaled
  from M5Stack's drawings; `docs/case-layout.md` lists what must be measured.
- Two units now sit side by side at the top of the bay, working ends toward the top edge. The second overhangs the
  LAFVIN board's bare margin by about 5.6 mm; `docs/case-layout.md` says what that depends on.
- New page `hardware/diagrams/8c-top-cover.png`: the top cover from the front, with the display bezel, the
  expansion bay boundary in the same frame style, and the keyboard surround. The cover hides the keyboard's pins.
- The peg field is six holes across and the bay is 48.4 mm wide, so its boundary is a plain rectangle. The case is 8 mm
  wider for it: 138 x 138 mm inside, about 143 x 143 mm outside. The LAFVIN board, screen and Cap seat moved right.
- New `hardware/diagrams/8d-top-cover-clean.png`: the top cover render with shading and no callouts.
- Keyboard legends now follow M5Stack's product pictures (lower-case words, symbols on the last column).
- Hole spacing (16 mm) is scaled from M5Stack's dimension drawings, not read from a printed number. Measure a unit first.
- Parts list: Atomic Audio-3.5 Base required; Atomic Voice Base and 1 to 3 Hub optional.
- Checks: KiCad rules 0 violations; wiring check agrees; 10 diagrams. Firmware unchanged since version 5.

## 2026-12-28, version 7: expansion bay wiring, parts and build checklist
- New page `8b-expansion-bay`: every pin of the 14-pin EXT header and the three Grove ports, with the terminal it goes to.
- Schematic page 6: the bay's sockets (J4, J5, J12, J13). J4 and J5 moved there from page 2.
- `docs/build-checklist.md`: parts with their status, the build order from meter checks to case, and what cannot be
  settled at a desk.
- Owner confirmed the Atomic Audio-3.5 Base for the build. The drawings already showed it.
- Checks: KiCad rules 0 violations; schematic, wiring table, firmware and ADV pins agree, now with every bay pin
  checked; 10 diagrams; firmware unchanged since version 5.

## 2026-12-28, version 6: LAFVIN board cut short, RESET and GO, case from the back, expansion bay
Owner's decisions: cut the board at 74 to 75 mm so UP can be reconnected later; keep MENU and OPTION as the ADV's
RESET and GO; show the case from the back with its cover off; use the space beside the screen.

- **Cut line: 75 mm from the top edge**, straight across. The board goes from 101.2 to 75 mm. Measured from LAFVIN's
  front photo with the pin pitch as the ruler, so allow 1 mm. UP's four pads end at about 72.7 mm and stay. Unsolder UP
  and SW-B before cutting: both switch bodies cross the line. Back-side traces were not seen, so beep MENU to position
  5, OPTION to position 4 and UP to position 11 before and after.
- **Two new wires** (18 in all): LAFVIN position 5 (MENU) to terminal RST, position 4 (OPTION) to terminal 0. GPIO0 is
  the ADV's GO button in M5Unified, so no firmware change. They are in stage 3, the pin chart and schematic pages 2
  and 3 (SW1, SW2).
- **Every drawing** now shows the shortened board. The ports page marks what was cut off.
- **Case layout**: the second view is now from the back with the cover off. Inside 130 x 138 mm.
- **Expansion bay** beside the screen: the 14-pin EXT header in the ADV's pin order, a Grove port for G1 and G2, two
  Grove I2C ports, a 24 x 24 mm unit dock and a front speaker grille. See `docs/case-layout.md`.

### Checks
KiCad rules 0 violations. Schematic, wiring table, firmware and ADV pins agree (29 signals, 15 LAFVIN positions).
9 diagrams, no breadboard hole used twice. Firmware unchanged since version 5. Nothing has been cut, flashed, wired
or measured on hardware.

## 2026-12-28, version 5: headphone jack, LAFVIN ports, antenna, case layout, audit
- **Headphone jack.** An M5Stack Atomic Audio-3.5 Base (A166) replaces the Atomic Voice Base. Same sound chip, same
  addresses, same five signal wires, no firmware change beyond wording. It adds a 3.5 mm 4-contact jack: sound on tip
  and ring 1, ground on ring 2, headset microphone on the sleeve. It needs 5 V and its 3V3 pin stays empty.
  Sources: M5Stack's page and schematic for A166, compared with the Cardputer ADV schematic, page 3.
- **LAFVIN's own sockets and plugs** are now in every drawing that shows the board, on a new page
  (`1-lafvin-ports`), and on schematic page 3 as J7 to J10: screen, amplifier and TFCard sockets, and the speaker plug.
  Supply pins now follow LAFVIN's wiring table: screen and amplifier on 5V, card reader on 3V3.
- **External antenna** on the ESP32-S3 board is drawn on every page and on schematic page 2 (J11, AE1).
- **Case layout** (`8-case-layout`, `docs/case-layout.md`): charging USB and headphone jack on the lower edge.
- **Ready-made apps:** `docs/ready-made-apps.md`.

### Audit of earlier claims
| Earlier claim | Finding |
|---|---|
| Ready-made ADV apps cannot be made to run on this module | Wrong. A converter or a start-up pass-through could do it, with a keyboard bridge. Untested |
| Only a Stamp-S3A would run them | Wrong. It would still need the ADV's keyboard chip at 0x34 |
| Voice Base drawing | Its two pin rows were mirrored. Replaced by the audio base drawing, from M5Stack's page |
| Parity table | Left out two things: one USB-C for charge and flash on the ADV, and the RGB LED on GPIO21 |
| Screen and amplifier supply on the LAFVIN board | Was assumed 3V3 for the screen. LAFVIN's table says 5V for both |
| TFCard socket | Was drawn with 6 pins. It has 8: DO2 and DO1 are unused |
| LAFVIN pin positions, ADV pins, battery divider, infrared polarity | Rechecked against the sources. No change |

### Checks
KiCad rules 0 violations. Schematic, wiring table, firmware and ADV pins agree (27 signals, 13 LAFVIN positions),
now with each LAFVIN module checked against its socket; a deliberately swapped speaker plug was caught. 9 diagrams, no
breadboard hole used twice. Both firmware images build; 11 of 11 unit tests pass; start-up order correct in both.
Nothing has been flashed, wired or measured on hardware.

## 2026-12-28, version 4: Seeed Grove Infrared Emitter
- The owner's Grove Infrared Emitter replaces the loose infrared LED, transistor and three resistors.
- Wires: yellow to terminal 21, red to 3V3, black to GND, white left free. No GPIO or firmware change.
- Source: Seeed's wiki page and its Eagle schematic, v1.1. A high signal lights the LED, as the firmware expects, and a
  22k resistor holds it off at start-up. About 60 mA in each pulse at 3.3 V, calculated (the loose parts gave about 38 mA).
- Checks: KiCad rules 0 violations; schematic, wiring table, firmware and ADV pins agree, now including this module's
  pins; no breadboard hole used twice.

## 2026-12-28, version 3: the owner's NULLLAB PM11 battery board
- The PM11 (1200 mAh LiPo, USB-C charger, 5 V at up to 1.2 A, slide switch) replaces the PowerBoost 1000C, the separate
  LiPo and the separate switch. Still needed: a 1N5817 diode, two 100 k resistors and a 100 nF capacitor.
- Only the battery stage changed: schematic page 5 and diagram 7. No GPIO or firmware change.
- Sources: github.com/nulllaborg/pm11-module (README, schematic V0.2, dimension drawing) and the FM5327 datasheet.
- Matched to the owner's part by the Amazon listing's title, so check that its pins are printed VBAT, 5V and 3V3.
- To test: FM5327-type chips can switch off at light load (120 mA in the datasheet's default). The PM11's maker lists
  much smaller loads as working, but does not say how the chip is set.
- To know: the maker says there is no low-battery cutoff. Recharge when one light is left.
- Checks: KiCad rules 0 violations; schematic, wiring table, firmware and ADV pins agree; no breadboard hole used twice.

## 2026-12-28, version 2: d-pad and buttons dropped
Owner's decision: "I am ready to give up D-Pad and pushbuttons on Lavfin for better compatibility."

- Firmware: the button chip (MCP23017) driver, its key map and its two status lines are gone. Both images are rebuilt.
- Hardware: ten LAFVIN positions (4, 5, 11, 12, 13, 14, 21, 39, 40, 47) are left empty. The MCP23017 module and up to
  18 wires are no longer needed. The other 16 wires to the LAFVIN board are unchanged.
- Drawings: the buttons page is gone, Battery is now stage 7, and there is a pin comparison chart
  (`hardware/diagrams/9-pin-comparison.png`).
- GPIOs: none changed. 21 of 27 signals already matched the Cardputer ADV. The other six are fixed by the ESP32-S3
  module (five screen pins) and the board's USB serial chip (infrared), not by the buttons.

### Audit
| Check | Result |
|---|---|
| Unit tests | 11 of 11 pass (the twelfth tested the removed button map) |
| Firmware builds | Both succeed: advmax and keyboard-example |
| Start-up order | M5Cardputer is constructed before app code in both |
| KiCad electrical rules | 0 violations |
| Schematic, wiring table, firmware and ADV pins | Agree: 27 signals, 13 LAFVIN positions |
| Does that check catch faults? | Yes: two deliberate wiring errors were both reported |
| Leftover button code or parts | None found in the source, the image or the schematic |
| Breadboard holes | 42 used, none twice |

Not checked: nothing has been flashed, wired or measured on hardware.

## 2026-12-28, version 1
First firmware, schematic and wiring diagrams.
