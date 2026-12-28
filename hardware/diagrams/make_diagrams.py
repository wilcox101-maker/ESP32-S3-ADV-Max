"""Draws the wiring diagrams, one per build stage, from hardware/wiring.py.
Run: python make_diagrams.py, then node render.js for the PNG and PDF copies."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
sys.dont_write_bytecode = True
from parts import *  # noqa: E402,F403
from wiring import GPIO_ALIAS, HUB, MCU  # noqa: E402

W, H = 320, 200
FAINT = "#6a727c"


def page(number, title, subtitle, body, table=(), notes=(), table_at=(226, 32), heads=("ESP32-S3 terminal", "LAFVIN position", "Signal"), notes_at=None):
    s = rect(0, 0, W, H, "#fcfcfa") + text(12, 13, title, 6.2, weight=700) + text(12, 20, subtitle, 3, "#4a525c")
    s += body
    tx, ty = table_at
    if table:
        s += text(tx + 8, ty, heads[0], 2.3, FAINT, weight=600) + text(tx + 33, ty, heads[1], 2.3, FAINT, weight=600) + text(tx + 58, ty, heads[2], 2.3, FAINT, weight=600)
        s += line(tx, ty + 1.6, W - 8, ty + 1.6, "#c6cbd1", 0.25)
    for i, (colour, a, b, what) in enumerate(table):
        y = ty + 6.4 + i * 5.6
        s += rect(tx, y - 2.3, 5.6, 2.6, colour, 1.2, 'stroke="#1d232b" stroke-width=".2"')
        s += text(tx + 8, y, a, 3, weight=700) + text(tx + 33, y, b, 3, weight=700) + text(tx + 58, y, what, 2.6)
    nx, ny = notes_at or (tx, ty + 14 + len(table) * 5.6)
    for i, note in enumerate(notes):
        s += text(nx, ny + i * 4.4, note[2:] if note.startswith("# ") else note, 2.75, "#1d232b", weight=700 if note.startswith("# ") else 400)
    s += text(12, H - 5, "Drawn to scale from maker drawings and photos. The breakout is a typical one, so go by the printed labels. Not yet tested on hardware.", 2.4, FAINT)
    s += text(W - 8, H - 5, f"ADV Max  |  {number}", 2.4, FAINT, "end")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}mm" height="{H}mm" font-family="Inter, Segoe UI, Arial, sans-serif">'
            f"{DEFS}{s}</svg>")


def hub_table(colours, words):
    return [(c, MCU.get(sig, sig).replace("TX", "43 (TX)"), HUB.get(sig, sig), words[sig]) for sig, c in colours.items()]


def from_left(bo, name, lane, top):
    """Leave a left-hand terminal and climb over the breakout to height `top`."""
    x, y, _ = bo.at(name)
    return [(x, y), (bo.x - lane, y), (bo.x - lane, top)]


def overview():
    hx, hy = 40, 27
    px = 48.96 / 320  # the real home screen, 320 x 240
    s = rect(15.2, 3.2, 48.96, 36.72, "#0b1016") + rect(15.2, 3.2, 48.96, 28 * px, "#1a2430") + text(16.7, 6.2, "ADV Max", 2.4, "#ff9d1c", weight=600)
    for i, name in enumerate(("Keyboard", "Screen", "Speaker", "SD card", "Microphone", "Motion", "Infrared", "Wi-Fi", "System")):
        y = 3.2 + (32 + i * 20) * px
        if i == 0:
            s += rect(15.2 + 6 * px, y, 308 * px, 19 * px, "#ff9d1c", 0.5)
        s += text(17.7, y + 2.1, name, 1.9, "#10151c" if i == 0 else "#e8edf4", weight=500)
    s = lafvin_front(screen=s)
    front = group(s, hx, hy)
    kb = Tab5Keyboard(18, 112)
    s = f'<g transform="translate(0 0)">{front}</g>' + kb.draw()
    bo = Breakout(176, 27)
    s += bo.draw() + bo.antenna(label=False) + text(218, 118, "External antenna, on the IPEX socket if fitted", 2.4, FAINT)
    s += text(82, 25, "LAFVIN board, cut to 84.6 x 75 mm", 2.8, FAINT, "middle") + text(207, 25, "ESP32-S3 in its screw terminal breakout", 2.8, FAINT, "middle")
    s += text(150, 149, "M5Stack Tab5 Keyboard", 2.8, FAINT) + text(150, 153.4, "128 x 59.4 x 13.1 mm", 2.8, FAINT)
    drawn, _ = audio_base(196, 122)
    s += drawn + headphone_plug(208, 170) + text(224, 139, "M5Stack Atomic Audio-3.5 Base", 2.8, FAINT) + text(224, 143.4, "24 x 48 x 17.5 mm, pin side", 2.8, FAINT) + text(224, 167, "3.5 mm headphone jack", 2.8, FAINT)
    steps = ["# Build order", "1. Meter checks (wiring plan)", "2. Flash the firmware over USB, nothing else wired", "3. Power, screen, two buttons: 11 wires", "4. Keyboard: 5 wires, plus 4 to the breadboard",
             "5. SD card and sound: 7 wires", "6. Headphones, microphone, motion, infrared", "7. Battery", "", "# Every time", "Unplug USB before changing a wire.", "Test after each stage.", "To undo a stage, pull its wires."]
    return page("Overview", "ADV Max: how the parts fit together", "The same scale for every part. The breakout sits behind or beside the LAFVIN board, joined by jumper wires.", s, notes=steps, notes_at=(246, 33))


def screen_stage():
    colours = {"GND": BLACK, "5V": RED, "LCD_SCLK": BLUE, "LCD_MOSI": GREEN, "LCD_RST": WHITE, "LCD_CS": YELLOW, "3V3": ORANGE, "LCD_DC": PURPLE, "LCD_BL": GREY, "BTN_RST": TEAL, "BTN_GO": PINK}
    words = {"BTN_RST": "MENU button: RESET", "BTN_GO": "OPTION button: GO", "GND": "Ground", "5V": "5 V", "LCD_SCLK": "Screen clock", "LCD_MOSI": "Screen data", "LCD_RST": "Screen reset", "LCD_CS": "Screen select", "3V3": "3.3 V", "LCD_DC": "Screen DC", "LCD_BL": "Backlight"}
    bo, lv = Breakout(24, 46), LafvinRear(126, 36)
    s = bo.draw([(MCU.get(k, k), c) for k, c in colours.items()]) + bo.antenna() + lv.draw([(HUB.get(k, k), c) for k, c in colours.items()])
    for i, sig in enumerate(["GND", "5V", "LCD_SCLK", "LCD_MOSI", "LCD_RST", "LCD_CS", "3V3", "BTN_RST"]):
        tx, ty, _ = bo.at(MCU.get(sig, sig), 0) if sig != "GND" else bo.at("GND", 0)
        px, py, _ = lv.at(HUB.get(sig, sig))
        lane, gap = bo.x + bo.W + 8 + i * 3.6, py + 3 + i * 2.55
        s += wire([(tx, ty), (lane, ty), (lane, gap), (px, gap), (px, py)], colours[sig]) + plug(px, py)
    for i, sig in enumerate(["LCD_DC", "LCD_BL", "BTN_GO"]):
        px, py, _ = lv.at(HUB[sig])
        top = 33 - i * 4
        s += wire(from_left(bo, MCU[sig], 5 + i * 4, top) + [(px, top), (px, py)], colours[sig]) + plug(px, py)
    s += lv.tags([(HUB.get(k, k), c) for k, c in colours.items()])
    notes = ["# Watch for", "Terminal 47 goes to position 15, and 38 goes to 6.", "RST goes to position 5 and terminal 0 to position 4.", "Every other wire here keeps its number.", "Keep the screen wires near 10 cm. They are drawn", "longer here so you can follow them.",
             "", "# Pass", "The home screen shows, with correct colours", "and the backlight on. MENU restarts it."]
    return page("Stage 3", "Power, screen and two buttons", "Eleven wires. ESP32-S3 breakout on the left, back of the LAFVIN board on the right, both with USB away from you as drawn.".replace(", both with USB away from you as drawn", ""), s, hub_table(colours, words), notes)


def sound_stage():
    colours = {"SD_CS": YELLOW, "SD_CLK": BLUE, "SD_MOSI": GREEN, "SD_MISO": PURPLE, "I2S_BCLK": GREY, "I2S_WS": BROWN, "I2S_DOUT": PINK}
    words = {"SD_CS": "SD select", "SD_CLK": "SD clock", "SD_MOSI": "SD data to card", "SD_MISO": "SD data from card", "I2S_BCLK": "Sound bit clock", "I2S_WS": "Sound word clock", "I2S_DOUT": "Sound data"}
    bo, lv = Breakout(28, 50), LafvinRear(126, 40)
    s = bo.draw([(MCU[k], c) for k, c in colours.items()]) + bo.antenna(clear=4) + lv.draw([(HUB[k], c) for k, c in colours.items()])
    right = bo.x + bo.W
    gap = {"SD_CS": 53, "SD_CLK": 57, "SD_MOSI": 61, "SD_MISO": 65}
    for sig, lane in (("SD_MOSI", 9), ("SD_CS", 14)):
        tx, ty, _ = bo.at(MCU[sig])
        px, py, _ = lv.at(HUB[sig])
        s += wire([(tx, ty), (right + lane, ty), (right + lane, gap[sig]), (px, gap[sig]), (px, py)], colours[sig]) + plug(px, py)
    for i, sig in enumerate(["SD_MISO", "SD_CLK"]):
        px, py, _ = lv.at(HUB[sig])
        s += wire(from_left(bo, MCU[sig], 4 + i * 3.4, 46 - i * 3.4) + [(right + 20 + i * 4, 46 - i * 3.4), (right + 20 + i * 4, gap[sig]), (px, gap[sig]), (px, py)], colours[sig]) + plug(px, py)
    for i, sig in enumerate(["I2S_BCLK", "I2S_DOUT", "I2S_WS"]):
        px, py, _ = lv.at(HUB[sig])
        top = 37.6 - i * 3.4
        s += wire(from_left(bo, MCU[sig], 10.8 + i * 3.4, top) + [(px, top), (px, py)], colours[sig]) + plug(px, py)
    s += lv.tags([(HUB[k], c) for k, c in colours.items()])
    notes = ["# Watch for", "All seven numbers change between the two ends.", "Sound data goes to position 3 in LAFVIN's code, but", "their web guide says 8. Use the one that beeped in", "meter check 1.", "The eleven wires from stage 3 stay in place.", "Terminal 43 may be printed TX.", "The headphone jack comes with stage 6.",
             "", "# Pass", "The card lists its files and the speaker plays a tone."]
    return page("Stage 5", "SD card and sound", "Seven wires, added to the eleven from stage 3 (not drawn).", s, hub_table(colours, words), notes)


BUS = {3: ("SDA", YELLOW), 5: ("SCL", WHITE)}


def feed(bo, bb, faint=False):
    """3V3, GND, SDA and SCL from the breakout to the breadboard."""
    s = ""
    right = bo.x + bo.W
    for i, (term, nth, colour, hole) in enumerate([("GND", 0, BLACK, ("GND", 1)), ("9", 0, WHITE, ("e", 5)), ("8", 0, YELLOW, ("e", 3)), ("3V3", 0, ORANGE, ("3V3", 1))]):
        tx, ty, _ = bo.at(term, nth)
        hx, hy = bb.at(*hole)
        lane = right + 5 + i * 3
        if hole[0] in ("GND", "3V3"):
            s += wire([(tx, ty), (lane, ty), (lane, hy), (hx, hy)], colour, faint=faint)
        else:
            below = bb.y + (28.5 if term == "8" else 26.4)
            s += wire([(tx, ty), (lane, ty), (lane, below), (hx, below), (hx, hy)], colour, faint=faint)
        s += circle(hx, hy, 0.75, "#17191c")
    return s


def keyboard_stage():
    bo, bb, kb = Breakout(16, 30), Breadboard(104, 30), Tab5Keyboard(94, 130)
    right = bo.x + bo.W
    s = bo.draw([("GND", BLACK), ("3V3", ORANGE), ("8", YELLOW), ("9", WHITE), ("11", GREEN)]) + bo.antenna() + bb.draw(BUS) + kb.draw()
    s += feed(bo, bb)
    # the plug, enlarged, with the wires going into it
    px, py, dx, dy = 104, 107, 11.4, 10
    header = kb.pin(0)[0]
    s += f'<path d="M{px - 6} {py + 16} L{px + 52} {py + 16} L{header + 4 * PITCH + 1.4} {kb.y + 1} L{header - 1.4} {kb.y + 1} Z" fill="#c9d3de" opacity=".55"/>'
    s += rect(px - 6, py - 6, 58, 22, "#17191c", 1.2)
    rows = [["INT", "SCL", "3V3", "GND", None], [None, "SDA", None, "GND", "GND"]]
    shades = {"INT": GREEN, "SCL": WHITE, "3V3": ORANGE, "GND": BLACK, "SDA": YELLOW}
    tx, ty, _ = bo.at("11")
    s += wire([(tx, ty), (right + 15.5, ty), (right + 15.5, 97), (px, 97), (px, py)], GREEN)
    hx, hy = bb.at("a", 5)
    s += wire([(hx, hy), (hx + 5.08, hy), (hx + 5.08, 92), (px + dx, 92), (px + dx, py)], WHITE) + circle(hx, hy, 0.75, "#17191c")
    hx, hy = bb.at("a", 3)
    s += wire([(hx, hy), (hx - 3.8, hy), (hx - 3.8, py + dy), (px + dx, py + dy)], YELLOW) + circle(hx, hy, 0.75, "#17191c")
    for name, col, colour, hole, edge, run in (("3V3", 2, ORANGE, ("3V3", 29), 7, 92), ("GND", 3, BLACK, ("GND", 28), 4, 96)):
        hx, hy = bb.at(*hole)
        lane = bb.x + bb.W + edge
        s += wire([(hx, hy), (lane, hy), (lane, run), (px + col * dx, run), (px + col * dx, py)], colour) + circle(hx, hy, 0.75, "#17191c")
    for r, row in enumerate(rows):
        for c, name in enumerate(row):
            x, y = px + c * dx, py + r * dy
            s += tag(x, y, name, shades[name], 2.3) if name else circle(x, y, 1.1, "#5c636c")
            if name == "GND" and (r, c) != (0, 3):
                s += rect(x - 3.2, y - 1.9, 6.4, 3.8, "none", 0.9, 'stroke="#8c949e" stroke-width=".25"')
    s += text(px + 55, py + 1, "The keyboard's plug, enlarged.", 2.4, weight=700) + text(px + 55, py + 5, "The three GND pins beep to", 2.4) + text(px + 55, py + 9, "each other: that end is GND.", 2.4)
    s += bb.tags(BUS)
    table = [(ORANGE, "3V3", "3V3", "Through the red rail"), (BLACK, "GND", "GND", "Through the blue rail"), (YELLOW, "8", "SDA", "Through column 3"), (WHITE, "9", "SCL", "Through column 5"), (GREEN, "11", "INT", "Direct, optional")]
    notes = ["# Before power", "Find the three joined GND pins with a meter, as", "in the enlarged plug. Swapping 3V3 and GND can", "destroy the keyboard.", "Never connect it to 5V.", "", "# Fitting a CardKB2 or CardKB v1.1 instead", "Black to GND, yellow to column 3,", "white to column 5.",
             "Red: 5V for a CardKB2, 3V3 for a v1.1.", "CardKB2: before joining yellow and white, power", "it alone and check both read 3.3 V or less."]
    return page("Stage 4", "Keyboard", "The breadboard shares 3V3, GND and the two bus wires, because later parts use them too. Female-to-male jumpers fit the keyboard's pins.", s, table, notes, heads=("ESP32-S3 terminal", "Keyboard pin", "Through"))


def audio_base(x, y):
    """M5Stack Atomic Audio-3.5 Base from its pin side, 24 x 48 mm, jack end down. Returns the drawing and each pin's position."""
    left, right = ["SCLK", "AOUT", "LRCK", "DSIN", "3V3"], ["GND", "5V", "SDA", "SCL"]
    body = rect(0, 0, 24, 48, "#a3a6a9", 2.2) + rect(1.8, 1.8, 20.4, 20.4, "#0f5a45", 1)
    body += header_pins(left, 3, 5, 0, PITCH, 1.8, 0.6, "start", None) + header_pins(right, 21, 5, 0, PITCH, -1.8, 0.6, "end", None)
    body += rect(9.5, 18.6, 5, 2.4, "#e9ecef", 0.4) + rect(9.9, 19, 2, 1.6, "#59616b", 0.3) + text(13.6, 17.9, "MIC SWITCH", 1.3, "#e9ecef", "middle", 600)
    body += "".join(circle(5 + c * 2.33, 27 + r * 2.33, 0.62, "#3a3e44") for r in range(7) for c in range(7))
    body += rect(8.2, 45.4, 7.6, 2.6, "#17191c", 0.5)
    pins = {n: (x + 3, y + 5 + k * PITCH) for k, n in enumerate(left)} | {n: (x + 21, y + 5 + k * PITCH) for k, n in enumerate(right)}
    return group(body, x, y), pins


def headphone_plug(x, y):
    """A 3.5 mm plug just below the jack at x, y, with its cable."""
    return (rect(x - 1.75, y + 0.6, 3.5, 4, "#d9b55b", 0.5) + line(x - 1.75, y + 2, x + 1.75, y + 2, "#17191c", 0.35) + line(x - 1.75, y + 3.3, x + 1.75, y + 3.3, "#17191c", 0.35)
            + rect(x - 2.8, y + 4.6, 5.6, 5, "#2b2f35", 1) + f'<path d="M{x} {y + 9.6}q0 3 6 3h12" fill="none" stroke="#2b2f35" stroke-width="1.6" stroke-linecap="round"/>')


def addons_stage():
    bo, bb = Breakout(20, 38), Breadboard(112, 34)
    right = bo.x + bo.W
    vx, vy = 124, 131
    used = [("41", GREY), ("TX", BROWN), ("42", PINK), ("46", TEAL), ("21", PURPLE), ("5V", RED), ("GND", BLACK), ("3V3", ORANGE), ("8", YELLOW), ("9", WHITE)]
    s = bo.draw(used) + bo.antenna(clear=14.5) + bb.draw(BUS)
    s += feed(bo, bb, faint=True)
    drawn, pin_at = audio_base(vx, vy)
    s += drawn + headphone_plug(vx + 12, vy + 48)
    s += text(vx + 27, vy + 31, "Atomic Audio-3.5 Base,", 2.6, weight=600) + text(vx + 27, vy + 34.6, "pin side", 2.6, weight=600) + text(vx + 27, vy + 46, "3.5 mm headphone jack", 2.6, weight=600)
    lanes = {"I2S_DIN": ("AOUT", TEAL), "I2S_DOUT": ("DSIN", PINK), "I2S_WS": ("LRCK", BROWN), "I2S_BCLK": ("SCLK", GREY)}
    for sig, (pin, colour) in lanes.items():
        tx, ty, side = bo.at(MCU[sig])
        px, py = pin_at[pin]
        if side > 0:
            s += wire([(tx, ty), (right + 20, ty), (right + 20, py), (px, py)], colour)
        else:
            low = bo.y + bo.H + 3 + {"DSIN": 3.2, "LRCK": 0, "SCLK": 6.4}[pin]
            out = {"DSIN": 7.4, "LRCK": 4, "SCLK": 10.8}[pin]
            up = right + {"DSIN": 24, "LRCK": 27.4, "SCLK": 30.8}[pin]
            s += wire([(tx, ty), (bo.x - out, ty), (bo.x - out, low), (up, low), (up, py), (px, py)], colour)
        s += circle(px, py, 0.8, "#17191c")
    tx, ty, _ = bo.at("5V")
    px, py = pin_at["5V"]
    s += wire([(tx, ty), (right + 2.6, ty), (right + 2.6, 30), (bb.x + bb.W + 14, 30), (bb.x + bb.W + 14, py), (px, py)], RED) + circle(px, py, 0.8, "#17191c")
    for name, hole, run, out in (("SCL", ("c", 5), 98, 31), ("SDA", ("c", 3), 101, 28)):
        hx, hy = bb.at(*hole)
        px, py = pin_at[name]
        s += wire([(hx, hy), (hx - 1.27, hy), (hx - 1.27, run), (vx + out, run), (vx + out, py), (px, py)], YELLOW if name == "SDA" else WHITE) + circle(hx, hy, 0.75, "#17191c") + circle(px, py, 0.8, "#17191c")
    hx, hy = bb.at("GND", 29)
    px, py = pin_at["GND"]
    s += wire([(hx, hy), (bb.x + bb.W + 10, hy), (bb.x + bb.W + 10, py), (px, py)], BLACK) + circle(hx, hy, 0.75, "#17191c") + circle(px, py, 0.8, "#17191c")
    # BMI270 module
    mx, my = 176, 112
    s += group(rect(0, 0, 15, 14, "#5a2d91", 0.8) + rect(5.5, 6.5, 3, 2.5, "#0d0f12", 0.2) + header_pins(["VCC", "GND", "SCL", "SDA"], 3.7, 2, PITCH, 0, 0, 3.1, "middle", None).replace('font-size="1.7"', 'font-size="1.05"'), mx, my)
    s += text(mx + 7.5, my + 18, "BMI270 module", 2.6, weight=600, anchor="middle")
    for i, (colour, hole, run) in enumerate(((ORANGE, ("3V3", 25), None), (BLACK, ("GND", 26), None), (WHITE, ("b", 5), 104), (YELLOW, ("b", 3), 107))):
        hx, hy = bb.at(*hole)
        px = mx + 3.7 + i * PITCH
        if run is None:
            edge = bb.x + bb.W + (3 if i else 6)
            s += wire([(hx, hy), (edge, hy), (edge, 95 - i * 3), (px, 95 - i * 3), (px, my + 2)], colour)
        else:
            s += wire([(hx, hy), (hx + 1.27, hy), (hx + 1.27, run), (px, run), (px, my + 2)], colour)
        s += circle(hx, hy, 0.75, "#17191c") + circle(px, my + 2, 0.8, "#17191c")
    # Grove infrared emitter, 20 x 20 mm
    at, gx, gy = bb.at, 238, 134
    pins = {"SIG": gy + 6.2, "NC": gy + 8.7, "VCC": gy + 11.2, "GND": gy + 13.7}
    s += group(rect(0, 0, 20, 20, "#12509e", 1) + rect(0.8, 4.4, 7, 11.2, "#efe9d6", 0.5) + circle(16.4, 10, 2.5, "#5c4f8c", 'stroke="#37305a" stroke-width=".3"') + circle(15.7, 9.3, 0.7, "#a79cd8")
               + "".join(text(8.6, y - gy + 0.6, n, 1.6, "#e9ecef", weight=600) for n, y in pins.items()), gx, gy)
    s += text(gx + 22, gy + 6, "Grove Infrared Emitter", 2.6, weight=700) + text(gx + 22, gy + 10, "Yellow wire: signal", 2.4) + text(gx + 22, gy + 13.6, "White wire: leave free", 2.4) + text(gx + 22, gy + 17.2, "Red: 3V3   Black: GND", 2.4)
    tx, ty, _ = bo.at("21")
    s += wire([(tx, ty), (bo.x - 4, ty), (bo.x - 4, 22.8), (219, 22.8), (219, pins["SIG"]), (gx + 2, pins["SIG"])], PURPLE)
    for colour, hole, top, lane, pin in ((ORANGE, ("3V3", 22), 25.2, 216, "VCC"), (BLACK, ("GND", 19), 27.6, 213, "GND")):
        hx, hy = at(*hole)
        s += wire([(hx, hy), (hx, top), (lane, top), (lane, pins[pin]), (gx + 2, pins[pin])], colour) + circle(hx, hy, 0.75, "#17191c")
    s += "".join(circle(gx + 2, y, 0.8, "#17191c") for n, y in pins.items() if n != "NC")
    s += bb.tags(BUS)
    table = [(GREY, "41", "SCLK", "Audio base"), (BROWN, "43 (TX)", "LRCK", "Audio base"), (PINK, "42", "DSIN", "Audio base, sound"), (TEAL, "46", "AOUT", "Audio base, mic"), (RED, "5V", "5V", "Audio base"),
             (ORANGE, "3V3 rail", "VCC, red", "Motion, infrared"), (BLACK, "GND rail", "GND", "All three"), (YELLOW, "8, column 3", "SDA", "Both"), (WHITE, "9, column 5", "SCL", "Both"), (PURPLE, "21", "Yellow wire", "Grove infrared")]
    notes = ["Terminals 41, 42, 43 and 5V now hold two wires each.", "Thin wires were fitted in the keyboard stage.", "Fit the audio base only if meter check 6 read about 5 V.", "It makes its own 3.3 V, so its 3V3 pin stays empty."]
    lines = ["# Add one part, run its test, then add the next", "Audio base: the Speaker and Microphone tests, then plug in", "headphones at low volume. Motion: the Motion test. Infrared:", "the Infrared test, seen through a phone camera.", "",
             "# Headphones", "Plugging in mutes the base's speaker, as on the ADV. To", "silence the LAFVIN speaker too, pull its three sound wires", "(positions 9, 10 and 3) once the base works.", "Set the base's switch to ON to keep its own microphone live."]
    for i, words in enumerate(lines):
        s += text(12, 148 + i * 4.3, words.removeprefix("# "), 2.6, weight=700 if words.startswith("# ") else 400)
    return page("Stage 6", "Headphones, microphone, motion and infrared", "Three separate add-ons. The audio base and motion sensor share the keyboard's two bus wires.", s, table, notes, heads=("From", "To pin", "Part"), notes_at=(226, 102))


def battery_stage():
    bo, bb = Breakout(20, 36), Breadboard(112, 104)
    right, at = bo.x + bo.W, bb.at
    s = bo.draw([("5V", RED), ("GND", BLACK), ("10", GREEN)]) + bo.antenna()
    s += bb.draw()
    # PM11 board, from the maker's dimension drawing (56 x 40 mm)
    px, py = 126, 42
    cols = PM11_COLS
    s += group(pm11_board(), px, py) + text(px + 28, py + 44.4, "NULLLAB PM11, 56 x 40 mm", 2.6, weight=600, anchor="middle")
    # 5 V through the diode
    tx, ty, _ = bo.at("5V")
    x5, lane = px + cols[2], right + 13
    s += wire([(x5, py + 3.9), (x5, 32), (114, 32)], RED) + wire([(104, 32), (lane, 32), (lane, ty), (tx, ty)], RED) + circle(x5, py + 3.9, 0.75, "#17191c")
    s += line(103, 32, 115, 32, "#a9adb2", 0.6) + rect(106.4, 30.65, 5.2, 2.7, "#17191c", 0.5) + rect(107.1, 30.65, 0.8, 2.7, "#e9ecef")
    s += text(107, 37, "1N5817, stripe", 2.2, anchor="middle") + text(107, 40, "towards ESP32-S3", 2.2, anchor="middle")
    # ground
    tx, ty, _ = bo.at("GND")
    rail, g2, gx = at("GND", 1), at("GND", 20), px + cols[0]
    s += wire([(tx, ty), (right + 9, ty), (right + 9, rail[1]), rail], BLACK, faint=True) + circle(*rail, 0.75, "#17191c")
    s += wire([(gx, py + 1.4), (gx, 37), (119.4, 37), (119.4, 96), (g2[0], 96), g2], BLACK) + circle(*g2, 0.75, "#17191c") + circle(gx, py + 1.4, 0.75, "#17191c")
    # battery level: divider in columns 30 (VBAT) and 25 (sense)
    bx, a30 = px + cols[1], at("a", 30)
    s += wire([(bx, py + 3.9), (bx, 27.4), (a30[0], 27.4), a30], ORANGE) + circle(*a30, 0.75, "#17191c") + circle(bx, py + 3.9, 0.75, "#17191c")
    s += resistor(*at("c", 25), *at("c", 30), ["#8b4a22", "#111", "#f3c613", "#c9a24a"]) + resistor(*at("b", 25), *at("GND", 25), ["#8b4a22", "#111", "#f3c613", "#c9a24a"])
    c1, c2 = at("a", 23), at("GND", 23)
    s += line(*at("d", 25), *at("d", 23), GREEN, 0.9) + line(*c1, *c2, "#a9adb2", 0.5) + circle((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2, 1.7, "#d9913a", 'stroke="#a5661a" stroke-width=".2"')
    tx, ty, _ = bo.at("10")
    s += wire([(tx, ty), (right + 5, ty), (right + 5, bb.y + 28.4), (at("e", 25)[0], bb.y + 28.4), at("e", 25)], GREEN) + circle(*at("e", 25), 0.75, "#17191c")
    table = [(RED, "5V, red pin", "5V, through the diode", ""), (BLACK, "VBAT, black pin", "Blue GND rail", ""), (ORANGE, "VBAT, red pin", "Column 30", ""), (GREEN, "Column 25", "Terminal 10", "")]
    notes = ["# On the breadboard", "100 k from column 30 to 25.", "100 k from column 25 to the blue GND rail.", "Green link from 25 to 23, then 100 nF from 23 to GND.", "The faint GND wire is already fitted.", "If three wires won't fit in the 5V terminal, join them", "with a lever connector.", "",
             "# Before connecting", "Check with a meter: 5V pin about 5 V, VBAT 3.0 to 4.2 V.", "Leave the PM11's 3V3 pins empty.", "",
             "# Every day", "To charge: switch ON, USB-C into the PM11.", "Recharge when only one of its lights is lit.", "Before plugging USB into the ESP32-S3: switch the PM11", "OFF and unplug its USB-C, until meter check 6 is done.", "", "# Pass", "The ADV Max runs from the battery for five minutes", "without the PM11 switching itself off."]
    return page("Stage 7", "Battery and power switch", "Fit this last, after everything works on USB. The PM11 holds the battery, charger, 5 V supply and switch.", s, table, notes, heads=("PM11", "To", ""))


# Cardputer ADV pins: docs.m5stack.com/en/core/Cardputer-Adv.
COMPARISON = [
    ("Screen", [("Clock", "LCD_SCLK", 36), ("Data", "LCD_MOSI", 35), ("Select", "LCD_CS", 37), ("Data/command", "LCD_DC", 34), ("Reset", "LCD_RST", 33), ("Backlight", "LCD_BL", 38)]),
    ("Shared bus and keyboard", [("SDA: keyboard, sound, motion", "I2C_SDA", 8), ("SCL: keyboard, sound, motion", "I2C_SCL", 9), ("Keyboard interrupt", "KB_INT", 11)]),
    ("microSD", [("Select", "SD_CS", 12), ("Clock", "SD_CLK", 40), ("Data to card", "SD_MOSI", 14), ("Data from card", "SD_MISO", 39)]),
    ("Sound", [("Bit clock", "I2S_BCLK", 41), ("Word clock", "I2S_WS", 43), ("Speaker data", "I2S_DOUT", 42), ("Microphone data", "I2S_DIN", 46)]),
    ("Other", [("Infrared transmitter", "IR_TX", 44), ("Battery level", "VBAT_SENSE", 10), ("GO button", "BTN_GO", 0), ("Grove G1", "GROVE_G1", 1), ("Grove G2", "GROVE_G2", 2)]),
    ("Expansion header", [("Reset", "EXT_RST", 3), ("Interrupt", "EXT_INT", 4), ("Select", "EXT_CS", 5), ("Busy", "EXT_BUSY", 6), ("Serial TX", "EXT_TX", 13), ("Serial RX", "EXT_RX", 15)]),
]


OFF_BOARD = {  # signals that go to an added part, not to the LAFVIN board
    "I2C_SDA": "Keyboard, codec, BMI270", "I2C_SCL": "Keyboard, codec, BMI270", "KB_INT": "Tab5 Keyboard", "I2S_DIN": "Audio base AOUT",
    "IR_TX": "Grove Infrared Emitter", "VBAT_SENSE": "Battery divider", "GROVE_G1": "Free, for Grove", "GROVE_G2": "Free, for Grove",
}


def comparison():
    x, y, step, wide = 12, 30, 3.88, 196
    cols = (x + 3, x + 56, x + 86, x + 116, x + 150)
    arrows = [cx - 6.5 for cx in cols[2:]]

    def arrow(ax, ay, colour="#6b7480"):
        return line(ax - 6, ay - 1, ax, ay - 1, colour, 0.45) + f'<path d="M{ax} {ay - 2.1}l2.2 1.1l-2.2 1.1z" fill="{colour}"/>'

    def pill(px, py, label, colour, ink="#fff"):
        return rect(px - 1.5, py - 2.95, 15, 3.6, colour, 0.9) + text(px + 6, py - 0.1, label, 2.6, ink, "middle", 700)

    s = "".join(text(cx, y, h, 2.9, weight=700) for cx, h in zip(cols, ("Job", "ADV", "ESP32", "Adapter", "LAFVIN")))
    s += "".join(text(cx, y + 3.4, h, 2.1, FAINT) for cx, h in zip(cols, ("", "Cardputer ADV GPIO", "GPIO in our firmware", "Terminal label", "Rear socket position, or the added part")))
    s += line(x, y + 5, x + wide, y + 5, "#c6cbd1", 0.25)
    y += 5.2
    same = total = 0
    for heading, rows in COMPARISON:
        y += step
        s += rect(x, y - 2.95, wide, 3.8, "#e9edf2", 0.6) + text(x + 2, y, heading, 2.6, weight=700)
        for job, sig, adv in rows:
            y += step
            term = MCU[sig]
            ours = int(GPIO_ALIAS.get(term, term))
            match = ours == adv
            same, total = same + match, total + 1
            s += text(cols[0], y, job, 2.6) + pill(cols[1], y, adv, "#4a525c") + pill(cols[2], y, ours, "#2f9e4f" if match else "#c2571a") + pill(cols[3], y, term, "#1f56a8")
            s += "".join(arrow(ax, y) for ax in arrows[:2])
            if sig in HUB:
                s += arrow(arrows[2], y) + pill(cols[4], y, HUB[sig], "#1d232b")
                if sig == "I2S_DOUT":
                    s += text(cols[4] + 16, y, "or 8: meter check 1", 2.2, FAINT)
            else:
                s += text(cols[4] - 1.5, y, OFF_BOARD.get(sig, "Free, for expansion"), 2.3, "#8a929c")
            s += line(x, y + 1.1, x + wide, y + 1.1, "#eceff2", 0.2)
        if heading == "Sound":  # analogue, so it has no GPIO of its own
            y += step
            s += text(cols[0], y, "Headphone jack, 3.5 mm", 2.6) + text(cols[1] - 1.5, y, "ES8311", 2.3, "#8a929c") + text(cols[2] - 1.5, y, "No GPIO: analogue, from the sound chip", 2.3, "#8a929c") + text(cols[4] - 1.5, y, "On the audio base", 2.3, "#8a929c")
            s += line(x, y + 1.1, x + wide, y + 1.1, "#eceff2", 0.2)
    y += step
    s += rect(x, y - 2.95, wide, 3.8, "#e9edf2", 0.6) + text(x + 2, y, "Power", 2.6, weight=700)
    for job, pin in (("5 volts", "5V"), ("3.3 volts", "3V3"), ("Ground", "GND")):
        y += step
        s += text(cols[0], y, job, 2.6) + "".join(pill(cx, y, pin, "#6b7480") for cx in cols[2:]) + "".join(arrow(ax, y) for ax in arrows[1:])
    bx, ny = 222, 34
    for colour, words in (("#2f9e4f", "Same GPIO as the Cardputer ADV"), ("#c2571a", "Moved to another GPIO")):
        s += rect(bx, ny - 2.7, 5, 3.2, colour, 0.8) + text(bx + 7, ny, words, 2.6)
        ny += 5
    ny += 3
    for note in (f"# {same} of {total} jobs keep the ADV's GPIO.", "The five screen pins moved because this module has", "no pads for 33 and 34, and 35 to 37 run its PSRAM.", "Infrared moved because the USB serial chip drives 44.", "",
                 "# LAFVIN numbers", "A LAFVIN position is named after the GPIO that sat", "there on their board. It is a place, not our GPIO.", "", "# Buttons", "MENU is RESET (position 5 to RST).", "OPTION is GO. The rest are cut off."):
        s += text(bx, ny, note.removeprefix("# "), 2.6, weight=700 if note.startswith("# ") else 400)
        ny += 4.2
    out = page("Pin comparison", "Pin to pin: ADV to ESP32 to adapter to LAFVIN", "Read across a row to follow one signal from the Cardputer ADV's pin to the LAFVIN socket.", s)
    return out.replace("Drawn to scale from maker drawings and photos. The breakout is a typical one, so go by the printed labels. Not yet tested on hardware.", "ADV pins: docs.m5stack.com, Cardputer-Adv page. LAFVIN positions: LAFVIN's source code. Not yet tested on hardware.")


def ports_page():
    """Every socket and plug on the LAFVIN board, front and back, with what uses it now."""
    k, fx, fy = 1.18, 38, 34
    s = f'<g transform="translate({fx} {fy}) scale({k})">{group(lafvin_front(modules=False))}{offcut()}</g>'
    for name, (x, y, pins) in LAFVIN_SOCKETS.items():
        side = 1 if name == "microSD" else -1
        for i, pin in enumerate(pins):
            px, py = fx + k * x, fy + k * (y + i * PITCH)
            tx = fx + k * 84.6 + 5 if side > 0 else fx - 5
            s += line(px + side * 1.4, py, tx - side * 0.8, py, "#ff9d1c", 0.25) + text(tx, py + 0.8, pin, 2.2, anchor="start" if side > 0 else "end", weight=700)
    for x, y, a, b in ((fx - 5, fy + 5, "SCREEN", "end"), (fx - 5, fy + 48, "AMPLIFIER", "end"), (fx + k * 84.6 + 5, fy + 47.6, "TFCARD", "start")):
        s += text(x, y, a, 2.4, "#c2571a", b, 700)
    rx, ry = 176, 34
    rear = LafvinRear(0, 0)
    s += f'<g transform="translate({rx} {ry}) scale({k})">{rear.draw()}{offcut(False)}</g>'
    s += text(fx + 50, 31, "Front, with the three modules unplugged", 2.8, FAINT, "middle") + text(rx + 50, 31, "Back, with the ESP32-S3 board unplugged", 2.8, FAINT, "middle")
    rows = [("Screen socket, front", "8 holes", "2.4 in ST7789 screen", "Stays plugged in. Fed through the rear sockets."),
            ("Amplifier socket, front", "7 holes", "MAX98357A amplifier", "Stays plugged in. Its white 2-pin plug goes to the speaker."),
            ("TFCard socket, front", "8 holes", "microSD reader", "Stays plugged in. The card slides in from the board's right edge."),
            ("ESP32 sockets, back", "2 x 22 holes", "LAFVIN's ESP32-S3 board", "Board comes out. 18 jumper wires go in."),
            ("Speaker lead, back", "2 wires", "Glued speaker, red and black", "Runs round the edge to the amplifier's white plug."),
            ("MENU and OPTION, front", "2 buttons", "Push buttons to GND", "RESET (position 5 to RST) and GO (position 4 to terminal 0)."),
            ("UP pads, front", "4 pads", "Empty", "Kept for a later button, on position 11.")]
    y = 157
    for cx, head in zip((14, 66, 94, 146), ("Socket or plug", "Size", "What sits in it", "In the ADV Max")):
        s += text(cx, y, head, 2.4, FAINT, weight=600)
    s += line(12, y + 1.6, 232, y + 1.6, "#c6cbd1", 0.25)
    for i, row in enumerate(rows):
        for cx, cell in zip((14, 66, 94, 146), row):
            s += text(cx, y + 6 + i * 4.4, cell, 2.6, weight=700 if cx == 14 else 400)
    for i, note in enumerate(("# No USB, battery or headphone port", "LAFVIN's board has none of its own.", "USB is on the ESP32-S3 board.", "", "TFCard pin order is from LAFVIN's", "wiring table. Check the print.")):
        s += text(240, y + i * 4.6, note.removeprefix("# "), 2.6, weight=700 if note.startswith("# ") else 400)
    return page("LAFVIN ports", "LAFVIN board: every socket and plug", "The board is cut 75 mm from its top edge. The three modules on the front stay. Only the ESP32-S3 board on the back comes out.", s)


# EXT header rows as on M5Stack's Cardputer ADV page: even pin, odd pin; each with its name and its signal here.
EXT_ROWS = [((2, "5VIN", None), (1, "RESET", "EXT_RST")), ((4, "GND", "GND"), (3, "INT", "EXT_INT")), ((6, "5VOUT", "5V"), (5, "BUSY", "EXT_BUSY")),
            ((8, "SDA", "I2C_SDA"), (7, "SCK", "SD_CLK")), ((10, "SCL", "I2C_SCL"), (9, "MOSI", "SD_MOSI")), ((12, "TX", "EXT_TX"), (11, "MISO", "SD_MISO")),
            ((14, "RX", "EXT_RX"), (13, "CS", "EXT_CS"))]


def bay_page():
    """Where each pin of the expansion bay goes. A list, because twenty-odd wires drawn as lines would not be readable."""
    bo = Breakout(16, 36)
    names = {MCU.get(sig, sig) for row in EXT_ROWS for _, _, sig in row if sig} | {"1", "2", "8", "9"}
    s = bo.draw([(n, BLUE) for n in names]) + bo.antenna()
    s += text(47, 33, "Terminals the bay uses, in blue", 2.6, FAINT, "middle")

    def pill(x, y, label, colour="#1f56a8", ink="#fff", w=15):
        return rect(x, y - 2.9, w, 4, colour, 1) + text(x + w / 2, y + 0.2, label, 2.6, ink, "middle", 700)

    hx, hy, step = 158, 46, 8.6
    s += text(hx + 4, 34, "EXT header, 14 pins", 3.2, weight=700, anchor="middle") + text(hx + 4, 38.4, "Numbers and names as on M5Stack's ADV page", 2.3, FAINT, "middle")
    s += rect(hx - 3.4, hy - 4.6, 14.8, step * 6 + 9.2, "#17191c", 1.2)
    for r, (even, odd) in enumerate(EXT_ROWS):
        y = hy + r * step
        for (num, name, sig), px, side in ((even, hx, -1), (odd, hx + 8, 1)):
            s += rect(px - 2, y - 2, 4, 4, "#000", 0.3, 'stroke="#d9b55b" stroke-width=".5"') + (rect(px - 2.6, y - 2.6, 5.2, 5.2, "none", 0.3, 'stroke="#ff9d1c" stroke-width=".5"') if num == 1 else "")
            tx = px + side * 6
            s += text(tx, y + 0.9, f"{num}  {name}" if side > 0 else f"{name}  {num}", 2.7, anchor="start" if side > 0 else "end", weight=700)
            ex = tx + side * 21
            if sig is None:
                s += text(ex if side > 0 else ex, y + 0.9, "leave empty", 2.4, FAINT, "start" if side > 0 else "end")
            else:
                s += pill(ex if side > 0 else ex - 15, y + 0.9, MCU.get(sig, sig).replace("TX", "43 (TX)"), {"GND": "#23262b", "5V": "#d8342b"}.get(sig, "#1f56a8"))
    s += text(hx + 4, hy + 7 * step + 1, "Orange square: pin 1", 2.3, FAINT, "middle")
    gx, gy = 244, 44
    ports = [("Grove port, G1 and G2", "#17191c", [("Black", BLACK, "GND"), ("Red", RED, "5V"), ("Yellow", YELLOW, "2"), ("White", WHITE, "1")]),
             ("Grove port, I2C (two of these)", "#c62f2f", [("Black", BLACK, "GND"), ("Red", RED, "5V"), ("Yellow", YELLOW, "8"), ("White", WHITE, "9")])]
    for k, (title, edge, wires) in enumerate(ports):
        y0 = gy + k * 40
        s += text(gx, y0 - 4, title, 2.8, weight=700) + rect(gx, y0, 13, 26, "#f4f4f1", 1, f'stroke="{edge}" stroke-width=".9"')
        for i, (name, colour, term) in enumerate(wires):
            y = y0 + 4 + i * 6
            s += rect(gx + 3, y - 1, 7, 2, "#8c949e", 0.3) + line(gx + 13, y, gx + 24, y, "#1d232b", 1.5) + line(gx + 13, y, gx + 24, y, colour, 1.1)
            s += text(gx + 26, y + 0.9, name, 2.5) + pill(gx + 40, y + 0.9, term, {"GND": "#23262b", "5V": "#d8342b"}.get(term, "#1f56a8"))
    notes = ["# How to wire it", "Solder the three Grove sockets to one small board under the bay. The header sits at the case's top edge.", "Run one wire from each pin to the blue terminal named beside it.",
             "8, 9, 5V and GND carry several wires, so give each a strip of joined pads on the board and one wire to the terminal.", "The keyboard, audio base and battery divider join those same strips, so this board replaces the breadboard.", "",
             "# Take care", "SCK, MOSI and MISO are the microSD card's lines too, as on the ADV.", "A Grove unit fed from 5 V must hold yellow and white at 3.3 V. Measure it alone first.",
             "Unplug power before fitting anything to the EXT header."]
    for i, note in enumerate(notes):
        s += text(120, 124 + i * 4.5, note.removeprefix("# "), 2.6, weight=700 if note.startswith("# ") else 400)
    out = page("Expansion bay", "Expansion bay: EXT header and Grove ports", "Pin by pin. Read each pin's name, then the blue ESP32-S3 terminal its wire goes to.", s)
    return out.replace("Drawn to scale from maker drawings and photos. The breakout is a typical one, so go by the printed labels. Not yet tested on hardware.", "EXT pins: docs.m5stack.com, Cardputer-Adv page. The breakout is a typical one, so go by the printed labels. Not yet tested on hardware.")


def case_page():
    """Layout for a 3D printed case: the front as you hold it, and the back with its cover off."""
    W0, H0, K, top = 138.0, 138.0, 0.84, 37

    def mark(n, x, y):
        return circle(x, y, 2.5, "#c2571a") + text(x, y + 1.05, n, 3.1, "#fff", "middle", 700)

    shell = rect(-2.5, -2.5, W0 + 5, H0 + 5, "#d9dde2", 5, 'stroke="#6b7480" stroke-width=".4"') + rect(0, 0, W0, H0, "#f7f8f9", 3)
    # front
    f = shell + group(lafvin_front(screen=rect(15.2, 3.2, 48.96, 36.72, "#0b1016") + text(39.7, 22.6, "2.4 in screen", 3, "#ff9d1c", "middle", 600)), 52.4, 1)
    f += Tab5Keyboard(5, 78).draw()
    # expansion bay, in the space left of the screen
    f += rect(2, 2, 48.4, 73, "#eceff2", 2, 'stroke="#9aa0a7" stroke-width=".3" ')
    f += rect(52.7, -12.6, 84, 9.6, "none", 1.5, 'stroke="#c2571a" stroke-width=".5" stroke-dasharray="2 1.2"') + text(52.7 + 45, -6.4, "ADV Cap seat, 84 mm wide", 2.4, "#c2571a", "middle", 700) + rect(85.4, -2.7, 18.6, 2.9, "#ff9d1c", 0.4) + mark(11, 52.7 + 6, -7.8)
    for i, (name, colour) in enumerate((("G1 G2", "#17191c"), ("I2C", "#c62f2f"), ("I2C", "#c62f2f"))):  # Grove sockets, in a row under the units
        gx0 = 6.4 + i * 14.4
        f += rect(gx0, 30.6, 10.4, 6, "#f4f4f1", 0.5, f'stroke="{colour}" stroke-width=".7"') + "".join(rect(gx0 + 1.6 + p * 2, 32.2, 0.9, 2.8, "#8c949e") for p in range(4)) + text(gx0 + 5.2, 39.8, name, 1.9, "#1d232b", "middle", 700)
    # peg field: 4.8 mm holes on LEGO Technic's 8 mm pitch. M5Stack units have two such holes 16 mm apart.
    for c in range(6):
        for r in range(8):
            if r not in (2, 3):
                f += circle(6 + c * 8, 15 + r * 8, 2.4, "#cfd4d9", 'stroke="#8c949e" stroke-width=".25"')

    def unit(y, h, label, ports_top):
        """An M5Stack unit to scale: 24 mm wide, two LEGO holes 16 mm apart and 12 mm above its lower edge, a screw hole between."""
        u = rect(4.4, y, 24, h, "#fbfbfa", 2.4, 'stroke="#59616b" stroke-width=".35" fill-opacity=".8"')
        for cx in (8.4, 24.4):
            u += circle(cx, y + h - 12, 3.1, "#e3e6e9", 'stroke="#59616b" stroke-width=".3"') + circle(cx, y + h - 12, 2.4, "#3b4047") + circle(cx, y + h - 12, 1, "#9aa0a7")
        u += circle(16.4, y + h - 12, 1.5, "#fbfbfa", 'stroke="#59616b" stroke-width=".3"') + circle(16.4, y + h - 12, 0.7, "#59616b")
        u += rect(12.4, y + h - 5.6, 8, 5.6, "#f4f4f1", 0.4, 'stroke="#59616b" stroke-width=".3"') + "".join(rect(13.6 + p * 1.6, y + h - 4, 0.8, 2.4, "#8c949e") for p in range(4))
        for p in range(ports_top):
            u += rect(6 + p * 7.3, y + 3.4, 6.2, 9.6, "#f4f4f1", 0.4, 'stroke="#59616b" stroke-width=".3"') + "".join(rect(7.6 + p * 7.3, y + 4.8 + q * 1.9, 3, 0.8, "#8c949e") for q in range(4))
        return u + text(16.4, y + (5.4 if not ports_top else h - 14.6) + (0 if not ports_top else 0), label, 1.9, "#1d232b", "middle", 700)

    f += group(unit(3, 24, "Motion unit", 0), -2.4, 0) + group(unit(3, 24, "Second unit", 0), 21.6, 0) + group(unit(43, 32, "", 3), -2.4, 0) + text(14, 60.2, "1 to 3 Hub", 1.9, "#1d232b", "middle", 700)
    f += "".join(f'<path d="M{x} 2.2 v-3.4 m-1.6 1.8 l1.6 -1.8 l1.6 1.8" fill="none" stroke="#c2571a" stroke-width=".6"/>' for x in (14, 38))
    f += mark(9, 26, 78.5)
    f += rect(W0 - 0.2, 46, 2.9, 14, "#ff9d1c", 0.4) + mark(7, W0 + 6.5, 53) + mark(8, 52.4 + 60, 64.3)
    # back, cover off: left and right are swapped
    lv = LafvinRear(1, 1)
    b = shell + lv.draw() + rect(5, 78, 128, 59.4, "#c3c6ca", 4, 'stroke="#a4a8ad" stroke-width=".25"') + text(0, 0, "", 2.6)
    gx, gy = 75, H0 - 87
    bo = Breakout(0, 0)
    b += f'<g transform="translate({gx + bo.W} {gy + bo.H}) rotate(180)">{bo.draw()}</g>'
    ix, iy = gx + bo.W - 17 - IPEX[0], gy + bo.H - 9.2 - IPEX[1]
    b += wire([(ix, iy), (ix, 3)], "#4a525c", 3) + circle(ix, iy, 1.2, "#d9b55b") + rect(ix - 4, -0.2, 8, 3.4, "#d9b55b", 0.4) + rect(ix - 2.6, -7.4, 5.2, 5, "#d9b55b", 0.4)
    b += f'<g transform="translate(25.6 {H0 - 1.4}) rotate(-90)">{group(pm11_board())}</g>'
    b += audio_base(1.2, H0 - 49)[0]
    b += rect(26, 36, 39, 28.5, "none", 4, 'stroke="#c2571a" stroke-width=".6" stroke-dasharray="2 1.2"') + mark(10, 45.5, 31.5)
    b += rect(115, 3, 20, 20, "#12509e", 1) + circle(125, 6.6, 2.5, "#5c4f8c") + text(125, 15, "Infrared", 2.6, "#fff", "middle", 600)
    b += rect(105, 25, 31, 24, "#2f7d4a", 1, 'stroke="#1f5a34" stroke-width=".3"') + "".join(text(120.5, 31.5 + i * 3.6, w, 2.3, "#fff", "middle", 600) for i, w in enumerate(("Bay board:", "Grove ports, diode,", "battery divider,", "wires to EXT")))
    b += rect(32.7, 1, 21.2, 9.6, "#2f7d4a", 1, 'stroke="#1f5a34" stroke-width=".3"') + rect(34, 1.6, 18.6, 7.4, "#17191c", 0.4) + "".join(rect(34.8 + c * PITCH, 2.6 + r * PITCH, 1.5, 1.5, "#000", 0.1, 'stroke="#d9b55b" stroke-width=".3"') for c in range(7) for r in range(2))
    b += "".join(circle(cx, 14.5, 1.6, "#d9b55b", 'stroke="#59616b" stroke-width=".3"') + circle(cx, 14.5, 0.7, "#17191c") + text(cx, 19, "Cap screw", 1.7, "#ffd38a", "middle", 600) for cx in (15.3, 71.3))
    b += rect(1.3, -12.6, 84, 9.6, "none", 1.5, 'stroke="#c2571a" stroke-width=".5" stroke-dasharray="2 1.2"') + text(1.3 + 45, -6.4, "ADV Cap seat, 84 mm wide", 2.4, "#c2571a", "middle", 700) + rect(34, -2.7, 18.6, 2.9, "#ff9d1c", 0.4) + mark(11, 1.3 + 6, -7.8)
    for n, x, w in ((4, 13.2, 8), (2, 25.6 + 18, 9), (3, 25.6 + 28.2, 11), (1, gx + 31, 24)):
        b += rect(x - w / 2, H0 - 0.2, w, 2.9, "#ff9d1c", 0.4) + mark(n, x - (2.4 if n == 2 else -2.4 if n == 3 else 0), H0 + 7)
    b += mark(5, ix + 8, -4.5) + rect(119, -2.7, 12, 2.9, "#ff9d1c", 0.4) + mark(6, 125, -7) + rect(-2.7, 46, 2.9, 14, "#ff9d1c", 0.4) + mark(7, -6.5, 53)
    ax, bx = 18, 170
    s = f'<g transform="translate({ax} {top}) scale({K})">{f}</g><g transform="translate({bx} {top}) scale({K})">{b}</g>'
    s += text(ax, 24.4, "From the front", 2.8, weight=700) + text(bx, 24.4, "From the back, cover off", 2.8, weight=700)
    left = ["1  The ESP32-S3's two USB-C sockets, for flashing. A cover is fine.", "2  Battery slide switch", "3  Charging USB-C, lower edge", "4  3.5 mm headphone jack, lower edge", "10  Speaker grille, in the back cover over LAFVIN's speaker", "11  EXT header, top edge, centred over the LAFVIN board"]
    mid = ["5  Antenna socket, top edge", "6  Infrared window, top edge", "7  microSD card, on the right as you hold it", "8  RESET and GO buttons, front", "9  Expansion bay: two units side by side, Grove ports, peg holes", ""]
    for i, (p, q) in enumerate(zip(left, mid)):
        s += text(14, 169.4 + i * 4.1, p, 2.6, weight=600) + text(110, 169.4 + i * 4.1, q, 2.6, weight=600)
    for i, words in enumerate(("Inside 138 x 138 mm, about 143 x 143 mm outside. Depth: not set yet.", "The back cover needs a microphone pinhole.", "The printed antenna ends up boxed in. Espressif asks for 15 mm", "clear around one, so plan on the external antenna.", "A Cap sits over the LAFVIN board, clear of the bay.")):
        s += text(196, 172 + i * 4.3, words, 2.6)
    out = page("Case layout", "3D printed case: ports, antenna and openings", "Charging and headphones on the lower edge. A layout plan to scale, not a printable model yet. Parts lie over the boards behind them.", s)
    return out.replace("The breakout is a typical one, so go by the printed labels. Not yet tested on hardware.", "Measure the real breakout, plugs and button heights before printing.")


def cover_page(clean=False):
    """The assembled case from the front with its top cover on: display bezel, framed expansion bay, keyboard."""
    W0, H0, K, ax, top = 138.0, 138.0, 0.98, 20, 40
    DARK, EDGE, FLOOR, GLOW = "#16191d", "#4a525c", "#22262c", "#ff9d1c"

    def mark(n, x, y):
        return circle(x, y, 2.5, "#c2571a") + text(x, y + 1.05, n, 3.1, "#fff", "middle", 700)

    def frame(points, floor=DARK):
        """One raised frame. The bezel, the bay and the keyboard surround all use it, so they read as one family."""
        d = "M" + " L".join(f"{x} {y}" for x, y in points) + " Z"
        return (f'<path d="{d}" fill="{EDGE}" stroke="{EDGE}" stroke-width="3.2" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="{floor}" stroke="{DARK}" stroke-width="2.4" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="{GLOW}" stroke-width=".3" stroke-linejoin="round"/>')

    def box(x, y, w, h):
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]

    def unit(x, y, label):
        u = rect(x, y, 24, 24, "#f4f5f3", 2.4, 'stroke="#aeb4bb" stroke-width=".3"')
        for cx in (x + 4, x + 20):
            u += circle(cx, y + 12, 3.1, "#dfe2e5", 'stroke="#8c949e" stroke-width=".3"') + circle(cx, y + 12, 2.4, "#3b4047") + circle(cx, y + 12, 1, "#9aa0a7")
        u += circle(x + 12, y + 12, 1.5, "#f4f5f3", 'stroke="#8c949e" stroke-width=".3"') + circle(x + 12, y + 12, 0.7, "#59616b")
        u += rect(x + 8, y + 18.4, 8, 5.6, "#e9e9e4", 0.4, 'stroke="#8c949e" stroke-width=".3"') + "".join(rect(x + 9.2 + q * 1.6, y + 20, 0.8, 2.4, "#8c949e") for q in range(4))
        return u + text(x + 12, y + 5.6, label, 1.9, "#1d232b", "middle", 700)

    f = rect(-2.5, -2.5, W0 + 5, H0 + 5, "#22262b", 5, 'stroke="#0c0e10" stroke-width=".4"') + rect(-1.3, -1.3, W0 + 2.6, H0 + 2.6, "url(#cov)" if clean else "#30353c", 4)
    # top edge, seen past the cover: Cap seat and EXT header over the LAFVIN board, antenna and infrared above the bay
    sma = W0 - (75 + Breakout(0, 0).W - 17 - IPEX[0])
    if not clean:
        f += rect(52.7, -12.6, 84, 9.6, "none", 1.5, 'stroke="#c2571a" stroke-width=".5" stroke-dasharray="2 1.2"') + text(52.7 + 45, -6.4, "ADV Cap seat, 84 mm wide", 2.4, "#c2571a", "middle", 700)
    f += rect(85.4, -3.4, 18.6, 1.6, "#0a0b0d", 0.3, 'stroke="#d9b55b" stroke-width=".3"') + rect(sma - 4, -3.6, 8, 1.6, "#d9b55b", 0.3) + rect(sma - 2.6, -9, 5.2, 5.6, "#d9b55b", 0.4) + rect(7, -3.4, 12, 1.4, "#3a1c4a", 0.5, 'stroke="#8f6bb0" stroke-width=".3"')
    scr = ""
    # display bezel
    scr += frame(box(55, 2.4, 58, 40.4)) + rect(57, 2.8, 54, 39.6, "#07090b", 1.2) + rect(59.6, 4.2, 48.96, 36.72, "#0b1320")
    scr += rect(59.6, 4.2, 48.96, 4.6, "#13233a") + text(61.4, 7.5, "ADV Max", 2.4, GLOW, weight=700) + text(106.8, 7.5, "100%", 2, "#9fb3c8", "end", 600)
    for i, (name, on) in enumerate((("Apps", True), ("Files", False), ("Radio", False), ("Settings", False))):
        scr += rect(61.6 + i * 11.6, 13.6, 10, 10, GLOW if on else "#1b2a40", 1.6) + text(66.6 + i * 11.6, 27.6, name, 1.8, "#e9ecef" if on else "#9fb3c8", "middle", 600)
    scr += text(61.4, 37.6, "320 x 240, ADV apps use 240 x 135", 1.8, "#6f8299")
    if clean:
        scr += '<path d="M57 2.8 h30 l-22 39.6 h-8 z" fill="#fff" fill-opacity=".05"/>'
    f += group(scr, 8, 0, shadow=False)
    # expansion bay: stepped so that two 24 mm units fit side by side along the top
    f += frame(box(1.6, 2.4, 48.8, 72.2), FLOOR)
    f += unit(2, 3.2, "Motion unit") + unit(26, 3.2, "Second unit")
    for i, (name, colour) in enumerate((("G1 G2", "#e9ecef"), ("I2C", "#e0584f"), ("I2C", "#e0584f"))):
        gx0 = 6.4 + i * 14.4
        f += rect(gx0, 31.4, 10.4, 6, "#f4f4f1", 0.5, f'stroke="{colour}" stroke-width=".7"') + "".join(rect(gx0 + 1.6 + q * 2, 33, 0.9, 2.8, "#8c949e") for q in range(4)) + text(gx0 + 5.2, 41, name, 1.9, "#d5dae0", "middle", 700)
    f += "".join(circle(5.8 + c * 8, 47.6 + r * 8, 2.4, "#0c0e10", 'stroke="#59616b" stroke-width=".3"') for c in range(6) for r in range(4))
    low = ""
    # below the screen: name plate and the two buttons
    low += text(56, 54.6, "ADV MAX", 5.2, "#e9ecef", weight=700, extra='letter-spacing=".6"') + text(56.2, 58.8, "ESP32-S3 N16R8", 2, "#9aa0a7", weight=600) + rect(56.2, 60.8, 18, 0.5, GLOW)
    for bx, name, colour in ((84, "RESET", "#59616b"), (94.2, "GO", GLOW)):
        low += circle(bx, 64.3, 3.4, DARK, f'stroke="{EDGE}" stroke-width=".4"') + circle(bx, 64.3, 2.5, colour) + text(bx, 71.2, name, 1.9, "#d5dae0", "middle", 700)
    f += group(low, 8, 0, shadow=False)
    f += rect(W0 + 1.1, 46, 1.4, 14, "#0a0b0d", 0.4, 'stroke="#59616b" stroke-width=".25"')
    # keyboard surround, then the keyboard itself
    f += rect(3.9, 84.5, 130.2, 53.9, EDGE, 5.1) + rect(4.2, 84.8, 129.6, 53.3, DARK, 4.8) + rect(4.6, 85.2, 128.8, 52.5, "none", 4.4, f'stroke="{GLOW}" stroke-width=".3"') + Tab5Keyboard(5, 78).draw(body_only=True)
    if clean:
        defs = ('<defs><linearGradient id="cov" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a4048"/><stop offset="1" stop-color="#282c32"/></linearGradient>'
                '<radialGradient id="bg" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#f4f5f6"/><stop offset="1" stop-color="#c9ced4"/></radialGradient>'
                '<filter id="lift" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="3.5" stdDeviation="4.5" flood-color="#000" flood-opacity=".42"/></filter></defs>')
        k = 1.16
        body = f'<g transform="translate({(W - W0 * k) / 2:.2f} {21}) scale({k})" filter="url(#lift)">{f}</g>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}mm" height="{H}mm" font-family="Inter, Segoe UI, Arial, sans-serif">'
                f'{DEFS}{defs}{rect(0, 0, W, H, "url(#bg)")}{body}</svg>')
    f += mark(12, 126.5, 22) + mark(9, 26, 78.6) + mark(8, 112, 64.3) + mark(13, W0 + 8, 108) + mark(7, W0 + 8, 53) + mark(11, 52.7 + 78, -7.8) + mark(5, sma - 7, -7) + mark(6, 13, -8.5)
    s = f'<g transform="translate({ax} {top}) scale({K})">{f}</g>'
    lines = ["# What you see", "12  Display bezel around the 2.4 in screen. The glass is 54 x 40 mm.", "9  Expansion bay, framed like the bezel: 48.8 mm wide, as wide as", "    two units side by side.",
             "    Two M5Stack units on LEGO Technic pegs, working ends toward", "    the top edge. Under them: Grove G1 G2, two Grove I2C ports,", "    and 24 spare peg holes, six across, for a hub or more units.",
             "8  RESET and GO, on LAFVIN's MENU and OPTION switches", "13  Keyboard for Tab5. The cover hides its pins and clips.", "7  microSD slot, right edge", "11  EXT header and Cap seat on the top edge, over the LAFVIN board",
             "5  Antenna socket, top edge", "6  Infrared window, top edge", "", "# One frame, three times",
             "The bezel, the bay and the keyboard surround share one raised frame:", "a 1.2 mm dark rim, a thin orange inlay line and a 1.6 mm outer chamfer.", "The case is 143 mm wide outside, so every peg hole is clear of the", "LAFVIN board. The bay and the bezel line up along the top.", "",
             "# Not settled", "Rim height and button cap travel depend on the case depth,", "which is not set.", "The screen picture is a mock-up. The firmware has not run on hardware.",
             "Speaker grille, charging socket, jack and switch are on the back", "and the lower edge: see the case layout page."]
    for i, words in enumerate(lines):
        s += text(176, 34 + i * 4.9, words[2:] if words.startswith("# ") else words, 2.75, "#1d232b", weight=700 if words.startswith("# ") else 400)
    out = page("Top cover", "Top cover: display bezel, expansion bay and keyboard", "The assembled case from the front, to scale. A design render of the layout plan, not a printable model yet.", s)
    return out.replace("The breakout is a typical one, so go by the printed labels. Not yet tested on hardware.", "Measure the real parts before printing.")


PAGES = {"0-overview": overview, "1-lafvin-ports": ports_page, "3-power-and-screen": screen_stage, "4-keyboard": keyboard_stage, "5-sd-and-sound": sound_stage,
         "6-mic-motion-infrared": addons_stage, "7-battery": battery_stage, "8-case-layout": case_page, "8b-expansion-bay": bay_page, "8c-top-cover": cover_page, "8d-top-cover-clean": lambda: cover_page(clean=True),
         "9-pin-comparison": comparison}

if __name__ == "__main__":
    for name, draw in PAGES.items():
        Breadboard.stage = name
        (HERE / f"{name}.svg").write_text(draw(), encoding="utf-8")
    feeds = {("GND", 1), ("3V3", 1), ("e", 3), ("e", 5)}  # the shared feed, drawn on several pages
    clashes = {hole: stages for hole, stages in Breadboard.holes.items() if len(stages) > 1 and hole not in feeds}
    if clashes:
        sys.exit(f"two stages use the same breadboard hole: {clashes}")
    print(f"{len(PAGES)} diagrams drawn, {len(Breadboard.holes)} breadboard holes, no hole used twice")
