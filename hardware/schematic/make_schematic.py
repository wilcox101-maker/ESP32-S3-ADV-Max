"""Writes the ADV Max KiCad 8 project. Run: python make_schematic.py"""
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from wiring import GPIO_ALIAS, HUB, J1, J3, MCU  # noqa: E402

KICAD_LIBS = Path("/usr/share/kicad/symbols")
NS = uuid.UUID("6f1d0f0e-3c55-4e0c-9b0e-adadadadad00")
G = 2.54
PROJECT = "advmax"


def uid(name):
    return str(uuid.uuid5(NS, name))


def q(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def font(size=1.27, extra=""):
    return f"(effects (font (size {size} {size})){extra})"


def stock_symbol(lib, name, new=None):
    """Copy one symbol out of KiCad's own library (CC-BY-SA with exception)."""
    text = (KICAD_LIBS / f"{lib}.kicad_sym").read_text()
    start = text.index(f'(symbol "{name}"')
    depth, i, quoted = 0, start, False
    while True:
        c = text[i]
        if c == '"' and text[i - 1] != "\\":
            quoted = not quoted
        if not quoted:
            depth += (c == "(") - (c == ")")
            if depth == 0:
                break
        i += 1
    return text[start : i + 1]


class Box:
    """A module drawn as a box: pins are (number, name, type)."""

    def __init__(self, name, left, right, width=30.48):
        self.name, self.left, self.right, self.w = name, left, right, round(width / G / 2) * G * 2
        self.rows = max(len(left), len(right))
        self.h = (self.rows + 1) * G
        self.pins = {}
        for side, pins in ((-1, left), (1, right)):
            for i, pin in enumerate(pins):
                if pin:
                    self.pins[pin[0]] = (side * (self.w / 2 + 2 * G), -(i + 1) * G, side)

    def sexpr(self):
        out = [f'(symbol {q(self.name)} (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
               f'(property "Reference" "U" (at 0 2.54 0) {font()})', f'(property "Value" {q(self.name)} (at 0 {-self.h - 1.5} 0) {font()})',
               f'(property "Footprint" "" (at 0 0 0) {font(extra=" (hide yes)")})', f'(property "Datasheet" "" (at 0 0 0) {font(extra=" (hide yes)")})',
               f'(symbol "{self.name}_0_1" (rectangle (start {-self.w / 2} 0) (end {self.w / 2} {-self.h}) (stroke (width 0.254) (type default)) (fill (type background))))',
               f'(symbol "{self.name}_1_1"']
        for side, pins in ((-1, self.left), (1, self.right)):
            for i, pin in enumerate(pins):
                if pin:
                    num, name, kind = pin
                    out.append(f"(pin {kind} line (at {side * (self.w / 2 + 2 * G):.2f} {-(i + 1) * G:.2f} {0 if side < 0 else 180}) (length 5.08) "
                               f"(name {q(name)} {font()}) (number {q(num)} {font()}))")
        return "\n".join(out) + "))"


P, IO, IN, PI, PO, NCN = "passive", "bidirectional", "input", "power_in", "power_out", "no_connect"


def dev_pin(n, name, first):
    kind = {"GND": P, "5V": P, "RST": IN}.get(name, IO)
    if name == "3V3":
        kind = PO if first else P
    label = {"TX": "43/TX", "RX": "44/RX"}.get(name, f"G{name}" if name.isdigit() else name)
    return (n, label, kind)


BOXES = {b.name: b for b in [
    Box("ESP32-S3_N16R8_board", [dev_pin(f"L{i + 1}", n, i == 0) for i, n in enumerate(J1)], [dev_pin(f"R{i + 1}", n, False) for i, n in enumerate(J3)], 35.56),
    Box("LAFVIN_rear_sockets", [(f"L{i + 1}", n, P) for i, n in enumerate(J1)], [(f"R{i + 1}", n, P) for i, n in enumerate(J3)], 35.56),
    Box("M5Stack_Tab5_Keyboard", [("9", "INT", "output"), ("7", "SCL", IO), ("5", "3V3", PI), ("3", "GND", PI), ("1", "SYS_VIN", NCN)],
        [("10", "G9", NCN), ("8", "SDA", IO), ("6", "EXT5V", NCN), ("4", "GND", PI), ("2", "GND", PI)], 35.56),
    Box("M5Stack_CardKB_v1.1", [("1", "GND/black", PI), ("2", "VCC/red", PI), ("3", "SDA/yellow", IO), ("4", "SCL/white", IO)], [], 30.48),
    Box("TFT_2.4in_ST7789_320x240", [("1", "GND", PI), ("2", "VCC", PI), ("3", "DC", IN), ("4", "CS", IN), ("5", "CLK", IN), ("6", "SDA", IN), ("7", "RES", IN), ("8", "BLK", IN)], [], 30.48),
    Box("MAX98357A_module", [("1", "VCC", PI), ("2", "SD", P), ("3", "DIN", IN), ("4", "GAIN", P), ("5", "BCLK", IN), ("6", "LRC", IN), ("7", "GND", PI)], [("SPK+", "SPK+", "output"), ("SPK-", "SPK-", "output")], 30.48),
    Box("microSD_module", [(n, n, k) for n, k in (("VCC", PI), ("GND", PI), ("DO2", P), ("CS", IN), ("CLK", IN), ("MOSI", IN), ("MISO", "tri_state"), ("DO1", P))], [], 30.48),
    Box("Socket_screen_1x8", [(str(i + 1), n, P) for i, n in enumerate(("GND", "VCC", "DC", "CS", "CLK", "SDA", "RES", "BLK"))], [], 27.94),
    Box("Socket_amplifier_1x7", [(str(i + 1), n, P) for i, n in enumerate(("VCC", "SD", "DIN", "GAIN", "BCLK", "LRC", "GND"))], [], 27.94),
    Box("Socket_TFCard_1x8", [(str(i + 1), n, P) for i, n in enumerate(("VCC", "GND", "DO2", "CS", "CLK", "MOSI", "MISO", "DO1"))], [], 27.94),
    Box("Speaker_plug_1x2", [("1", "+/red", P), ("2", "-/black", P)], [], 27.94),
    Box("IPEX_antenna_socket", [("2", "GND", P)], [("1", "RF", P)], 25.4),
    Box("M5Stack_Atomic_Audio-3.5_Base", [("1", "3V3", NCN), ("3", "DSIN/sound", IN), ("5", "LRCK", IN), ("7", "AOUT/mic", "output"), ("9", "SCLK", IN)],
        [("2", "SCL", IO), ("4", "SDA", IO), ("6", "5V", PI), ("8", "GND", PI), ("HP", "HP_OUT", "output"), ("MIC", "HP_MIC", P)], 35.56),
    Box("BMI270_module", [("1", "VCC", PI), ("2", "GND", PI), ("3", "SCL", IN), ("4", "SDA", IO)], [], 27.94),
    Box("Grove_Infrared_Emitter", [("1", "SIG/yellow", IN), ("2", "NC/white", NCN), ("3", "VCC/red", PI), ("4", "GND/black", PI)], [], 30.48),
    Box("NULLLAB_PM11", [("VBAT", "VBAT", P), ("GND", "GND", PI)], [("5V", "5V", PO), ("3V3", "3V3", PO)], 30.48),
    Box("Grove_port_I2C", [("1", "GND/black", P), ("2", "5V/red", P), ("3", "SDA/yellow", P), ("4", "SCL/white", P)], [], 30.48),
    Box("Grove_port_G1_G2", [("1", "GND", P), ("2", "5V", P), ("3", "G2/yellow", P), ("4", "G1/white", P)], [], 30.48),
    Box("ADV_EXT_2x7", [("1", "RESET", P), ("3", "INT", P), ("5", "BUSY", P), ("7", "SCK", P), ("9", "MOSI", P), ("11", "MISO", P), ("13", "CS", P)],
        [("2", "5VIN", P), ("4", "GND", P), ("6", "5VOUT", P), ("8", "SDA", P), ("10", "SCL", P), ("12", "UART_TX", P), ("14", "UART_RX", P)], 35.56),
]}
STOCK = {  # name: (library, pins at their KiCad positions)
    "R": ("Device", {"1": (0, 3.81), "2": (0, -3.81)}),
    "C": ("Device", {"1": (0, 3.81), "2": (0, -3.81)}),
    "LED": ("Device", {"1": (-3.81, 0), "2": (3.81, 0)}),
    "D_Schottky": ("Device", {"1": (-3.81, 0), "2": (3.81, 0)}),
    "Battery_Cell": ("Device", {"1": (0, 5.08), "2": (0, -2.54)}),
    "Q_NPN_EBC": ("Device", {"1": (2.54, -5.08), "2": (-5.08, 0), "3": (2.54, 5.08)}),
    "SW_Push": ("Switch", {"1": (-5.08, 0), "2": (5.08, 0)}),
    "SW_SPST": ("Switch", {"1": (-5.08, 0), "2": (5.08, 0)}),
    "AudioJack4": ("Connector_Audio", {"T": (5.08, -5.08), "R1": (5.08, -2.54), "R2": (5.08, 0), "S": (5.08, 2.54)}),
    "Speaker": ("Device", {"1": (-5.08, 0), "2": (-5.08, -2.54)}),
    "Antenna": ("Device", {"1": (0, -5.08)}),
    "GND": ("power", {"1": (0, 0)}), "+3V3": ("power", {"1": (0, 0)}), "+5V": ("power", {"1": (0, 0)}), "PWR_FLAG": ("power", {"1": (0, 0)}),
}
RAIL = {"GND": "GND", "3V3": "+3V3", "5V": "+5V"}


class Sheet:
    def __init__(self, name, title, page):
        self.name, self.title, self.page = name, title, page
        self.items, self.used, self.n = [], set(), 0
        self.wires, self.dots = [], []
        self.path = f"/{uid('root')}" + ("" if name == PROJECT else f"/{uid('sheet' + name)}")

    def _id(self):
        self.n += 1
        return uid(f"{self.name}{self.n}")

    def place(self, sym, ref, value, x, y, rot=0, note=None):
        """Returns {pin: (x, y, side)} in sheet coordinates."""
        x, y = round(x / 1.27) * 1.27, round(y / 1.27) * 1.27
        self.used.add(sym)
        power = sym in RAIL.values() or sym == "PWR_FLAG"
        if sym in BOXES:
            box = BOXES[sym]
            pins = {n: (x + px, y - py, side) for n, (px, py, side) in box.pins.items()}
            ref_at, val_at = (x, y - 3.4), (x, y + box.h + 2)
        else:
            pins = {}
            for n, (px, py) in STOCK[sym][1].items():
                rx, ry = {0: (px, -py), 90: (-py, -px), 180: (-px, py), 270: (py, px)}[rot]
                pins[n] = (x + rx, y + ry, 0)
            ref_at, val_at = ((x + 2.6, y - 1.3), (x + 2.6, y + 1.3)) if rot in (0, 180) and sym in ("R", "C", "Battery_Cell") else ((x, y - 4.2), (x, y + 4))
            if sym == "Q_NPN_EBC":
                ref_at, val_at = (x + 6, y - 1.3), (x + 6, y + 1.3)
            if sym == "LED":
                ref_at, val_at = (x + 5, y - 1.3), (x + 17.5, y + 1.3)
            if sym == "Speaker":
                val_at = (x, y + 8)
            if sym == "AudioJack4":
                ref_at, val_at = (x, y - 9.4), (x + 2, y + 6.4)
            if power:
                val_at = (x, y + 3.8) if sym == "GND" else (x, y - 3.6)
        justify = " (justify left)" if ref_at[0] > x else ""
        hide = " (hide yes)" if power else ""
        pinlist = "".join(f"(pin {q(n)} (uuid {q(self._id())}))" for n in pins)
        self.items.append(
            f'(symbol (lib_id "{PROJECT}:{sym}") (at {x:.2f} {y:.2f} {rot}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {q(self._id())})\n'
            f'(property "Reference" {q(ref)} (at {ref_at[0]:.2f} {ref_at[1]:.2f} {rot % 180}) {font(extra=justify + hide)})'
            f'(property "Value" {q(value)} (at {val_at[0]:.2f} {val_at[1]:.2f} {rot % 180}) {font(extra=justify)})'
            f'(property "Footprint" "" (at {x} {y} 0) {font(extra=" (hide yes)")})(property "Datasheet" "" (at {x} {y} 0) {font(extra=" (hide yes)")})'
            f'{pinlist}(instances (project "{PROJECT}" (path "{self.path}" (reference {q(ref)}) (unit 1)))))')
        return pins

    def wire(self, *pts):
        self.wires += zip(pts, pts[1:])

    def _wires(self):
        """KiCad joins wires only at their ends, so split each one at the junctions along it."""
        for a, b in self.wires:
            on = [d for d in self.dots if min(a[0], b[0]) - .01 <= d[0] <= max(a[0], b[0]) + .01 and min(a[1], b[1]) - .01 <= d[1] <= max(a[1], b[1]) + .01]
            points = sorted({(round(x, 2), round(y, 2)) for x, y in [a, b, *on]})
            for a, b in zip(points, points[1:]):
                self.items.append(f"(wire (pts (xy {a[0]:.2f} {a[1]:.2f}) (xy {b[0]:.2f} {b[1]:.2f})) (stroke (width 0) (type default)) (uuid {q(self._id())}))")

    def dot(self, x, y):
        self.dots.append((x, y))
        self.items.append(f"(junction (at {x:.2f} {y:.2f}) (diameter 0) (color 0 0 0 0) (uuid {q(self._id())}))")

    def nc(self, pin):
        self.items.append(f"(no_connect (at {pin[0]:.2f} {pin[1]:.2f}) (uuid {q(self._id())}))")

    def label(self, net, x, y, side):
        angle, just = (180, "right") if side < 0 else (0, "left")
        self.items.append(f"(global_label {q(net)} (shape passive) (at {x:.2f} {y:.2f} {angle}) (fields_autoplaced yes) {font(extra=f' (justify {just})')} (uuid {q(self._id())}))")

    _pwr = 0

    def rail(self, name, x, y, rot=0):
        Sheet._pwr += 1
        self.place(RAIL[name], f"#PWR{Sheet._pwr:03d}", RAIL[name], x, y, rot)

    def flag(self, x, y):
        Sheet._pwr += 1
        self.place("PWR_FLAG", f"#FLG{Sheet._pwr:03d}", "PWR_FLAG", x, y)

    def connect(self, pin, net, stub=5.08):
        """A short wire from a pin to a rail symbol or a net label; None = no connection."""
        x, y, side = pin
        if net == "NC":  # the pin's own type already says so
            return
        if net is None:
            return self.nc(pin)
        end = x + side * stub
        self.wire((x, y), (end, y))
        self.label(RAIL.get(net, net), end, y, side)

    def text(self, s, x, y, size=1.8, bold=False):
        s = s.replace("\n", "\\n")
        self.items.append(f'(text "{s}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left top)) (uuid {q(self._id())}))')

    def frame(self, title, x, y, w, h):
        self.items.append(f"(rectangle (start {x} {y}) (end {x + w} {y + h}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid {q(self._id())}))")
        self.text(title, x + 2, y + 2, 2, True)

    def write(self):
        self._wires()
        libs = []
        for sym in sorted(self.used):
            body = BOXES[sym].sexpr() if sym in BOXES else stock_symbol(STOCK[sym][0], sym)
            libs.append(body.replace(f'(symbol "{sym}"', f'(symbol "{PROJECT}:{sym}"', 1))
        page = (f'(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0") (uuid {q(uid("root") if self.name == PROJECT else uid("file" + self.name))}) (paper "A4")\n'
                f'(title_block (title {q(self.title)}) (date "2026-12-28") (rev "1") (company "ADV Max") (comment 1 "Desk design: checked against datasheets and source code, not yet on hardware"))\n'
                f'(lib_symbols {chr(10).join(libs)})\n' + "\n".join(self.items))
        if self.name == PROJECT:
            page += f'\n(sheet_instances (path "/" (page "1")))'
        (HERE / f"{self.name}.kicad_sch").write_text(page + ")\n", encoding="utf-8")


def rails_check(net):
    return {"GND": "GND", "3V3": "3V3", "5V": "5V"}.get(net)


def board_nets(order, mapping):
    """Net for each position of a 22-pin row, given signal -> position."""
    by_pos = {pos: sig for sig, pos in mapping.items()}
    return [rails_check(n) or by_pos.get(n) for n in order]


def main_sheet():
    s = Sheet("mcu", "ESP32-S3 in the screw terminal breakout", 2)
    s.frame("ESP32-S3 N16R8 board, in the screw terminal breakout", 12, 12, 134, 74)
    u = s.place("ESP32-S3_N16R8_board", "U1", "ESP32-S3 N16R8 (DevKitC-1 layout)", 79, 23)
    for prefix, order in (("L", J1), ("R", J3)):
        for i, net in enumerate(board_nets(order, MCU)):
            s.connect(u[f"{prefix}{i + 1}"], net)
    s.frame("LAFVIN board, rear sockets (where the ESP32-S3 board used to sit)", 150, 12, 135, 74)
    h = s.place("LAFVIN_rear_sockets", "J1", "2 x 22 female, 22.86 mm apart (measured from photos)", 218, 23)
    for prefix, order in (("L", J1), ("R", J3)):
        rails_done = set()
        for i, net in enumerate(board_nets(order, HUB)):
            if net in RAIL:  # one wire per rail is enough; GND uses the left row
                if net in rails_done or (prefix == "R"):
                    net = None
                else:
                    rails_done.add(net)
            s.connect(h[f"{prefix}{i + 1}"], net)
    s.frame("Keyboard: fit one", 12, 90, 134, 58)
    k = s.place("M5Stack_Tab5_Keyboard", "J2", "Tab5 Keyboard, I2C 0x6D, 4.7k pull-ups on board", 79, 103)
    for n, net in {"9": "KB_INT", "7": "I2C_SCL", "5": "3V3", "3": "GND", "8": "I2C_SDA", "4": "GND", "2": "GND", "1": "NC", "10": "NC", "6": "NC"}.items():
        s.connect(k[n], net)
    c = s.place("M5Stack_CardKB_v1.1", "J3", "CardKB v1.1, I2C 0x5F (power it from 3V3)", 79, 129)
    for n, net in {"1": "GND", "2": "3V3", "3": "I2C_SDA", "4": "I2C_SCL"}.items():
        s.connect(c[n], net)
    x = s.place("IPEX_antenna_socket", "J11", "IPEX socket on the module, if fitted", 228, 151)
    s.connect(x["2"], "GND")
    ae = s.place("Antenna", "AE1", "2.4 GHz", 264, x["1"][1] + 2.54)
    s.wire(x["1"][:2], ae["1"][:2]) if abs(x["1"][1] - ae["1"][1]) < 0.01 else s.wire(x["1"][:2], (ae["1"][0], x["1"][1]), ae["1"][:2])
    s.text("Notes\n1. GPIO35, 36 and 37 belong to the N16R8's PSRAM. Leave them empty.\n"
           "2. GPIO44 is driven by the board's USB serial chip, so infrared uses GPIO21 instead of the ADV's GPIO44.\n"
           "3. GPIO43 is also the USB serial chip's receive line. It prints a short boot log, so the speaker may click at power-on.\n"
           "4. Speaker data goes to LAFVIN position 3 in their source code, but their web guide says 8. Beep it out first.\n"
           "5. Position numbers on J1 are the GPIOs that LAFVIN's own board used there, not the ones used now.\n"
           "6. A CardKB2 needs 5 V on its red wire. Check that its SDA and SCL idle at 3.3 V before connecting it.\n"
           "7. J2 pin numbers are from M5Stack's schematic. Pins 2, 3 and 4 are joined, which shows which way round the plug is.\n"
           "8. GPIO0 is the GO button, as on the ADV. Held during a reset, it starts flashing mode.", 14, 152, 1.55)
    return s


def lafvin_sheet():
    s = Sheet("lafvin", "LAFVIN board: what sits behind the rear sockets", 3)
    s.frame("Plug-in modules (nothing here is changed)", 12, 12, 273, 58)
    screen = dict(zip("12345678", ["GND", "5V", "LCD_DC", "LCD_CS", "LCD_SCLK", "LCD_MOSI", "LCD_RST", "LCD_BL"]))
    amp = {"1": "5V", "2": "5V", "3": "I2S_DOUT", "4": None, "5": "I2S_BCLK", "6": "I2S_WS", "7": "GND"}
    card = {"VCC": "3V3", "GND": "GND", "DO2": None, "CS": "SD_CS", "CLK": "SD_CLK", "MOSI": "SD_MOSI", "MISO": "SD_MISO", "DO1": None}
    d = s.place("TFT_2.4in_ST7789_320x240", "DS1", "2.4 in TFT, ST7789, in J7", 58, 26)
    a = s.place("MAX98357A_module", "U2", "MAX98357A amplifier, in J8", 138, 26)
    t = s.place("microSD_module", "U3", "microSD reader, in J9", 247, 26)
    for part, nets in ((d, screen), (a, amp), (t, card)):
        for n, net in nets.items():
            s.connect(part[n], net)
    for n in ("SPK+", "SPK-"):
        s.connect(a[n], n)
    s.frame("LAFVIN's own sockets on the front of its board, and the speaker's plug", 12, 74, 273, 62)
    j7 = s.place("Socket_screen_1x8", "J7", "8-hole socket, DISPLAY", 58, 88)
    j8 = s.place("Socket_amplifier_1x7", "J8", "7-hole socket, Amplifier Module", 120, 88)
    j9 = s.place("Socket_TFCard_1x8", "J9", "8-hole socket, TFCard Module", 182, 88)
    for part, nets in ((j7, screen), (j8, amp), (j9, {str(i + 1): net for i, net in enumerate(card.values())})):
        for n, net in nets.items():
            s.connect(part[n], net)
    j10 = s.place("Speaker_plug_1x2", "J10", "White 2-pin plug on U2", 247, 88)
    s.connect(j10["1"], "SPK+")
    s.connect(j10["2"], "SPK-")
    sp = s.place("Speaker", "LS1", "Speaker, glued on the back", 256, 118)
    s.connect((*sp["1"][:2], -1), "SPK+")
    s.connect((*sp["2"][:2], -1), "SPK-")
    for ref, name, net, x in (("SW1", "MENU button, used as RESET", "BTN_RST", 60), ("SW2", "OPTION button, used as GO", "BTN_GO", 130)):
        sw = s.place("SW_Push", ref, name, x, 127)
        s.connect((*sw["1"][:2], -1), net)
        s.connect((*sw["2"][:2], 1), "GND")
    s.text("Supply pins follow the wiring table in LAFVIN's web guide: screen and amplifier on 5V, card reader on 3V3, amplifier SD joined to its VCC.\n"
           "That table is for their breadboard version, so meter check 4 still confirms the board. No wiring changes either way.\n"
           "J9's pin order is the order of that table. Compare it with the print on the module.\n\n"
           "LAFVIN publishes no schematic that I could find, so this page is a reconstruction from its source code\n"
           "(LAFVIN-Retro-Game-Kit, dev branch, targets/esp32-s3-devkit/config.h), its web guide and its photos.\n"
           "The board has no USB, battery or headphone port of its own. The board is cut 75 mm from its top edge.\n"
           "MENU and OPTION stay, as RESET and GO. The d-pad, SELECT, START, SW-A and SW-B are cut off. UP's four pads stay, on position 11.", 14, 141, 1.6)
    return s


def addons_sheet():
    s = Sheet("addons", "Headphones, microphone, motion and infrared", 4)
    s.frame("Sound chip, microphone and headphone jack (ES8311, as in the ADV)", 12, 12, 134, 84)
    v = s.place("M5Stack_Atomic_Audio-3.5_Base", "U4", "M5Stack Atomic Audio-3.5 Base (A166): ES8311 0x18, I/O chip 0x43", 62, 24)
    jack = s.place("AudioJack4", "J6", "3.5 mm TRRS, PJ-342 (CTIA)", 118, 59, 180)
    for n, net in {"T": "HP_OUT", "R1": "HP_OUT", "R2": "GND", "S": "HP_MIC"}.items():
        s.connect((*jack[n][:2], -1), net, 7.62)
    s.text("J6 is built into the base. No wire to fit.\nTip and first ring carry the same mono sound,\nas on the ADV. Second ring is ground and the\nsleeve is a headset microphone.\nA plug mutes the base's own speaker.\nInside: OUTP, 1 uF, 10R, then the jack.\nThe ADV uses 22 uF and 10R.", 16, 58, 1.5)
    for n, net in {"HP": "HP_OUT", "MIC": "HP_MIC", "1": "NC", "3": "I2S_DOUT", "5": "I2S_WS", "7": "I2S_DIN", "9": "I2S_BCLK", "2": "I2C_SCL", "4": "I2C_SDA", "6": "5V", "8": "GND"}.items():
        s.connect(v[n], net)
    s.frame("Motion sensor", 150, 12, 135, 40)
    b = s.place("BMI270_module", "U5", "BMI270, I2C 0x68 or 0x69", 218, 24)
    for n, net in {"1": "3V3", "2": "GND", "3": "I2C_SCL", "4": "I2C_SDA"}.items():
        s.connect(b[n], net)
    s.frame("Infrared transmitter", 150, 56, 135, 68)
    g = s.place("Grove_Infrared_Emitter", "U6", "Seeed Grove Infrared Emitter v1.1", 218, 70)
    for n, net in {"1": "IR_TX", "2": "NC", "3": "3V3", "4": "GND"}.items():
        s.connect(g[n], net)
    s.text("Inside: NPN transistor S9013, 1k to its base, 22k to GND, 11R and a TSAL6200 LED.\n"
           "A high signal lights the LED, and it stays off while the ESP32-S3 starts.", 154, 96, 1.6)
    s.text("Notes\n1. The base's DSIN and AOUT are named from its own side: DSIN takes sound data, AOUT gives microphone data.\n"
           "2. U2 on the LAFVIN board and U4 share the same three sound lines, so both speakers play. Headphones mute only U4.\n"
           "    Pull the three wires to LAFVIN positions 9, 10 and 3 to silence U2.\n"
           "3. U4 makes its own 3.3 V from 5 V, and M5Stack's schematic shows its 3V3 pin joined to nothing. Without 5 V it does not work.", 14, 130, 1.6)
    return s


def power_sheet():
    s = Sheet("power", "Battery, charger and power switch", 5)
    s.frame("Fit this last, after everything works on USB", 12, 12, 273, 108)
    u = s.place("NULLLAB_PM11", "U7", "NULLLAB PM11: 1200 mAh LiPo, charger, 5 V supply, switch", 150, 35)
    bat, gnd, out = (u[n] for n in ("VBAT", "GND", "5V"))
    s.wire(bat[:2], (90 // 2.54 * 2.54, bat[1]))
    s.wire(gnd[:2], (gnd[0] - 25.4, gnd[1]))
    s.rail("GND", gnd[0] - 25.4, gnd[1])
    d = s.place("D_Schottky", "D2", "1N5817", out[0] + 20.32, out[1], 180)
    anode, cathode = d["2"][:2], d["1"][:2]
    s.wire(out[:2], anode)
    s.wire(cathode, (cathode[0] + 17.78, cathode[1]))
    s.rail("5V", cathode[0] + 17.78, cathode[1])
    s.flag(cathode[0] + 5.08, cathode[1])
    s.dot(cathode[0] + 5.08, cathode[1])
    s.nc(u["3V3"])
    x = 90 // 2.54 * 2.54
    r4 = s.place("R", "R4", "100k", x, bat[1] + 33.02)
    s.wire((x, bat[1]), r4["1"][:2])
    x = r4["1"][0]
    r5 = s.place("R", "R5", "100k", x, r4["2"][1] + 6.35)
    s.wire(r4["2"][:2], r5["1"][:2])
    mid = (x, r4["2"][1])
    s.dot(*mid)
    c = s.place("C", "C1", "100nF", x + 15.24, mid[1] + 6.35)
    s.wire(mid, (c["1"][0], mid[1]), c["1"][:2])
    s.dot(c["1"][0], mid[1])
    s.connect((c["1"][0], mid[1], 1), "VBAT_SENSE", 7.62)
    s.rail("GND", *r5["2"][:2])
    s.rail("GND", *c["2"][:2])
    fx = 251.46
    s.flag(fx, 85.09)
    s.rail("GND", fx, 85.09)
    s.text("Notes\n1. D2 stops USB power on the ESP32-S3 board from flowing back into the PM11's 5 V output.\n"
           "2. To charge: PM11 switch ON, USB-C into the PM11. Before plugging USB into the ESP32-S3, switch the PM11 off and\n"
           "   unplug its USB-C, until meter check 6 has shown how that board's 5V pin behaves.\n"
           "3. Leave the PM11's 3V3 output empty. The ESP32-S3 board makes its own 3.3 V from the 5V terminal.\n"
           "4. R4 and R5 halve the battery voltage. M5Unified expects that on GPIO10 for the Cardputer ADV.\n"
           "5. VBAT comes after the PM11's switch, so the divider draws nothing when it is off.", 14, 126, 1.6)
    return s


def bay_sheet():
    s = Sheet("bay", "Expansion bay, beside the screen", 6)
    s.frame("EXT header, in the Cardputer ADV's pin order", 12, 12, 134, 60)
    e = s.place("ADV_EXT_2x7", "J4", "2 x 7 socket, 2.54 mm", 62, 26)
    for n, net in {"1": "EXT_RST", "3": "EXT_INT", "5": "EXT_BUSY", "7": "SD_CLK", "9": "SD_MOSI", "11": "SD_MISO", "13": "EXT_CS",
                   "2": None, "4": "GND", "6": "5V", "8": "I2C_SDA", "10": "I2C_SCL", "12": "EXT_TX", "14": "EXT_RX"}.items():
        s.connect(e[n], net)
    s.frame("Grove ports", 150, 12, 135, 100)
    g = s.place("Grove_port_G1_G2", "J5", "Grove port, G1 and G2", 218, 26)
    for n, net in {"1": "GND", "2": "5V", "3": "GROVE_G2", "4": "GROVE_G1"}.items():
        s.connect(g[n], net)
    for ref, y in (("J12", 54), ("J13", 82)):
        p = s.place("Grove_port_I2C", ref, "Grove port, I2C", 218, y)
        for n, net in {"1": "GND", "2": "5V", "3": "I2C_SDA", "4": "I2C_SCL"}.items():
            s.connect(p[n], net)
    s.text("Notes\n1. All of this sits on one small soldered board under the bay, which also replaces the breadboard.\n"
           "2. Pin numbers and names are M5Stack's, from its Cardputer ADV page. That page does not say where the header sits on the ADV.\n"
           "3. Pin 2, 5VIN, is left empty: M5Stack's page does not give its direction or limits.\n"
           "4. SCK, MOSI and MISO are shared with the microSD card, as on the ADV.\n"
           "5. A unit on J12 or J13 that runs from 5 V must still hold SDA and SCL at 3.3 V. Measure it alone first.\n"
           "6. The bay's unit dock and speaker grille are mechanical. The speaker stays on J10, page 3, on a longer lead if needed.\n"
           "7. An ADV Cap module should match electrically. Whether it fits mechanically is not checked.", 14, 120, 1.6)
    return s


def root_sheet(subs):
    s = Sheet(PROJECT, "ADV Max", 1)
    s.text("ADV Max", 20, 20, 7, True)
    s.text("An M5Stack Cardputer ADV work-alike built from a LAFVIN retro game board, an ESP32-S3 N16R8 and an M5Stack keyboard.\n"
           "Global labels connect the pages. Every page is generated from hardware/wiring.py, which the firmware's pin map is checked against.", 20, 34, 1.7)
    for i, sub in enumerate(subs):
        x, y = 20 + (i % 2) * 132, 60 + (i // 2) * 50
        s.items.append(
            f'(sheet (at {x} {y}) (size 122 30) (fields_autoplaced yes) (stroke (width 0.2) (type solid)) (fill (color 0 0 0 0)) (uuid "{uid("sheet" + sub.name)}")\n'
            f'(property "Sheetname" {q(sub.title)} (at {x} {y - 1} 0) (effects (font (size 2 2) (bold yes)) (justify left bottom)))\n'
            f'(property "Sheetfile" "{sub.name}.kicad_sch" (at {x} {y + 31} 0) (effects (font (size 1.5 1.5)) (justify left top)))\n'
            f'(instances (project "{PROJECT}" (path "/{uid("root")}" (page "{sub.page}")))))')
    about = ["Page 2. The 18 jumper wires and the keyboard.", "Page 3. Screen, amplifier and card reader, reconstructed.",
             "Page 4. Parts to add, one at a time.", "Page 5. Fitted last.", "Page 6. EXT header and Grove ports."]
    for i, line in enumerate(about):
        s.text(line, 25 + (i % 2) * 132, 73 + (i // 2) * 50, 1.8)
    return s


subs = [main_sheet(), lafvin_sheet(), addons_sheet(), power_sheet(), bay_sheet()]
for sheet in [root_sheet(subs), *subs]:
    sheet.write()
symbols = [BOXES[n].sexpr() if n in BOXES else stock_symbol(STOCK[n][0], n) for n in sorted({n for sub in subs for n in sub.used})]
(HERE / f"{PROJECT}.kicad_sym").write_text('(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor") (generator_version "8.0")\n' + "\n".join(symbols) + ")\n", encoding="utf-8")
(HERE / "sym-lib-table").write_text(f'(sym_lib_table (version 7) (lib (name "{PROJECT}")(type "KiCad")(uri "${{KIPRJMOD}}/{PROJECT}.kicad_sym")(options "")(descr "ADV Max")))\n')
if not (HERE / f"{PROJECT}.kicad_pro").exists():
    (HERE / f"{PROJECT}.kicad_pro").write_text('{"meta": {"filename": "advmax.kicad_pro", "version": 1}}\n')
