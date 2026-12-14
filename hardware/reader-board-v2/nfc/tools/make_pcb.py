#!/usr/bin/env python3
"""Place the MagicBand Reader NFC board from netlist.py (KiCad 7 pcbnew API).

Writes an unrouted .kicad_pcb (footprints, nets, outline, antenna keep-outs, silkscreen) and the .kicad_pro
with the net class the autorouter uses. build.sh then routes it with Freerouting.

Board: 42.7 x 40.4 mm, 2 layers, 1.6 mm: the Elechouse PN532 V3 module's own outline (from its drawing),
with its two M3 holes in the same places (diagonally opposite, 7.5/7.6 mm in from the top-left and the
bottom-right edges, 27.8 x 25.2 mm apart), so the V3's standoffs fit. The loop is the V3's (make_antenna_fp.py).
The diagonal is 59 mm, well inside the LED ring's 78 mm opening.

Sides:
- Back (B.Cu): the 4-turn loop antenna, the side that faces the user (behind the reader's face).
- Front (F.Cu): every part, all assembled by JLCPCB on this one side; they sit inside the loop.

There is no copper pour anywhere: a ground plane inside or near the loop would act as a shorted turn and
detune it. Ground is routed as tracks. Keep-out areas over the antenna band (both layers) keep every track
and via off it; only the antenna's own feed strips cross it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).parent))
import make_antenna_fp as ant  # noqa: E402
from netlist import CLEARANCE, PARTS, TRACK  # noqa: E402

FPDIR = Path("/usr/share/kicad/footprints")
LOCAL = Path(__file__).parent / "lib"
X0, Y0 = 100.0, 80.0  # board origin on the page (mm)
W, H = ant.BOARD_W, ant.BOARD_H
CX, CY = W / 2, H / 2  # loop centre
# The V3's mounting holes (its drawing: 7.50 mm from the right edge and 7.60 mm from the bottom, the other
# 27.80 mm left and 25.20 mm up from it). M3, with a 3 mm keep-out round each for the screw head and standoff.
HOLES = {"H1": (W - 7.5 - 27.8, H - 7.6 - 25.2), "H2": (W - 7.5, H - 7.6)}
HOLE_KEEP = 3.0
J1_LABEL_X = 3.4  # J1 pin names, on the front over the band (no front copper there)
# Area inside the loop that tracks may use: the band's inner edge less a margin, and the inner turn's
# chamfers (|x| + |y| <= INNER_CUT, centred coordinates).
MARGIN = 0.5
INNER_X, INNER_Y = (v - MARGIN for v in ant.band()[0])
INNER_CUT = ant.band()[1] - MARGIN * 2 ** 0.5

# ref: (x, y, rotation) from the board's top-left corner, front view.
PLACE = {
    "ANT1": (CX, CY, 0),
    "H1": (*HOLES["H1"], 0), "H2": (*HOLES["H2"], 0),
    # Lead connector (SMD, top entry), left of the regulator; pin 1 (GND) at the top.
    "J1": (9.9, 18.0, 270), "C1": (17.35, 11.40, 0),
    # 3.3 V regulator beside it
    "U2": (18.95, 7.60, 0), "C2": (16.25, 7.20, 90), "C3": (21.75, 7.60, 90),
    # PN532 in the middle, rotated so pins 1-10 (TX, RX) face the antenna feed at the bottom edge
    "U1": (21.85, 17.20, 90),
    "C5": (23.75, 12.10, 0),                       # PVDD
    "C7": (16.75, 14.60, 0), "R8": (16.75, 16.00, 0),  # DVDD, DVDD supply option
    "R5": (16.75, 17.60, 0),                          # RSTPD_N pull-up
    "C4": (16.75, 19.00, 0), "C6": (16.0, 21.2, 90),  # VBAT, DVDD
    "C9": (18.55, 22.80, 90), "C10": (20.05, 22.80, 90), "C8": (23.35, 22.80, 90),  # TVDD, AVDD
    # Crystal and host-interface straps on the right
    "Y1": (29.95, 18.70, 0), "C11": (32.55, 17.10, 90), "C12": (32.55, 20.30, 90),
    "R6": (26.60, 16.95, 0),  # in line with I0 (pin 16)
    "R7": (29.15, 13.80, 0),
    # Receiver divider
    "C13": (24.85, 22.80, 90), "R2": (26.25, 22.80, 90), "C14": (27.65, 22.80, 90), "R1": (29.05, 22.80, 90),
    # Matching network: TX1 side on the left (to the loop's inner end B), TX2 side on the right (outer end A)
    "L1": (17.85, 27.00, 0), "C15": (15.35, 27.00, 90), "C17": (12.95, 26.40, 0), "C19": (12.95, 28.20, 0),
    "C21": (10.35, 27.00, 90), "C23": (8.75, 27.00, 90), "R3": (14.95, 31.00, 0),
    "L2": (25.85, 27.00, 0), "C16": (28.35, 27.00, 90), "C18": (30.75, 26.40, 0), "C20": (30.75, 28.20, 0),
    "C22": (33.35, 27.00, 90), "C24": (34.95, 27.00, 90), "R4": (28.75, 31.00, 0),
    # Power LED and test points, top right
    "R9": (33.75, 12.20, 0), "D1": (33.75, 10.60, 180),
    "TP1": (25.35, 6.40, 0), "TP2": (28.35, 6.40, 0), "TP3": (31.35, 6.40, 0),
}


def mm(v: float) -> int:
    return pcbnew.FromMM(v)


def pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(X0 + x), mm(Y0 + y))


def add_outline(board: pcbnew.BOARD, r: float = 1.0) -> None:
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pt(*a))
        s.SetEnd(pt(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        board.Add(s)

    def arc(center, start, angle):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetCenter(pt(*center))
        s.SetStart(pt(*start))
        s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T), True)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        board.Add(s)

    seg((r, 0), (W - r, 0))
    seg((W, r), (W, H - r))
    seg((W - r, H), (r, H))
    seg((0, H - r), (0, r))
    arc((W - r, r), (W - r, 0), 90)
    arc((W - r, H - r), (W, H - r), 90)
    arc((r, H - r), (r, H), 90)
    arc((r, r), (0, r), 90)


def add_keepout(board: pcbnew.BOARD, pts: list[tuple[float, float]], name: str) -> None:
    """No tracks, vias or pours on either layer (pads and footprints may sit in it)."""
    zone = pcbnew.ZONE(board)
    zone.SetIsRuleArea(True)
    zone.SetDoNotAllowCopperPour(True)
    zone.SetDoNotAllowTracks(True)
    zone.SetDoNotAllowVias(True)
    zone.SetDoNotAllowPads(False)
    zone.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    zone.SetLayerSet(ls)
    o = zone.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(mm(X0 + x), mm(Y0 + y))
    zone.SetZoneName(name)
    board.Add(zone)


def antenna_keepouts(board: pcbnew.BOARD) -> None:
    """The band, as four strips round the edges plus a triangle in each inner corner (the inner turn's
    chamfers), leaving the octagon inside the loop free for routing."""
    x0, x1, y0, y1 = CX - INNER_X, CX + INNER_X, CY - INNER_Y, CY + INNER_Y
    add_keepout(board, [(0, 0), (W, 0), (W, y0), (0, y0)], "antenna band top")
    add_keepout(board, [(0, y1), (W, y1), (W, H), (0, H)], "antenna band bottom")
    add_keepout(board, [(0, y0), (x0, y0), (x0, y1), (0, y1)], "antenna band left")
    add_keepout(board, [(x1, y0), (W, y0), (W, y1), (x1, y1)], "antenna band right")
    d = INNER_X + INNER_Y - INNER_CUT  # leg of each corner triangle
    for sx, sy, name in ((-1, -1, "top left"), (1, -1, "top right"), (-1, 1, "bottom left"), (1, 1, "bottom right")):
        cx, cy = CX + sx * INNER_X, CY + sy * INNER_Y
        add_keepout(board, [(cx, cy), (cx - sx * d, cy), (cx, cy - sy * d)], f"antenna chamfer {name}")
    # round the mounting holes (inside the loop, where the V3 has them): screw heads and standoffs
    import math
    for ref, (hx, hy) in HOLES.items():
        add_keepout(board, [(hx + HOLE_KEEP * math.cos(a * math.pi / 8), hy + HOLE_KEEP * math.sin(a * math.pi / 8))
                            for a in range(16)], f"mounting hole {ref}")


def add_text(board, text, x, y, size=1.0, layer=pcbnew.F_SilkS, angle=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(pt(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(max(size * 0.15, 0.15)))
    t.SetTextAngleDegrees(angle)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)
    return t


def write_project(path: Path) -> None:
    """One net class for everything (netlist.TRACK, CLEARANCE)."""
    classes = [dict(name="Default", clearance=CLEARANCE, track_width=TRACK, via_diameter=0.6, via_drill=0.3)]
    for c in classes:
        c.update(bus_width=12, diff_pair_gap=0.25, diff_pair_via_gap=0.25, diff_pair_width=0.2, line_style=0,
                 microvia_diameter=0.3, microvia_drill=0.1, pcb_color="rgba(0, 0, 0, 0.000)",
                 schematic_color="rgba(0, 0, 0, 0.000)", wire_width=6)
    proj = {
        "board": {"design_settings": {"defaults": {}, "rules": {
            "min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.5, "min_through_hole_diameter": 0.3,
            "min_copper_edge_clearance": 0.3, "min_hole_to_hole": 0.25, "min_hole_clearance": 0.25,
            "min_text_height": 0.8, "min_text_thickness": 0.15}}},
        "meta": {"filename": path.name, "version": 1},
        "net_settings": {"classes": classes, "meta": {"version": 3}, "net_colors": None,
                         "netclass_assignments": None, "netclass_patterns": []},
    }
    if path.exists():  # KiCad rewrites the project when it saves the board, dropping the classes: put them back
        old = json.loads(path.read_text())
        old["net_settings"] = proj["net_settings"]
        proj = old
    path.write_text(json.dumps(proj, indent=2) + "\n")


def main(out: Path) -> None:
    write_project(out.with_suffix(".kicad_pro"))
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    ds = board.GetDesignSettings()
    ds.m_TrackMinWidth = mm(0.15)
    ds.m_MinClearance = mm(0.15)
    ds.m_ViasMinSize = mm(0.5)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_CopperEdgeClearance = mm(0.3)
    ds.m_HoleToHoleMin = mm(0.25)
    ds.m_HoleClearance = mm(0.25)
    ds.m_MinSilkTextHeight = mm(0.8)
    ds.m_MinSilkTextThickness = mm(0.15)
    ds.m_SolderMaskExpansion = mm(0.05)

    nets: dict[str, pcbnew.NETINFO_ITEM] = {}

    def net(name: str) -> pcbnew.NETINFO_ITEM:
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n)
            nets[name] = n
        return nets[name]

    for part in PARTS:
        lib, name = part["fp"].split(":")
        libdir = LOCAL / f"{lib}.pretty" if (LOCAL / f"{lib}.pretty").exists() else FPDIR / f"{lib}.pretty"
        fp = pcbnew.FootprintLoad(str(libdir), name)
        if fp is None:
            raise SystemExit(f"footprint {part['fp']} not found")
        fp.SetReference(part["ref"])
        fp.SetValue(part["value"])
        fp.SetFPIDAsString(part["fp"])
        for key in ("MPN", "LCSC"):
            if part[key.lower()]:
                fp.SetProperty(key, part[key.lower()])
        if part["asm"] != "smt":  # empty tuning pads, test points, holes, the antenna
            fp.SetExcludedFromPosFiles(True)
            fp.SetExcludedFromBOM(True)
        x, y, rot = PLACE[part["ref"]]
        board.Add(fp)
        fp.SetPosition(pt(x, y))
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            n = part["pins"].get(pad.GetNumber())
            if n is not None:
                pad.SetNet(net(n))
        refs = fp.Reference()
        refs.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        refs.SetTextThickness(mm(0.15))
        # Silkscreen names only for the parts someone may look for: the chip, connector, regulator, crystal,
        # the tuning capacitors and damping resistors (README "Antenna tuning"), and the LED.
        refs.SetVisible(False)
        fp.Value().SetVisible(False)

    add_outline(board)
    antenna_keepouts(board)

    # --- Silkscreen ---------------------------------------------------------------------------------------
    for ref, text, dx, dy in (("U1", "U1", -4.6, -4.4), ("J1", "J1", 0, -7.6), ("U2", "U2", 0, -2.2),
                              ("Y1", "Y1", 0, 2.4)):
        p = board.FindFootprintByReference(ref).GetPosition()
        add_text(board, text, pcbnew.ToMM(p.x) - X0 + dx, pcbnew.ToMM(p.y) - Y0 + dy, 0.8)
    # Tuning parts: each C1/C2 fitted capacitor with its empty spare, and RQ (README).
    for ref, dx, dy in (("C17", 0, -1.2), ("C19", 0, 1.2), ("C21", 0, -1.8), ("C23", -1.4, 0), ("R3", -2.0, 0),
                        ("C18", 0, -1.2), ("C20", 0, 1.2), ("C22", 0, -1.8), ("C24", 1.4, 0), ("R4", 2.0, 0)):
        p = board.FindFootprintByReference(ref).GetPosition()
        add_text(board, ref, pcbnew.ToMM(p.x) - X0 + dx, pcbnew.ToMM(p.y) - Y0 + dy, 0.8,
                 angle=90 if ref in ("C23", "C24") else 0)
    # J1 pin names, left of its pins (over the antenna band, where the front has no copper)
    j1 = sorted((p for p in board.FindFootprintByReference("J1").Pads() if p.GetNumber().isdigit()),
                key=lambda p: int(p.GetNumber()))
    for pad, name in zip(j1, ("GND", "5V", "SDA", "SCL")):
        add_text(board, name, J1_LABEL_X, pcbnew.ToMM(pad.GetPosition().y) - Y0, 0.8)
    d1 = board.FindFootprintByReference("D1").GetPosition()
    add_text(board, "PWR", pcbnew.ToMM(d1.x) - X0 - 2.5, pcbnew.ToMM(d1.y) - Y0, 0.8)
    for ref, name in (("TP1", "3V3"), ("TP2", "DVDD"), ("TP3", "GND")):
        p = board.FindFootprintByReference(ref).GetPosition()
        add_text(board, name, pcbnew.ToMM(p.x) - X0, pcbnew.ToMM(p.y) - Y0 + 1.6, 0.8)
    # Back = the side that faces the user
    add_text(board, "MagicBand Reader NFC v1.0", CX, CY - 6.0, 1.2, pcbnew.B_SilkS)
    add_text(board, "PN532, I2C address 0x24", CX, CY - 3.5, 0.8, pcbnew.B_SilkS)
    add_text(board, "THIS SIDE FACES THE READER FRONT", CX, CY - 1.0, 1.0, pcbnew.B_SilkS)
    add_text(board, "github.com/Legal-Copy7045/Magic-bHAnds", CX, CY + 1.5, 0.8, pcbnew.B_SilkS)
    add_text(board, "No metal or ground plane over the loop", CX, CY + 4.0, 0.8, pcbnew.B_SilkS)

    pcbnew.SaveBoard(str(out), board)
    print(f"wrote {out} with {len(PARTS)} footprints and {len(nets)} nets")
    check(board)


def check(board: pcbnew.BOARD) -> None:
    """Every routed pad inside the free area, the PN532 the right way round."""
    bad = []
    for fp in board.GetFootprints():
        if fp.GetReference() == "ANT1" or fp.GetReference().startswith("H"):
            continue
        for pad in fp.Pads():
            if not pad.GetNetname():
                continue
            x = pcbnew.ToMM(pad.GetPosition().x) - X0 - CX
            y = pcbnew.ToMM(pad.GetPosition().y) - Y0 - CY
            if abs(x) > INNER_X or abs(y) > INNER_Y or abs(x) + abs(y) > INNER_CUT:
                bad.append(f"{fp.GetReference()}.{pad.GetNumber()}")
    if bad:
        raise SystemExit(f"pads outside the area inside the loop: {bad}")
    u1 = {p.GetNumber(): p.GetPosition() for p in board.FindFootprintByReference("U1").Pads()}
    assert u1["4"].y > u1["40"].y and u1["4"].y > u1["27"].y, "PN532 TX pins must face the feed (bottom)"


if __name__ == "__main__" and sys.argv[1] == "--classes":
    write_project(Path(sys.argv[2]).with_suffix(".kicad_pro"))
elif __name__ == "__main__":
    main(Path(sys.argv[1]))
