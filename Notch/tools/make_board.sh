#!/bin/zsh
# Rebuild Notch.kicad_pcb from the schematic: placement -> routing -> pours/silk -> DRC.
# WARNING: overwrites Notch.kicad_pcb (all manual edits are lost).
# Needs a Python with numpy for the router:  ROUTER_PY=/path/to/python tools/make_board.sh
set -e
cd "${0:A:h}/.."
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
RPY=${ROUTER_PY:-python3}
TMP=$(mktemp -d)
$K sch export netlist --format kicadxml -o $TMP/net.xml Notch.kicad_sch >/dev/null
$KPY tools/build_pcb.py $TMP/net.xml Notch.kicad_pcb $TMP/pads.json 2>&1 | grep -v -E 'wxApp|stdpbase' || true
$RPY tools/router.py $TMP/pads.json $TMP/routes.json | grep -E 'FAILED|no GND|stubs|stitch|segments' || true
$KPY tools/apply_routes.py Notch.kicad_pcb $TMP/routes.json 2>&1 | grep -v -E 'wxApp|stdpbase' || true
$K pcb drc --schematic-parity -o $TMP/drc.rpt Notch.kicad_pcb | tail -3 | head -2
grep -E '^\[' $TMP/drc.rpt | sed 's/:.*//' | sort | uniq -c
echo "DRC report: $TMP/drc.rpt"
