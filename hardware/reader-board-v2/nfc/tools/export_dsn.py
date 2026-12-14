#!/usr/bin/env python3
"""Export a Specctra DSN for Freerouting.

The board has one net class (netlist.TRACK / CLEARANCE) and no copper pours, so this is KiCad's own export.
The antenna is footprint graphics (a net tie) that the DSN doesn't carry; the keep-out areas over its band
(make_pcb.py) are exported, so the router stays inside the loop.

Usage: export_dsn.py board.kicad_pcb board.dsn
"""

import sys

import pcbnew

board = pcbnew.LoadBoard(sys.argv[1])
if not pcbnew.ExportSpecctraDSN(board, sys.argv[2]):
    raise SystemExit("export failed")
print("exported", sys.argv[2])
