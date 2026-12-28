"""Vector drawings of the parts, in millimetres. Sizes come from maker drawings
where they exist and from photos where they don't (see SIZES in the README)."""
from html import escape

from wiring import J1, J3

PITCH = 2.54
RED, BLACK, ORANGE = "#d8342b", "#23262b", "#f07c1b"
YELLOW, GREEN, BLUE, PURPLE = "#f3c613", "#2f9e4f", "#2b74d8", "#8a4fc9"
PINK, BROWN, GREY, WHITE, TEAL = "#ea6aa8", "#8b5a35", "#8c949e", "#f4f4f1", "#17a2a2"


def rect(x, y, w, h, fill, r=0.0, extra=""):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}" {extra}/>'


def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" {extra}/>'


def text(x, y, s, size=2.6, fill="#1d232b", anchor="start", weight=400, extra=""):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{escape(str(s))}</text>'


def line(x1, y1, x2, y2, stroke, w=0.3, extra=""):
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="{w}" {extra}/>'


def tag(x, y, label, colour, size=2.2, w=None):
    """A coloured label. Text is dark on light wires and white on dark ones."""
    light = colour in (YELLOW, WHITE, ORANGE, PINK)
    w = w or max(3.6, len(str(label)) * size * 0.64 + 1.5)
    return rect(x - w / 2, y - size * 0.72, w, size * 1.44, colour, 0.8, 'stroke="#1d232b" stroke-width="0.18"') + text(
        x, y + size * 0.36, label, size, "#1d232b" if light else "#fff", "middle", 700)


def wire(points, colour, radius=2.6, faint=False):
    """A jumper wire along right-angle points, with rounded bends."""
    pts = [points[0]] + [b for a, b in zip(points, points[1:]) if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 0.01]
    d = f"M{pts[0][0]:.2f} {pts[0][1]:.2f}"
    for (ax, ay), (bx, by), (cx, cy) in zip(pts, pts[1:], pts[2:]):
        la, lc = max(abs(bx - ax), abs(by - ay)), max(abs(cx - bx), abs(cy - by))
        r = min(radius, la / 2, lc / 2)
        d += f" L{bx + (ax - bx) / la * r:.2f} {by + (ay - by) / la * r:.2f} Q{bx:.2f} {by:.2f} {bx + (cx - bx) / lc * r:.2f} {by + (cy - by) / lc * r:.2f}"
    d += f" L{pts[-1][0]:.2f} {pts[-1][1]:.2f}"
    common = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if faint:
        return f'<path d="{d}" {common} stroke="{'#aab0b7' if colour == WHITE else colour}" stroke-width="0.9" opacity="0.45"/>'
    return (f'<path d="{d}" {common} stroke="#fff" stroke-width="2.1" opacity="0.85"/><path d="{d}" {common} stroke="#1d232b" stroke-width="1.5"/>'
            f'<path d="{d}" {common} stroke="{colour}" stroke-width="1.2"/><path d="{d}" {common} stroke="#fff" stroke-width="0.25" opacity="0.45" transform="translate(-0.2 -0.2)"/>')


def plug(x, y):
    """The square plastic end of a jumper, seen end on."""
    return rect(x - 1.2, y - 1.2, 2.4, 2.4, "#17191c", 0.3, 'stroke="#555b63" stroke-width="0.2"')


DEFS = """<defs>
<linearGradient id="can" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d5d6d3"/><stop offset=".5" stop-color="#aaaca9"/><stop offset="1" stop-color="#c6c7c3"/></linearGradient>
<linearGradient id="usb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0f1f2"/><stop offset="1" stop-color="#9a9ea3"/></linearGradient>
<linearGradient id="pcb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a2f36"/><stop offset="1" stop-color="#171a1f"/></linearGradient>
<linearGradient id="green" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f9c5a"/><stop offset="1" stop-color="#2a7a43"/></linearGradient>
<linearGradient id="shell" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3e4e6"/><stop offset="1" stop-color="#c3c6ca"/></linearGradient>
<radialGradient id="cone"><stop offset="0" stop-color="#4a4f57"/><stop offset=".55" stop-color="#25282d"/><stop offset="1" stop-color="#111316"/></radialGradient>
<filter id="shadow" x="-10%" y="-10%" width="125%" height="125%"><feDropShadow dx=".8" dy="1.2" stdDeviation="1.1" flood-opacity=".32"/></filter>
</defs>"""


def group(content, x=0.0, y=0.0, shadow=True, extra=""):
    return f'<g transform="translate({x:.2f} {y:.2f}) {extra}" {"filter=" + chr(34) + "url(#shadow)" + chr(34) if shadow else ""}>{content}</g>'


IPEX = (20.9, 50.6)  # external antenna socket on the 28 mm board. The exact spot varies; not every board has one.


def antenna(x, y, drop=4.0, label=True):
    """External 2.4 GHz antenna, flat stick-on type, on a cable from the IPEX socket at x, y down to y + drop."""
    s = f'<path d="M{x} {y} v{drop - 3:.2f} q0 3 -3 3 h-3" fill="none" stroke="#fff" stroke-width="1.5"/><path d="M{x} {y} v{drop - 3:.2f} q0 3 -3 3 h-3" fill="none" stroke="#17191c" stroke-width="1"/>'
    s += rect(x - 34, y + drop - 2.4, 28.5, 4.8, "#17191c", 0.8) + text(x - 19.7, y + drop + 0.8, "2.4 GHz ANTENNA", 2.1, "#e9ecef", "middle", 600)
    if label:
        s += text(x + 2.6, y + drop - 0.6, "External antenna, on the", 2.2, "#4a525c") + text(x + 2.6, y + drop + 2.4, "IPEX socket if fitted", 2.2, "#4a525c")
    return s


def esp32_board(width=28.0):
    """N16R8 dev board seen from above, antenna down. 63 mm long, rows 25.4 mm apart (HW-678 size)."""
    rows, length = 25.4, 63.0
    s = rect(0, 0, width, length, "url(#pcb)", 1)
    for cx in (width / 2 - 6.6, width / 2 + 6.6):
        s += rect(cx - 4.5, -1.3, 9, 7.4, "url(#usb)", 1, 'stroke="#7d8186" stroke-width=".2"') + rect(cx - 3.6, -1.3, 7.2, 1, "#555a60", 0.4)
    for cx, label in ((7.2, "BOOT"), (width - 7.2, "RST")):
        s += rect(cx - 1.8, 11, 3.6, 3.6, "#c9ccd0", 0.4) + circle(cx, 12.8, 1.1, "#3a3e44") + text(cx, 10.3, label, 1.4, "#dfe3e8", "middle")
    s += rect(width / 2 - 2.6, 15.5, 5.2, 5.2, "#0d0f12", 0.3) + rect(6, 20.5, 4.4, 4.4, "#f1f1ee", 0.4) + circle(8.2, 22.7, 1.5, "#dcdcd6")
    s += rect(width - 11.5, 22.5, 5.6, 4.2, "#0d0f12", 0.3) + rect(width - 5.9, 23.4, 1.6, 2.4, "#c9ccd0")
    s += rect((width - 18) / 2, 32.5, 18, 25.5, "#1c2026", 0.4) + rect((width - 15.8) / 2, 33.2, 15.8, 17.6, "url(#can)", 0.5, 'stroke="#80827f" stroke-width=".2"')
    s += text(width / 2, 40, "ESP32-S3", 2.1, "#33363a", "middle", 700) + text(width / 2, 43.2, "N16R8", 2.1, "#33363a", "middle", 700)
    s += f'<path d="M{width / 2 - 7} 56.5 v-3.6 h2 v3 h2 v-3 h2 v3 h2 v-3 h2 v3 h2 v-3 h2" fill="none" stroke="#c9a24a" stroke-width=".6"/>'
    s += rect(IPEX[0] - 1.5, IPEX[1] - 1.5, 3, 3, "#e9ecef", 0.3) + circle(IPEX[0], IPEX[1], 1.15, "#d9b55b", 'stroke="#8a6d2c" stroke-width=".25"') + circle(IPEX[0], IPEX[1], 0.4, "#fff")
    y0 = 4.6
    for i in range(22):
        for cx in ((width - rows) / 2, (width + rows) / 2):
            s += circle(cx, y0 + i * PITCH, 0.85, "#d9b55b") + circle(cx, y0 + i * PITCH, 0.42, "#f2f2ee")
    return s


class Breakout:
    """22 + 22 screw terminals, antenna down. A typical one: 3.5 mm terminals.
    Terminal order follows the ESP32-S3 board's header."""

    W, H, STEP = 62.0, 86.0, 3.5

    def __init__(self, x, y):
        self.x, self.y = x, y

    def at(self, name, nth=0):
        """(x, y, side) of a terminal's wire entry; nth picks between repeated names."""
        spots = [(self.x + self.W + 0.4, self.y + 6 + (21 - i) * self.STEP, 1) for i, n in enumerate(J1) if n == name]
        spots += [(self.x - 0.4, self.y + 6 + (21 - i) * self.STEP, -1) for i, n in enumerate(J3) if n == name]
        return spots[nth]

    def antenna(self, clear=5.0, label=True):
        """The external antenna, lying `clear` mm below the breakout. Draw it before the wires."""
        x, y = 17 + IPEX[0], 9.2 + IPEX[1]
        return antenna(self.x + x, self.y + y, self.H - y + clear, label)

    def draw(self, used=()):
        used = dict(used)
        s = rect(0, 0, self.W, self.H, "#1f5fa8", 1.6)
        for cx in (12.5, self.W - 12.5):
            for cy in (3, self.H - 3):
                s += circle(cx, cy, 1.5, "#f7f8f9", 'stroke="#d9b55b" stroke-width=".5"')
        for x in (0, self.W - 8.4):
            s += rect(x, 3.6, 8.4, 78.8, "url(#green)", 0.5)
        for row, order in ((1, J1), (-1, J3)):
            for i, name in enumerate(order):
                y = 6 + (21 - i) * self.STEP
                sx = self.W - 5 if row > 0 else 5
                s += line(sx - 3.4 * 1, y + 1.75, sx + 3.4, y + 1.75, "#1f6236", 0.2)
                s += circle(sx, y, 1.35, "#c9ccd0", 'stroke="#6f757c" stroke-width=".2"') + line(sx - 0.9, y - 0.5, sx + 0.9, y + 0.5, "#5a6067", 0.4)
                s += rect(self.W - 1.4 if row > 0 else 0.2, y - 0.9, 1.2, 1.8, "#143d22", 0.2)
                lx = self.W - 12 if row > 0 else 12
                if name in used:
                    s += tag(lx, y, name, used[name], 2.1)
                else:
                    s += text(lx, y + 0.75, name, 2.0, "#cfe0f5", "middle", 500)
        s += rect(17, 6, 28, 72, "#17477f", 0.8) + group(esp32_board(), 17, 9.2)
        return group(s, self.x, self.y)


# The three module sockets on LAFVIN's front: x, y of the top hole, then the pins from the top.
# Positions: measured from LAFVIN's photos. Screen and amplifier pins: printed on the modules.
# microSD pins: the order of LAFVIN's wiring table, not printed where the photos show it.
LAFVIN_SOCKETS = {
    "Screen": (8.6, 11.0, ["GND", "VCC", "DC", "CS", "CLK", "SDA", "RES", "BLK"]),
    "Amplifier": (18.5, 43.6, ["GND", "LRC", "BCLK", "GAIN", "DIN", "SD", "VCC"]),
    "microSD": (60.6, 43.4, ["VCC", "GND", "DO2", "CS", "CLK", "MOSI", "MISO", "DO1"]),
}


CUT = 75.0  # the LAFVIN board is sawn off this far from its top edge (it was 101.2 mm)


def lafvin_front(modules=True, screen=""):
    """LAFVIN's front, cut to 84.6 x 75 mm, with its three modules plugged in or with the sockets empty."""
    s = rect(0, 0, 84.6, CUT, "url(#pcb)", 4) + rect(0, CUT - 6, 84.6, 6, "#1b1e24")
    if modules:
        s += rect(1, 43.2, 19.4, 17.8, "#0d1014", 1, 'stroke="#59616b" stroke-width=".2"') + rect(60, 42.6, 23.8, 21, "#0d1014", 1, 'stroke="#59616b" stroke-width=".2"')
        s += rect(1.6, 47.4, 5, 9.4, "#efe9d6", 0.5) + rect(1.2, 49.4, 2.6, 2, "#c9ccd0") + rect(1.2, 52.8, 2.6, 2, "#c9ccd0") + rect(9.6, 51.4, 3.6, 3.6, "#050607", 0.2)
        s += rect(67.5, 45, 16, 14.6, "url(#can)", 0.6) + text(75.4, 53.2, "microSD", 2, "#3a3e44", "middle", 700) + text(10.6, 46.4, "AMP", 1.7, "#e9ecef", "middle", 600)
    else:
        for x, y, w, h, name in ((7, 0.6, 70.2, 41.6, "DISPLAY"), (0.7, 43.2, 16.4, 17.6, "Amplifier"), (59, 42.6, 24.8, 21, "TFCard")):
            s += rect(x, y, w, h, "none", 1, 'stroke="#e9ecef" stroke-width=".3"') + text(x + w / 2 + (2 if name == "TFCard" else 0), y + h / 2, name, 2.2, "#e9ecef", "middle", 600)
    s += rect(14.8, 62.9, 11.8, 11.6, "none", 0.6, 'stroke="#8c949e" stroke-width=".25" stroke-dasharray="1 .8"') + text(20.7, 69.9, "UP pads", 1.5, "#aeb6c0", "middle", 600)
    s += "".join(circle(20.7 + dx, 69.1 + dy, 0.8, "#d9b55b") + circle(20.7 + dx, 69.1 + dy, 0.35, "#000") for dx in (-6.25, 6.25) for dy in (-2.8, 2.8))
    for bx, by, name, job in ((39.6, 63.3, "MENU", "RESET"), (49.8, 63.3, "OPTION", "GO")):
        s += rect(bx - 3, by - 3, 6, 6, "url(#can)", 0.5) + circle(bx, by, 1.7, "#2b2f35") + text(bx, by - 3.8, name, 1.6, "#e9ecef", "middle", 600) + text(bx, by + 5.6, job, 1.9, "#ff9d1c", "middle", 700)
    if modules:
        s += rect(7.3, 1, 70.2, 41, "#1f56a8", 1) + rect(12.6, 1.4, 54, 40, "#0a0b0d", 0.6) + screen
    for x, y, pins in LAFVIN_SOCKETS.values():
        n = len(pins)
        s += rect(x - 1.25, y - 1.27, 2.5, n * PITCH, "#0a0b0d", 0.2, 'stroke="#59616b" stroke-width=".2"')
        for i in range(n):
            s += (circle(x, y + i * PITCH, 0.8, "#d9d9d4") if modules else rect(x - 0.6, y + i * PITCH - 0.6, 1.2, 1.2, "#000", 0.1, 'stroke="#b99a4c" stroke-width=".25"'))
    return s


def offcut(label=True):
    """Dashed outline of the part sawn off, below the board."""
    return (rect(0, CUT + 0.6, 84.6, 101.2 - CUT - 0.6, "none", 3, 'stroke="#c2571a" stroke-width=".35" stroke-dasharray="2 1.4"')
            + (text(42.3, CUT + 10, "Cut off: d-pad, SELECT, START, SW-A, SW-B", 2.3, "#c2571a", "middle", 600) + text(42.3, CUT + 14, "Cut line 75 mm from the top edge", 2.3, "#c2571a", "middle", 600) if label else ""))


def pm11_board():
    """NULLLAB PM11, 56 x 40 mm, from the maker's dimension drawing. Its pins are at PM11_COLS."""
    body = rect(0, 0, 56, 40, "#101418", 4)
    for hx, hy in ((4, 4), (52, 4), (4, 36), (52, 36)):
        body += circle(hx, hy, 2.35, "#fcfcfa", 'stroke="#d9b55b" stroke-width=".25"')
    body += rect(23, 0.2, 14, 6.6, "url(#can)", 0.4) + rect(24.4, 3.6, 11.2, 2, "#17191c") + rect(39, 0, 8.3, 8, "#efe9d6", 0.5) + rect(-0.3, 6.4, 5, 6.3, "#efe9d6", 0.4)
    body += rect(-4, 17, 5, 1.6, "#17191c") + rect(0.2, 13.5, 4.4, 9, "url(#can)", 0.4) + rect(-1.4, 23.7, 6.9, 8.9, "url(#usb)", 0.8) + rect(5.8, 8.8, 6, 6, "#6b6f74", 0.6)
    body += rect(13.4, 8, 42, 30.4, "#cfd3d8", 1, 'stroke="#9aa0a7" stroke-width=".2"') + rect(13.4, 8, 9.6, 30.4, "#e6b54a", 1)
    body += text(39, 22, "LiPo 3.7 V", 3, "#33383f", "middle", 700) + text(39, 26.4, "1200 mAh", 2.4, "#33383f", "middle") + text(6, 18.4, "ON", 1.3, "#e9ecef") + text(6, 22.2, "OFF", 1.3, "#e9ecef")
    body += rect(7, 0.2, 15.2, 2.4, "#2b2f35", 0.2) + rect(7, 2.7, 15.2, 2.4, "#a02236", 0.2)
    body += "".join(circle(x, y, 0.55, "#d9b55b") for x in PM11_COLS for y in (1.4, 3.9))
    return body + "".join(text(PM11_COLS[i * 2] + PITCH / 2, 7, n, 1.6, "#e9ecef", "middle", 600) for i, n in enumerate(("VBAT", "5V", "3V3")))


PM11_COLS = [8.25 + i * PITCH for i in range(6)]


class LafvinRear:
    """The LAFVIN board from behind, cut to 84.6 x 75 mm, measured from photos at 2.54 mm pin pitch."""

    W, H = 84.6, CUT
    ROWS = {"J1": 10.1, "J3": 32.96}

    def __init__(self, x, y):
        self.x, self.y = x, y

    def at(self, pos):
        for name, order in (("J1", J1), ("J3", J3)):
            if pos in order:
                return self.x + 69.6 - PITCH * order.index(pos), self.y + self.ROWS[name], name

    def draw(self, used=()):
        used = dict(used)
        s = rect(0, 0, self.W, self.H, "url(#pcb)", 4)
        for cx, cy in ((8.8, 2.4), (8.8, 39.6)):
            s += circle(cx, cy, 1.7, "#c9ccd0", 'stroke="#8d9299" stroke-width=".3"') + circle(cx, cy, 0.7, "#6d7278")
        for name, order in (("J1", J1), ("J3", J3)):
            y = self.ROWS[name]
            s += rect(69.6 - 21 * PITCH - 1.4, y - 1.3, 21 * PITCH + 2.8, 2.6, "#0a0b0d", 0.2, 'stroke="#4a5058" stroke-width=".25"')
            for i, pos in enumerate(order):
                x = 69.6 - PITCH * i
                s += rect(x - 0.45, y - 0.45, 0.9, 0.9, "#b99a4c", 0.1) + rect(x - 0.25, y - 0.25, 0.5, 0.5, "#000")
                if pos not in used:
                    s += text(x, y - 2.3 if name == "J1" else y + 3.6, pos, 1.25, "#aeb6c0", "middle")
        s += rect(26, 35.6, 37, 26.5, "#dfe3e6", 3) + f'<ellipse cx="44.5" cy="48.8" rx="15.6" ry="10.6" fill="#17191c"/><ellipse cx="44.5" cy="48.8" rx="12.6" ry="8.2" fill="url(#cone)"/>'
        for x in (32, 38, 42, 48):  # MENU and OPTION
            s += circle(x, 61.1, 0.8, "#c9ccd0") + circle(x, 65.5, 0.8, "#c9ccd0")
        for x in (57.65, 70.15):  # UP's four pads, kept
            s += circle(x, 66.3, 0.8, "#d9b55b") + circle(x, 71.9, 0.8, "#d9b55b")
        s += text(63.9, 69.8, "UP pads", 1.45, "#ffd38a", "middle", 600) + text(40, 69.6, "MENU, OPTION", 1.45, "#ffd38a", "middle", 600)
        for name, (fx, fy, pins) in LAFVIN_SOCKETS.items():  # solder tails of the three front sockets
            rx = self.W - fx
            for i in range(len(pins)):
                s += circle(rx, fy + i * PITCH, 0.75, "#c9ccd0")
            side, mid = (-2.2 if name == "microSD" else 3.6), fy + (len(pins) - 1) * PITCH / 2
            s += text(0, 0, f"{name} socket, on the front", 1.45, "#ffd38a", "middle", 600, f'transform="translate({rx + side:.2f} {mid:.2f}) rotate(-90)"')
        for colour, dy in ((RED, 0), ("#0a0b0d", 1)):  # speaker lead, round the edge to the amplifier's plug
            d = f"M{54 + dy} 62 v2 q0 3 3 3 h{self.W - 57 - dy}"
            s += f'<path d="{d}" fill="none" stroke="#59616b" stroke-width="1" transform="translate(0 {dy})"/><path d="{d}" fill="none" stroke="{colour}" stroke-width=".7" transform="translate(0 {dy})"/>'
        s += text(83.5, 63.4, "Speaker lead, to the", 1.45, "#ffd38a", "end", 600) + text(83.5, 65.4, "amplifier's white plug", 1.45, "#ffd38a", "end", 600)
        s += text(4, 72.6, "LAFVIN board, rear view", 2.2, "#e9ecef", "start", 600)
        return group(s, self.x, self.y)

    def tags(self, used, **where):
        out = ""
        for pos, colour in dict(used).items():
            x, y, row = self.at(pos)
            out += tag(x, y - 3.4 if row == "J1" else y + 3.4, pos, colour, 1.05, 2.45)
        return out + self.enlarged(dict(used), **where)

    @staticmethod
    def enlarged(used, x=26.0, y=152.0, step=8.5):
        """Both sockets again, big enough to read, as seen from the back."""
        s = text(x, y - 5, "LAFVIN rear sockets, enlarged. USB end on the left, as above.", 2.7, weight=700)
        for r, order in enumerate((J1, J3)):
            top = y + r * 15
            s += rect(x, top, 22 * step + 2, 11, "#14161a", 1)
            for i, pos in enumerate(reversed(order)):
                cx = x + 1 + step / 2 + i * step
                s += rect(cx - 1.2, top + 7, 2.4, 2.4, used.get(pos, "#b99a4c"), 0.3) + rect(cx - 0.6, top + 7.6, 1.2, 1.2, "#000")
                s += tag(cx, top + 3.4, pos, used[pos], min(2.4, step * 0.36), min(step - 0.3, 7)) if pos in used else text(cx, top + 4.2, pos, min(2.2, step * 0.33), "#9aa3ad", "middle")
        return s


class Breadboard:
    """Half-size solderless breadboard, 82.5 x 54.5 mm, 30 columns."""

    W, H = 82.5, 54.5
    Y = {"3V3": 4.0, "GND": 6.54, "a": 13.6, "b": 16.14, "c": 18.68, "d": 21.22, "e": 23.76,
         "f": 31.38, "g": 33.92, "h": 36.46, "i": 39.0, "j": 41.54, "low+": 47.96, "low-": 50.5}

    holes = {}  # (row, column) -> the stages that use it, checked at the end
    stage = ""

    def __init__(self, x, y):
        self.x, self.y = x, y

    def at(self, row, col):
        if len(row) > 1 and col % 6 == 0:
            raise ValueError(f"the rail has no hole at column {col}")
        self.holes.setdefault((row, col), set()).add(self.stage)
        return self.x + 4.4 + (col - 1) * PITCH, self.y + self.Y[row]

    def draw(self, columns=None):
        s = rect(0, 0, self.W, self.H, "#f3f2ec", 1.2, 'stroke="#c9c7bb" stroke-width=".25"') + rect(0, 26.2, self.W, 2.8, "#dcdacd")
        s += line(2.5, 2.1, 80, 2.1, RED, 0.35) + line(2.5, 8.5, 80, 8.5, BLUE, 0.35)
        s += line(2.5, 46, 80, 46, RED, 0.35) + line(2.5, 52.4, 80, 52.4, BLUE, 0.35)
        for name, y in self.Y.items():
            for c in range(30):
                if len(name) == 1 or c % 6 != 5:
                    s += rect(4.4 + c * PITCH - 0.42, y - 0.42, 0.84, 0.84, "#5a5c5e", 0.12)
        for col, (label, colour) in (columns or {}).items():
            x = 4.4 + (col - 1) * PITCH
            s += rect(x - 1.05, self.Y["a"] - 1.2, 2.1, self.Y["e"] - self.Y["a"] + 2.4, colour, 0.6, 'fill-opacity=".28"')
        s += text(0.5, 4.5, "3V3", 1.5, RED, weight=700) + text(0.4, 7.1, "GND", 1.4, BLUE, weight=700)
        for col in (1, 5, 10, 15, 20, 25, 30):
            s += text(4.4 + (col - 1) * PITCH, 28.2, col, 1.5, "#6a6c66", "middle")
        return group(s, self.x, self.y)

    def tags(self, columns):
        """Drawn after the wires, so that they stay readable."""
        return "".join(tag(self.x + 4.4 + (col - 1) * PITCH, self.y + self.Y["a"] - 2.9, label, colour, 1.5) for col, (label, colour) in columns.items())


def header_pins(names, x, y, dx, dy, label_dx, label_dy, anchor, colours):
    s = ""
    for i, n in enumerate(names):
        px, py = x + i * dx, y + i * dy
        s += rect(px - 0.9, py - 0.9, 1.8, 1.8, "#14161a", 0.2) + circle(px, py, 0.5, "#d9b55b")
        s += text(px + label_dx, py + label_dy, n, 1.7, "#f2f4f6", anchor, 600)
    return s


# Legends as printed, from M5Stack's product pictures: lower-case words, symbols on the last column.
TAB5_KEYS = ["esc 1 2 3 4 5 6 7 8 9 0 - + del".split(), "` ! @ # $ % ^ & * ( ) [ ] \\".split(), "tab Q W E R T Y U I O P ; ' ⌫".split(),
             "sym Aa A S D F G H J K L ↑ _ ↵".split(), "ctrl alt Z X C V B N M . ← ↓ → ␣".split()]


class Tab5Keyboard:
    """128.0 x 59.4 mm with its clips; the body is 52 mm deep. From M5Stack's dimension drawing."""

    W, H = 128.0, 59.4

    def __init__(self, x, y):
        self.x, self.y = x, y

    def pin(self, column):
        return self.x + 20.7 + column * PITCH, self.y + 1.8

    def draw(self, body_only=False):
        """body_only leaves out the clips and the pin header, which a closed case hides."""
        s = ""
        if not body_only:
            s = rect(0, 0, 2, 12, "#26292e", 0.5) + rect(126, 0, 2, 12, "#26292e", 0.5)
            for c in range(5):
                s += rect(20.7 + c * PITCH - 0.32, 1.6, 0.64, 7, "#d9b55b", 0.1)
            s += rect(19.2, 6.6, 13.4, 2, "#17191c", 0.2)
        s += rect(0, 7.6, 128, 51.8, "url(#shell)", 4, 'stroke="#a4a8ad" stroke-width=".25"')
        for r, keys in enumerate(TAB5_KEYS):
            y = 13.4 + r * 8.95
            s += rect(4.3, y - 3.6, 119.4, 3, "#fbfbfa", 0.3)
            for c, key in enumerate(keys):
                x = 8.7 + c * 8.5
                colour = {"esc": YELLOW, "del": "#d6296e", "tab": BLUE, "sym": "#3465a4", "Aa": "#c8713a", "ctrl": "#3bb3d8"}.get(key)
                if colour:
                    s += rect(x - 3, y - 3.6, 6, 3, colour, 0.3)
                s += text(x, y - 1.3, key, 2.1, "#fff" if colour and colour != YELLOW else "#1d232b", "middle", 700)
                s += rect(x - 3.2, y, 6.4, 4.3, "#24272c", 1, 'stroke="#0f1114" stroke-width=".25"') + rect(x - 2.6, y + 0.4, 5.2, 2.5, "#3a3e45", 0.8)
        return group(s, self.x, self.y)


def resistor(x1, y1, x2, y2, bands):
    """Axial resistor between two holes, body 6.3 mm."""
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    import math
    angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
    body = min(6.3, length - 1.5)
    b0 = (length - body) / 2
    s = line(0, 0, length, 0, "#a9adb2", 0.55) + rect(b0, -1.15, body, 2.3, "#dcc394", 1, 'stroke="#a88f5e" stroke-width=".2"')
    for i, colour in enumerate(bands):
        s += rect(b0 + body * (0.16 + 0.18 * i + (0.1 if i == 3 else 0)), -1.15, 0.6, 2.3, colour)
    return f'<g transform="translate({x1:.2f} {y1:.2f}) rotate({angle:.2f})">{s}</g>'
