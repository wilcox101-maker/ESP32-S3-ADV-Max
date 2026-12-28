"""Checks that the exported netlist, the wiring table, the firmware's pin map and
M5Unified's Cardputer ADV pins all agree. Exits 1 if anything differs."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.dont_write_bytecode = True
from wiring import GPIO_ALIAS, HUB, J1, J3, MCU

ROOT = Path(__file__).parent
errors = []


def check(ok, what):
    if not ok:
        errors.append(what)


nets = {}  # (ref, pin) -> net
members = {}
for net in ET.parse(ROOT / "schematic/advmax-netlist.xml").getroot().iter("net"):
    name = net.get("name").lstrip("/")
    for node in net.iter("node"):
        nets[node.get("ref"), node.get("pin")] = name
        members.setdefault(name, set()).add(node.get("ref"))


def terminals(ref):
    return {f"{side}{i + 1}": (label, nets.get((ref, f"{side}{i + 1}"))) for side, row in (("L", J1), ("R", J3)) for i, label in enumerate(row)}


mcu = {net: label for label, net in terminals("U1").values()}
hub = {net: label for label, net in terminals("J1").values()}
for sig, term in MCU.items():
    check(mcu.get(sig) == term, f"{sig}: schematic uses terminal {mcu.get(sig)}, table says {term}")
for sig, pos in HUB.items():
    check(hub.get(sig) == pos, f"{sig}: schematic uses LAFVIN position {hub.get(sig)}, table says {pos}")
for ref in ("U1", "J1"):
    for pin, (label, net) in terminals(ref).items():
        if label in ("35", "36", "37", "45", "19", "20", "RX") or (label == "0" and ref == "J1"):
            check(net is None or net.startswith("unconnected"), f"{ref} {label} must stay empty, has {net}")
        for rail, name in (("3V3", "+3V3"), ("5V", "+5V"), ("GND", "GND")):
            check(net != name or label == rail, f"{name} lands on {ref} position {label}")
check(len(set(MCU.values())) == len(MCU), "one ESP32-S3 terminal carries two signals")
check(len(set(HUB.values())) == len(HUB), "one LAFVIN position carries two signals")

for sig in ("I2C_SDA", "I2C_SCL"):
    check({"U1", "J2", "J3", "U4", "U5"} <= members.get(sig, set()), f"{sig} does not reach every I2C part")
expected = {
    "U6": {"1": "IR_TX", "2": None, "3": "+3V3", "4": "GND"},
    "J2": {"1": None, "2": "GND", "3": "GND", "4": "GND", "5": "+3V3", "6": None, "7": "I2C_SCL", "8": "I2C_SDA", "9": "KB_INT", "10": None},
    "DS1": {"1": "GND", "2": "+5V", "3": "LCD_DC", "4": "LCD_CS", "5": "LCD_SCLK", "6": "LCD_MOSI", "7": "LCD_RST", "8": "LCD_BL"},
    "U2": {"1": "+5V", "2": "+5V", "3": "I2S_DOUT", "4": None, "5": "I2S_BCLK", "6": "I2S_WS", "7": "GND", "SPK+": "SPK+", "SPK-": "SPK-"},
    "U3": {"VCC": "+3V3", "GND": "GND", "DO2": None, "CS": "SD_CS", "CLK": "SD_CLK", "MOSI": "SD_MOSI", "MISO": "SD_MISO", "DO1": None},
    "J10": {"1": "SPK+", "2": "SPK-"},
    "J4": {"1": "EXT_RST", "2": None, "3": "EXT_INT", "4": "GND", "5": "EXT_BUSY", "6": "+5V", "7": "SD_CLK", "8": "I2C_SDA", "9": "SD_MOSI", "10": "I2C_SCL",
           "11": "SD_MISO", "12": "EXT_TX", "13": "EXT_CS", "14": "EXT_RX"},
    "J5": {"1": "GND", "2": "+5V", "3": "GROVE_G2", "4": "GROVE_G1"},
    "J12": {"1": "GND", "2": "+5V", "3": "I2C_SDA", "4": "I2C_SCL"},
    "J13": {"1": "GND", "2": "+5V", "3": "I2C_SDA", "4": "I2C_SCL"},
    "SW1": {"1": "BTN_RST", "2": "GND"},
    "SW2": {"1": "BTN_GO", "2": "GND"},
    "LS1": {"1": "SPK+", "2": "SPK-"},
    "J6": {"T": "HP_OUT", "R1": "HP_OUT", "R2": "GND", "S": "HP_MIC"},
    "U4": {"HP": "HP_OUT", "MIC": "HP_MIC", "1": None, "2": "I2C_SCL", "3": "I2S_DOUT", "4": "I2C_SDA", "5": "I2S_WS", "6": "+5V", "7": "I2S_DIN", "8": "GND", "9": "I2S_BCLK"},
}
expected |= {"J7": expected["DS1"], "J8": {k: v for k, v in expected["U2"].items() if len(k) == 1},
             "J9": {str(i + 1): v for i, v in enumerate(expected["U3"].values())}}  # each module and its socket carry the same nets
for ref, pins in expected.items():
    for pin, want in pins.items():
        got = nets.get((ref, pin))
        check(got == want or (want is None and (got or "unconnected").startswith("unconnected")), f"{ref} pin {pin}: {got}, expected {want}")

gpio = {sig: int(GPIO_ALIAS.get(term, term)) for sig, term in MCU.items() if GPIO_ALIAS.get(term, term).isdigit()}
header = (ROOT / "../lib/AdvMax/src/advmax_pins.h").read_text()
firmware = {k: int(v) for k, v in re.findall(r"\b((?:LCD|SD|IR)_\w+) = (\d+)", header) if k != "LCD_HZ"}
for sig, pin in firmware.items():
    check(gpio.get(sig) == pin, f"{sig}: firmware uses GPIO{pin}, table says {gpio.get(sig)}")
# Cardputer ADV pins, from docs.m5stack.com/en/core/Cardputer-Adv and M5Unified 0.3.1
ADV = {"I2C_SDA": 8, "I2C_SCL": 9, "KB_INT": 11, "I2S_BCLK": 41, "I2S_WS": 43, "I2S_DOUT": 42, "I2S_DIN": 46, "VBAT_SENSE": 10,
       "SD_CS": 12, "SD_CLK": 40, "SD_MOSI": 14, "SD_MISO": 39, "GROVE_G1": 1, "GROVE_G2": 2,
       "BTN_GO": 0, "EXT_RST": 3, "EXT_INT": 4, "EXT_CS": 5, "EXT_BUSY": 6, "EXT_TX": 13, "EXT_RX": 15}
for sig, pin in ADV.items():
    check(gpio.get(sig) == pin, f"{sig}: Cardputer ADV uses GPIO{pin}, table says {gpio.get(sig)}")

print("\n".join(errors) if errors else f"OK: {len(MCU)} ESP32-S3 signals, {len(HUB)} LAFVIN positions, {len(firmware)} firmware pins and {len(ADV)} ADV pins agree")
sys.exit(bool(errors))
