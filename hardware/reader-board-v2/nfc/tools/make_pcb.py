#!/usr/bin/env python3
"""Place the MagicBand Reader NFC board from netlist.py (KiCad 7 pcbnew API).

Writes an unrouted .kicad_pcb (footprints, nets, outline, antenna keep-outs, silkscreen) and the .kicad_pro
with the net class the autorouter uses. build.sh then routes it with Freerouting.

Board: 50 x 50 mm, 2 layers, 1.6 mm, 3 mm corner radius, four M2.5 holes 3.5 mm in from each corner
(the board's diagonal is 70.7 mm, inside the LED ring's 78 mm opening).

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
W = H = 50.0
CX, CY = W / 2, H / 2  # loop centre
HOLE_IN = 3.5
# Area inside the loop that tracks may use: the band's inner edge less a margin, and the inner turn's
# chamfers (|x| + |y| <= INNER_CUT, centred coordinates).
MARGIN = 0.5
INNER = ant.band()[0] - MARGIN
INNER_CUT = (ant.CUT - (ant.inset(ant.TURNS - 1) + ant.WIDTH / 2) * 2 ** 0.5) - MARGIN * 2 ** 0.5

# ref: (x, y, rotation) from the board's top-left corner, front view.
PLACE = {
    "ANT1": (CX, CY, 0),
    "H1": (HOLE_IN, HOLE_IN, 0), "H2": (W - HOLE_IN, HOLE_IN, 0),
    "H3": (HOLE_IN, H - HOLE_IN, 0), "H4": (W - HOLE_IN, H - HOLE_IN, 0),
    # Lead connector (SMD, top entry), left of the regulator; pin 1 (GND) at the top.
    "J1": (14.0, 17.0, 270), "C1": (21.0, 16.2, 0),
    # 3.3 V regulator beside it
    "U2": (22.6, 12.4, 0), "C2": (19.9, 12.0, 90), "C3": (25.4, 12.4, 90),
    # PN532 in the middle, rotated so pins 1-10 (TX, RX) face the antenna feed at the bottom edge
    "U1": (25.5, 22.0, 90),
    "C5": (27.4, 16.9, 0),                       # PVDD
    "C7": (20.4, 19.4, 0), "R8": (20.4, 20.8, 0),  # DVDD, DVDD supply option
    "R5": (20.4, 22.4, 0),                          # RSTPD_N pull-up
    "C4": (20.4, 23.8, 0), "C6": (19.9, 25.6, 0),  # VBAT, DVDD
    "C9": (22.2, 27.6, 90), "C10": (23.7, 27.6, 90), "C8": (27.0, 27.6, 90),  # TVDD, AVDD
    # Crystal and host-interface straps on the right
    "Y1": (32.6, 23.0, 0), "C11": (35.2, 21.4, 90), "C12": (35.2, 24.6, 90),
    "R6": (30.2, 19.6, 0), "R7": (32.8, 18.6, 0),
    # Receiver divider
    "C13": (28.5, 27.6, 90), "R2": (29.9, 27.6, 90), "C14": (31.3, 27.6, 90), "R1": (32.7, 27.6, 90),
    # Matching network: TX1 side on the left (to the loop's inner end B), TX2 side on the right (outer end A)
    "L1": (21.5, 31.2, 0), "C15": (19.0, 31.2, 90), "C17": (16.6, 30.6, 0), "C19": (16.6, 32.4, 0),
    "C21": (14.0, 31.2, 90), "C23": (12.4, 31.2, 90), "R3": (18.6, 35.8, 0),
    "L2": (29.5, 31.2, 0), "C16": (32.0, 31.2, 90), "C18": (34.4, 30.6, 0), "C20": (34.4, 32.4, 0),
    "C22": (37.0, 31.2, 90), "C24": (38.6, 31.2, 90), "R4": (32.4, 35.8, 0),
    # Power LED and test points, top right
    "R9": (37.4, 17.0, 0), "D1": (37.4, 15.4, 180),
    "TP1": (29.0, 11.2, 0), "TP2": (32.0, 11.2, 0), "TP3": (35.0, 11.2, 0),
}


def mm(v: float) -> int:
    return pcbnew.FromMM(v)


def pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(X0 + x), mm(Y0 + y))


def add_outline(board: pcbnew.BOARD, r: float = 3.0) -> None:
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
    lo, hi = CX - INNER, CX + INNER
    add_keepout(board, [(0, 0), (W, 0), (W, lo), (0, lo)], "antenna band top")
    add_keepout(board, [(0, hi), (W, hi), (W, H), (0, H)], "antenna band bottom")
    add_keepout(board, [(0, lo), (lo, lo), (lo, hi), (0, hi)], "antenna band left")
    add_keepout(board, [(hi, lo), (W, lo), (W, hi), (hi, hi)], "antenna band right")
    d = 2 * INNER - INNER_CUT  # leg of each corner triangle
    for sx, sy, name in ((-1, -1, "top left"), (1, -1, "top right"), (-1, 1, "bottom left"), (1, 1, "bottom right")):
        cx, cy = CX + sx * INNER, CY + sy * INNER
        add_keepout(board, [(cx, cy), (cx - sx * d, cy), (cx, cy - sy * d)], f"antenna chamfer {name}")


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
        add_text(board, name, 7.4, pcbnew.ToMM(pad.GetPosition().y) - Y0, 0.8)
    add_text(board, "PWR", 34.9, 15.4, 0.8)
    for ref, name in (("TP1", "3V3"), ("TP2", "DVDD"), ("TP3", "GND")):
        p = board.FindFootprintByReference(ref).GetPosition()
        add_text(board, name, pcbnew.ToMM(p.x) - X0, pcbnew.ToMM(p.y) - Y0 + 1.6, 0.8)
    add_text(board, "MagicBand Reader NFC v1.0", CX, 48.8, 0.9)
    add_text(board, "PN532, I2C address 0x24", CX, 1.6, 0.8)
    # Back = the side that faces the user
    add_text(board, "MagicBand Reader NFC v1.0", CX, 20.0, 1.2, pcbnew.B_SilkS)
    add_text(board, "THIS SIDE FACES THE READER FRONT", CX, 23.0, 1.0, pcbnew.B_SilkS)
    add_text(board, "github.com/Legal-Copy7045/Magic-bHAnds", CX, 26.0, 0.8, pcbnew.B_SilkS)
    add_text(board, "No metal or ground plane over the loop", CX, 29.0, 0.8, pcbnew.B_SilkS)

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
            if max(abs(x), abs(y)) > INNER or abs(x) + abs(y) > INNER_CUT:
                bad.append(f"{fp.GetReference()}.{pad.GetNumber()}")
    if bad:
        raise SystemExit(f"pads outside the area inside the loop: {bad}")
    u1 = {p.GetNumber(): p.GetPosition() for p in board.FindFootprintByReference("U1").Pads()}
    assert u1["4"].y > u1["40"].y and u1["4"].y > u1["27"].y, "PN532 TX pins must face the feed (bottom)"


if __name__ == "__main__" and sys.argv[1] == "--classes":
    write_project(Path(sys.argv[2]).with_suffix(".kicad_pro"))
elif __name__ == "__main__":
    main(Path(sys.argv[1]))
