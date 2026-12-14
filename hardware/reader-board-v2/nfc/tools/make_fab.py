#!/usr/bin/env python3
"""JLCPCB assembly files (BOM + component placement) from the .kicad_pcb.

Every part is surface mount, on the front (top) layer: no through-hole parts. The empty tuning pads (C19, C20, C23, C24), R8 (empty supply option), the antenna, test points and
holes are left out of both files.

Positions are in the same frame as the Gerbers and drill files (KiCad's page coordinates, y up), so the
placement lines up with the copper without any offset.

- cpl.csv, for JLCPCB: KiCad's angle plus JLC_ROTATION, because JLCPCB's own models of some parts sit at
  a different angle from KiCad's footprints. Check every one against the placement preview before paying:
  pin 1 of U1 (PN532) and U2 (regulator) on the silkscreen dot/triangle, Y1 on its pin-1 corner, and J1's
  pin 1 (GND) at the top, nearest the board's top edge.
- cpl-kicad.csv, for other assemblers: KiCad's angles as they are.
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).parent))
from netlist import PARTS  # noqa: E402

# Degrees added to KiCad's angle (counter-clockwise) for JLCPCB's models.
# U1 (QFN-40): KiCad's footprint and JLCPCB's QFN model both have pin 1 at the top-left corner at 0 degrees
#   (IPC-7351 zero orientation, which JLCPCB follows for QFNs), so no correction.
# U2 (SOT-23-5): JLCPCB's SOT-23 models sit half a turn from KiCad's (the carrier board's U2/U3, read off
#   JLCPCB's preview in Nov 2026), so 180.
# Y1 (3225 crystal): symmetric pads; pin 1 marking only. 0.
# J1 (B4B-PH-SM4-TB, SMD vertical): KiCad's footprint (origin at the part's centre, pins along x, pin 1 at -x,
#   tabs behind) is drawn the way JST's own drawing and LCSC's model show the part, so 0 is the expected value,
#   but it is NOT confirmed on JLCPCB's preview yet. Check it: the 4 signal leads on the 4 long pads, the 2
#   metal tabs on the 2 big pads (towards the board's centre), pin 1 at the top. A part turned 180 degrees
#   still lands on its pads but swaps GND/SCL and +5V/SDA, so this check matters.
JLC_ROTATION = {"U1": 0, "U2": 180, "Y1": 0, "J1": 0}
JLC_OFFSET: dict[str, tuple[float, float]] = {}

def main(pcb: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    board = pcbnew.LoadBoard(str(pcb))
    info = {p["ref"]: p for p in PARTS}
    groups = defaultdict(list)
    rows = []
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.GetReference()
        if info[ref].get("asm") != "smt":
            continue  # empty pad, test point, hole or the antenna
        pos = fp.GetPosition()
        x = pcbnew.ToMM(pos.x)  # same origin as the Gerbers (absolute), which flip y
        y = -pcbnew.ToMM(pos.y)
        rows.append((ref, x, y, fp.GetOrientationDegrees()))
        p = info[ref]
        groups[(p["value"], p["fp"].split(":")[1], p["mpn"], p["lcsc"])].append(ref)
    for name, extra, shift in (("cpl.csv", JLC_ROTATION, JLC_OFFSET), ("cpl-kicad.csv", {}, {})):
        with open(out / name, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
            for ref, x, y, rot in rows:
                dx, dy = shift.get(ref, (0.0, 0.0))
                w.writerow([ref, f"{x + dx:.3f}mm", f"{y + dy:.3f}mm", "Top",
                            f"{(rot + extra.get(ref, 0)) % 360:.0f}"])
    with open(out / "bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "MPN", "LCSC Part #"])
        for (value, fp, mpn, lcsc), refs in sorted(groups.items(), key=lambda g: g[1][0]):
            w.writerow([value, ",".join(sorted(refs, key=lambda r: (r[0], int(r[1:]) if r[1:].isdigit() else 0))),
                        fp, mpn, lcsc])
    print(f"wrote {out}/bom.csv, cpl.csv (JLCPCB) and cpl-kicad.csv")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
