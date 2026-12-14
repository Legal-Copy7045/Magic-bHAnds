#!/usr/bin/env python3
"""JLCPCB assembly files (BOM + component placement) from the .kicad_pcb.

Run after routing too; placement doesn't change. Positions are in the same frame as
the Gerbers and drill files (KiCad's page coordinates, y up), so the placement lines up
with the copper without any offset.

Two placement files:
- cpl.csv, for JLCPCB: KiCad's angle plus JLC_ROTATION, because JLCPCB's own models of
  some parts sit at a different angle from KiCad's footprints. The corrections were read
  off JLCPCB's placement preview (Nov 2026): pin 1 on the silkscreen triangle. J1 also
  moves by JLC_OFFSET: JLCPCB's model of the USB-C socket is drawn 1.3 mm further out
  than the part sits.
- cpl-kicad.csv, for other assemblers (PCBWay and so on): KiCad's angles as they are.

Two BOMs: bom.csv in JLCPCB's columns, and bom-pcbway.csv in PCBWay's (quantity per board,
manufacturer, package, part type, notes).
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).parent))
from netlist import PARTS  # noqa: E402



# Degrees added to KiCad's angle (counter-clockwise) for JLCPCB's models. U1: its model's
# leads run the other way and pin 1 sits a quarter-turn round; U2, U3: SOT-23 models are
# half a turn from KiCad's footprints (all read off the carrier's preview, Nov 2026). U4 is the
# same SOT-23-6 model as U3. The parts new on version 2 (U5, U6, U7, C5, J2, J3, J4, SW1, SW2)
# have no correction yet: check each in JLCPCB's preview (README) and add it here.
# U7 (MAX98357A TQFN): JLCPCB's model has pin 1 a quarter-turn round from KiCad's (hybrid preview, Dec 2026).
JLC_ROTATION = {"U1": 270, "U2": 180, "U3": 180, "U4": 180, "U7": 270}
# Millimetres added to KiCad's position (board x to the right, y up) for JLCPCB's models.
# J1: JLCPCB's TYPE-C-31-M-12 model sits about 1.3 mm out past the board edge along the
# socket's axis (Nov 2026 preview: shell 1.8 mm past the edge instead of 0.5 mm, rear slots
# and signal pads 1.3 mm behind the shell), so its centroid moves 1.3 mm into the board
# (+x: J1 overhangs the left edge, rotated -90). The copper is unchanged.
JLC_OFFSET = {"J1": (1.3, 0.0)}
# Through-hole parts whose KiCad origin is pin 1: the CPL gives the centre of their pads, which
# is where JLCPCB's model sits (Dec 2026 preview: J3 sat one pitch off, the sockets half their length).
PAD_CENTRE = ("J3",)

# Manufacturer of each MPN, from its LCSC listing (Nov 2026), for assemblers that ask for it.
MAKER = {
    "CL05A105KA5NQNC": "Samsung Electro-Mechanics", "CL21A106KAYNNNE": "Samsung Electro-Mechanics",
    "CL05B104KO5NNNC": "Samsung Electro-Mechanics", "KT-0603G": "Hubei KENTO Elec",
    "SMAJ5.0A": "MDD (Microdiode Semiconductor)", "SS34": "MDD (Microdiode Semiconductor)",
    "SMD1812P350TF/16": "RUILON (Shenzhen Ruilongyuan Elec)", "TYPE-C-31-M-12": "Korean Hroparts Elec (HRO)",
    "CH224A": "WCH (Jiangsu Qin Heng)", "SN74AHCT1G125DBVR": "Texas Instruments", "SRV05-4.TCT": "Semtech",
    "CL21A226MAQNNNE": "Samsung Electro-Mechanics", "USBLC6-2SC6": "STMicroelectronics", "LDL1117S33R": "STMicroelectronics",
    "ESP32-S3-WROOM-1-N16R8": "Espressif", "MAX98357AETE+T": "Analog Devices (Maxim)", "TS-1187A-B-A-B": "XKB Connection",
    "S2B-PH-K-S(LF)(SN)": "JST", "S4B-PH-K-S(LF)(SN)": "JST", "XT1A102M1010": "JARSON", "KF250NH-3.5-3P": "Cixi Kefa Elec",
}
# The package as an assembler names it, from the KiCad footprint.
PACKAGE = {"C_0402_1005Metric": "0402", "R_0402_1005Metric": "0402", "C_0805_2012Metric": "0805",
           "LED_0603_1608Metric": "0603", "D_SMA": "SMA (DO-214AC)", "Fuse_1812_4532Metric": "1812",
           "SOT-23-5": "SOT-23-5", "SOT-23-6": "SOT-23-6", "CH224K_ESSOP-10": "ESSOP-10 (exposed pad)",
           "USB_C_Receptacle_HRO_TYPE-C-31-M-12_EdgeTrim": "USB-C 16-pin SMD + 4 through-hole shell tabs",
           "SOT-223-3_TabPin2": "SOT-223", "ESP32-S3-WROOM-1_NoVias": "Module 25.5 x 18 mm (castellated, exposed GND pad)",
           "TQFN-16-1EP_3x3mm_P0.5mm_EP1.23x1.23mm": "TQFN-16 3x3 (exposed pad)", "SW_TS-1187A": "SMD 5.1 x 5.1 mm",
           "CP_Elec_10x10.5": "SMD electrolytic 10 x 10.5 mm", "JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal": "JST-PH 2-pin, right angle, through-hole",
           "JST_PH_S4B-PH-K_1x04_P2.00mm_Horizontal": "JST-PH 4-pin, right angle, through-hole",
           "Terminal_PushIn_KF250NH-3.5-3P": "Push-in terminal 3-way 3.5 mm, through-hole"}
NOTES = {
    "U1": "No substitute. Pin 1 at the silkscreen triangle. Exposed pad is GND, must be soldered",
    "U2": "Pin 1 at the silkscreen triangle", "U3": "Pin 1 at the silkscreen triangle",
    "D1": "Polarised: cathode to pad 1", "D2": "Unidirectional TVS: cathode (band) to pad 1",
    "D3": "Polarised: cathode (band) to pad 1", "F1": "No substitute: must be the 16 V version (/16)",
    "J1": "No substitute. Overhangs the board edge 0.5 mm by design; solder the 4 shell tabs",
    "U4": "Pin 1 at the silkscreen triangle", "U5": "Tab is the 3.3 V output", "U6": "No substitute: must be N16R8 (16 MB flash, 8 MB octal PSRAM). Exposed pad is GND",
    "U7": "Exposed pad is GND, must be soldered", "C5": "Polarised: minus stripe away from pad 1",
    "J3": "Wire-entry openings face the board edge", "J2": "Opening faces the board edge", "J4": "Opening faces the board edge",
}


def main(pcb: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    board = pcbnew.LoadBoard(str(pcb))
    info = {p["ref"]: p for p in PARTS}
    groups = defaultdict(list)
    rows = []
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.GetReference()
        if info[ref].get("asm") not in ("smt", "tht"):
            continue  # not a part (test pads, holes); through-hole parts are assembled too
        pos = fp.GetPosition()
        if ref in PAD_CENTRE:  # origin at pin 1, but JLCPCB places the body's centre
            pads = [pd.GetPosition() for pd in fp.Pads() if pd.GetNumber()]
            pos = pcbnew.VECTOR2I((min(q.x for q in pads) + max(q.x for q in pads)) // 2,
                                  (min(q.y for q in pads) + max(q.y for q in pads)) // 2)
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
            w.writerow([value, ",".join(sorted(refs)), fp, mpn, lcsc])
    with open(out / "bom-pcbway.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item #", "Designator", "Qty", "Manufacturer", "Mfg Part #", "Description / Value",
                    "Package / Footprint", "Type", "LCSC Part #", "Notes"])
        for i, ((value, fp, mpn, lcsc), refs) in enumerate(sorted(groups.items(), key=lambda g: g[1][0]), 1):
            refs = sorted(refs)
            maker = MAKER.get(mpn) or ("UNI-ROYAL (Uniroyal Elec)" if mpn.startswith("0402WGF") else "")
            note = "; ".join(NOTES[r] for r in refs if r in NOTES)
            kind = "THT" if info[refs[0]]["asm"] == "tht" else "SMD"
            w.writerow([i, ",".join(refs), len(refs), maker, mpn, value, PACKAGE.get(fp, fp), kind, lcsc, note])
    print(f"wrote {out}/bom.csv, bom-pcbway.csv, cpl.csv (JLCPCB) and cpl-kicad.csv")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
