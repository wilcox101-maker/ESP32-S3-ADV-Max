#!/bin/sh
# Rebuild the schematic, run KiCad's electrical rules check, then compare the netlist with the wiring table.
set -e
cd "$(dirname "$0")"
python3 make_schematic.py
kicad-cli sch erc --severity-all --exit-code-violations -o erc.rpt advmax.kicad_sch
kicad-cli sch export netlist --format kicadxml -o advmax-netlist.xml advmax.kicad_sch
kicad-cli sch export pdf -o advmax-schematic.pdf advmax.kicad_sch
sed -i "s|$PWD/||" advmax-netlist.xml  # keep local folder names out of the file
python3 ../check_wiring.py
