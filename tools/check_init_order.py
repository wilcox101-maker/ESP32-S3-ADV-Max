"""Fail if an app's globals are constructed before M5Cardputer.

An app's `M5Canvas canvas(&M5Cardputer.Display)` reads a reference that the
M5Cardputer constructor fills in. ESP32-S3 startup runs .init_array from its
last entry to its first, so M5Cardputer must sit after the app's entry.
Usage: python tools/check_init_order.py firmware.elf [app_symbol_part]
"""
import re
import struct
import subprocess
import sys
from pathlib import Path


def main() -> int:
    elf = sys.argv[1]
    app = sys.argv[2] if len(sys.argv) > 2 else "setupv|canvas"
    bin_dir = Path.home() / ".platformio/packages/toolchain-xtensa-esp-elf/bin"
    nm = next(p for p in bin_dir.iterdir() if re.fullmatch(r"xtensa-esp32s3-elf-nm(\.exe)?", p.name))
    symbols = {}
    for line in subprocess.check_output([str(nm), elf], text=True).splitlines():
        parts = line.split()
        if len(parts) == 3:
            symbols[parts[2]] = int(parts[0], 16)
    start, end = symbols["__init_array_start"], symbols["__init_array_end"]

    data = Path(elf).read_bytes()
    phoff, phsize, phnum = struct.unpack_from("<I", data, 28)[0], *struct.unpack_from("<HH", data, 42)
    for i in range(phnum):
        _, offset, vaddr, _, size = struct.unpack_from("<5I", data, phoff + i * phsize)
        if vaddr <= start < vaddr + size:
            raw = data[offset + start - vaddr : offset + end - vaddr]
            break
    entries = list(struct.unpack(f"<{len(raw) // 4}I", raw))
    index = {name: entries.index(addr) for name, addr in symbols.items() if name.startswith("_GLOBAL__sub_I") and addr in entries}
    library = index["_GLOBAL__sub_I_M5Cardputer"]
    apps = {n: i for n, i in index.items() if re.search(app, n)}
    print("M5Cardputer at", library, "app at", apps)
    if not apps or any(i > library for i in apps.values()):
        print("FAIL: the app's globals are constructed first")
        return 1
    print("OK: M5Cardputer is constructed first")
    return 0


sys.exit(main())
