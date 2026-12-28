# ADV Max: parts and build checklist

Version 7, 2026-12-28. Everything here is desk work. Nothing has been cut, flashed, wired or measured. Each step
names the drawing to follow in `hardware/diagrams/`.

## Parts
| Part | Job | Status |
|---|---|---|
| LAFVIN retro game kit: board, 2.4 in screen, amplifier, card reader, speaker, ESP32-S3 N16R8 | Screen, sound, microSD, RESET and GO | Owned |
| ESP32-S3 screw terminal breakout | Holds the ESP32-S3 | Owned |
| NULLLAB PM11 battery board | Battery, charger, 5 V, switch | Owned |
| Seeed Grove Infrared Emitter | Infrared | Owned |
| M5Stack Tab5 Keyboard | Keyboard | Ordered |
| M5Stack CardKB2 | Spare keyboard | Ordered |
| M5Stack Unit DoF9 (BMI270 and BMM350) | Motion | Ordered |
| M5Stack 1 to 3 Hub | Optional: splits one Grove port into three | Ordered |
| M5Stack I2C Hub 1 to 6 (PCA9548A) | Not used for ADV parts: software cannot see through it | Ordered |
| M5Stack Atomic Audio-3.5 Base | Required: sound chip, microphone, headphone jack | Confirmed for the build. Not seen on the order list |
| M5Stack Atomic Voice Base | Optional: takes the Audio-3.5 Base's place on the same wires. Same sound chip, no headphone jack | Ordered |
| 1N5817 diode, two 100 k resistors, 100 nF capacitor | Battery feed and level | To find or buy |
| Perfboard about 40 x 70 mm, 2 x 7 socket 2.54 mm, three Grove (HY2.0-4P) sockets | Bay board | To find or buy |
| Jumper wires: about 20 male to male, 5 female to male; hook-up wire | Wiring | To find or buy |
| 2.4 GHz antenna with IPEX plug, or an IPEX to SMA pigtail and SMA antenna | External antenna | To find or buy, once the board's antenna link is checked |
| Half-size breadboard | Only for testing before the bay board is built | Optional |

## Steps
Unplug USB and switch the battery off before changing any wire. Test after each step.

1. **Meter checks 1 to 6** in the wiring plan, with the ESP32-S3 out of the LAFVIN board. Add: beep MENU to position 5,
   OPTION to position 4, an UP pad to position 11, and the other leg of each to GND.
2. **Back up and flash** (README, "Flash"). Only USB connected.
3. **Power, screen and two buttons**, 11 wires: `3-power-and-screen`. Do this before cutting, so a fault found now is
   not blamed on the saw.
4. **Keyboard**: `4-keyboard`. Meter check 7 first.
5. **SD card and sound**, 7 wires: `5-sd-and-sound`.
6. **Audio base, motion, infrared**, one at a time: `6-mic-motion-infrared`.
7. **Battery**: `7-battery`.
8. **Cut the LAFVIN board** at 75 mm: `hardware/diagrams/1-lafvin-ports.png`. Unplug the three modules, unsolder UP and
   SW-B, saw, file, then repeat the beeps from step 1 and the shorts check. Run every test again.
9. **Bay board**: `8b-expansion-bay`. Move the shared 3V3, GND, SDA and SCL wires from the breadboard to it.
10. **Case**: `8-case-layout` and `docs/case-layout.md`. Measure the real parts and the stack height first.

## What cannot be finished at a desk
- Whether the cut loses a trace: the back of the board has not been seen.
- Whether the 5V terminal gives 5 V on USB (meter check 6). The audio base depends on it.
- Which antenna the ESP32-S3 board uses as delivered.
- Whether the PM11 stays on at light load.
- Case depth and a printable model: they need the real stack measured.
- Ready-made ADV apps: `docs/ready-made-apps.md` is a study. Nothing is built.
