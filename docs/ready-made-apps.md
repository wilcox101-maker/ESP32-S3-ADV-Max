# Running ready-made Cardputer ADV apps

A study, 2026-12-28. Nothing here has been built or tested.

## What stops a ready-made ADV `.bin` today
| Barrier | Why |
|---|---|
| Screen pins | The ADV drives its screen on GPIO33 to 37. This module has no pads for 33 and 34, and 35 to 37 run its PSRAM |
| Screen settings | ADV apps switch colour inversion on. LAFVIN's panel needs it off, so colours would come out negative. Red and blue may also be swapped. M5GFX also reads the panel's ID before it starts |
| Keyboard | ADV apps read a TCA8418 keyboard chip at I2C address 0x34, and use it to tell an ADV from the first Cardputer. The Tab5 Keyboard answers at 0x6D |
| Infrared | ADV apps use GPIO44. Ours is on GPIO21 |
| Speaker | Ready-made apps do not switch on the audio base's speaker amplifier (I2C 0x43). Headphones should still work |

## Three ways round it
1. **Rebuild from source** (works today in principle). For open-source apps this stays the best route.
2. **A converter on the PC.** In apps built with recent M5GFX the screen settings are plain data tables. In the real
   Poseidon ADV images the pin bytes `24 23 ff 22` (clock, data, none, DC) and `25 21` (select, reset) were found three
   times each. A tool could rewrite the pins, inversion, colour order and ID check, then repair the image's checksum.
   Apps built with older M5GFX hold these as instructions, not data, so they are harder.
3. **A pass-through at start-up** (the "interpreter"). The ESP32-S3 can copy one pin's input straight to another pin
   in hardware: signals 208 to 212 in its GPIO matrix, exactly five, the number of screen pins that moved. A small
   start-up hook could set this before any app runs, so an unchanged app that drives 33 to 37 would appear on our pins.
   Limits: the PSRAM must stay off (ADV apps do not use it), the panel ID read-back does not pass through, and the
   colour inversion problem remains.

Whichever is chosen, the keyboard still needs a bridge: a small board (one of the spare ESP32-S3 boards would do) that
answers at 0x34 as a TCA8418 and passes on the Tab5 Keyboard's keys.

## Recommendation
Rebuild from source where the source exists. If closed apps matter, build the converter and the keyboard bridge next,
and keep the pass-through for older apps. Any test needs the owner's go to flash.

## Sources
- ESP32-S3 Technical Reference Manual, section 5.5.1 (GPIO matrix signals 208 to 212).
- M5GFX source: panel detection (command 0x04) and `pinMode` in `common.inl`. M5Unified 0.3.1: ADV detection at 0x34.
- Cardputer ADV pins: docs.m5stack.com/en/core/Cardputer-Adv.
- Corrects an earlier statement in this project that only a Stamp-S3A could run ready-made apps. A Stamp-S3A would
  also need the 0x34 keyboard.
