#!/usr/bin/env python3
"""Place the MagicBand Reader board, version 2, from netlist.py (KiCad 7 pcbnew API).

Writes an unrouted .kicad_pcb (footprints, nets, outline, ground pours, silkscreen) and the
.kicad_pro with the net classes the autorouter uses. build.sh then routes it with Freerouting.

Board: 46 x 46 mm, 2 layers, two M3 holes (top left, right middle). The ESP32-S3 module sits in the
top right with its antenna 0.5 mm in from the top edge (the module's own keep-out, from Espressif's
footprint, keeps copper out from under it). USB-C and the power parts are down the left; the 1000 uF
and the LED ring's push-in terminal bottom left; the NFC and speaker sockets (vertical, plug in from
above) along the bottom; the amplifier between them and the module; BOOT bottom right.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).parent))
from netlist import PARTS, POWER_NETS, POWER_VIA_DEFAULT, POWER_VIAS  # noqa: E402

FPDIR = Path("/usr/share/kicad/footprints")
LOCAL = Path(__file__).parent / "lib"
X0, Y0 = 100.0, 80.0  # board origin on the page (mm)
W, H = 46.0, 46.0
MOD = (36.0, 13.5)  # module centre: its antenna end (12.75 mm above the centre) 0.5 mm in from the top edge
VBUS_STUB = 3.4  # mm the VBUS pins' pad-width stubs run back before joining: clear of the D+ join inside them
USB_X = 3.19  # USB-C: as on the carrier, the shell sits ~0.5 mm past the left edge
USB_Y = 14.0
FINE_NETS = ("CC1", "CC2", "USB_DP", "USB_DN")
CONN_Y = H - 3.8  # vertical JST-PH sockets: pin row (their courtyards end 0.2 mm in from the bottom edge)
RING_Y = H - 6.3  # push-in terminal, turned round so the wire openings face the bottom edge

# ref: (x, y, rotation) relative to the board's top-left corner.
PLACE = {
    "H1": (3.5, 3.5, 0), "H2": (42.5, 31.0, 0),
    "U6": (MOD[0], MOD[1], 0),
    # Left: USB-C, PD controller, USB ESD, fuse, TVS, EN and the module's 3V3 decoupling
    "J1": (USB_X, USB_Y, 270),
    "U1": (15.7, 10.5, 0), "R1": (8.6, 1.5, 0), "C1": (8.6, 3.0, 0), "R2": (20.1, 12.7, 90),
    "R3": (20.4, 9.5, 90), "R9": (21.7, 9.5, 90),
    "U4": (14.2, 16.5, 0), "F1": (18.4, 17.5, 90), "D2": (23.2, 17.5, 90),
    "C2": (16.2, 22.5, 90), "C3": (14.6, 22.5, 90),
    "C9": (24.5, 9.6, 90), "C11": (23.0, 9.6, 90), "R10": (22.0, 12.3, 0), "C12": (24.5, 12.3, 0),
    # 3.3 V regulator under the power parts
    "U5": (21.65, 25.0, 0), "C8": (19.0, 30.2, 0), "C10": (23.0, 29.6, 0),
    # Bottom left: the 1000 uF, 5V OK LED, the LED ring terminal and its buffer
    "C5": (7.2, 25.0, 0), "D1": (5.0, 31.7, 180), "R4": (8.0, 31.7, 0),
    "J3": (11.05, RING_Y, 180),
    "U2": (15.7, 33.0, 0), "R7": (19.0, 33.5, 90), "R8": (15.5, 29.7, 0), "C4": (20.3, 33.5, 90),
    # Bottom: NFC socket and its ESD clamp and pull-ups; the amplifier, its parts and the speaker socket
    "U3": (23.5, 34.0, 90), "R5": (26.5, 34.5, 90), "R6": (27.6, 34.5, 90),
    "J2": (22.75, CONN_Y, 0),
    # U7 turned so its outputs face the speaker socket and its supply pins face its capacitors (left)
    "U7": (33.5, 33.0, 270), "R12": (33.5, 29.6, 0), "C15": (31.6, 30.0, 0), "C13": (29.4, 31.0, 90), "C14": (29.4, 34.6, 90),
    "J4": (34.5, CONN_Y, 0),
    # Bottom right: BOOT and its pull-up
    "SW2": (42.4, 41.4, 90), "R11": (38.4, 28.5, 90),
}


def mm(v: float) -> int:
    return pcbnew.FromMM(v)


def pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(X0 + x), mm(Y0 + y))


def add_outline(board: pcbnew.BOARD, r: float = 1.5) -> None:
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


def rect_outline(zone: pcbnew.ZONE, x0, y0, x1, y1) -> None:
    o = zone.Outline()
    o.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        o.Append(mm(X0 + x), mm(Y0 + y))


def add_pour(board: pcbnew.BOARD, net: pcbnew.NETINFO_ITEM, layer: int) -> None:
    zone = pcbnew.ZONE(board)
    zone.SetLayer(layer)
    zone.SetNet(net)
    rect_outline(zone, 0, 0, W, H)
    zone.SetLocalClearance(mm(0.3))
    zone.SetMinThickness(mm(0.25))
    zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)  # everything is machine-soldered (J3's ground pin: thermal, below)
    zone.SetThermalReliefGap(mm(0.3))
    zone.SetThermalReliefSpokeWidth(mm(0.5))
    zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    zone.SetIsFilled(False)
    board.Add(zone)


def add_keepout(board: pcbnew.BOARD, x0, y0, x1, y1) -> None:
    """No copper, tracks or vias on either layer: under the ESP32's antenna."""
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
    rect_outline(zone, x0, y0, x1, y1)
    zone.SetZoneName("antenna keep-out")
    board.Add(zone)


def add_no_tracks(board: pcbnew.BOARD, x0, y0, x1, y1, name: str) -> None:
    """Front layer: no tracks or vias (pads stay, and the ground pour still fills it)."""
    zone = pcbnew.ZONE(board)
    zone.SetIsRuleArea(True)
    zone.SetDoNotAllowCopperPour(False)
    zone.SetDoNotAllowTracks(True)
    zone.SetDoNotAllowVias(True)
    zone.SetDoNotAllowPads(False)
    zone.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    zone.SetLayerSet(ls)
    rect_outline(zone, x0, y0, x1, y1)
    zone.SetZoneName(name)
    board.Add(zone)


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


def write_project(path: Path) -> None:
    """Net classes for the autorouter: wide 5 V and ground, normal signals."""
    classes = [dict(name="Default", clearance=0.2, track_width=0.25, via_diameter=0.6, via_drill=0.3)]
    patterns = []
    for net, width in POWER_NETS.items():
        name = "P_" + net.replace("+", "").replace("_", "")
        # 0.2 mm here (the router is given 0.25): the USB-C socket's own VBUS and GND pads are 0.2 mm apart
        via, drill = POWER_VIAS.get(net, POWER_VIA_DEFAULT)
        classes.append(dict(name=name, clearance=0.2, track_width=width, via_diameter=via, via_drill=drill))
        patterns.append(dict(netclass=name, pattern=net))
    # USB-C's CC and USB data pins sit at 0.5 mm pitch: their pre-drawn fan-out (below) uses 0.15 mm
    # track and space, well inside JLCPCB's 0.1 mm standard.
    classes.append(dict(name="FINE", clearance=0.15, track_width=0.15, via_diameter=0.5, via_drill=0.3))
    for n in FINE_NETS:
        patterns.append(dict(netclass="FINE", pattern=n))
    for c in classes:
        c.update(bus_width=12, diff_pair_gap=0.25, diff_pair_via_gap=0.25, diff_pair_width=0.2, line_style=0,
                 microvia_diameter=0.3, microvia_drill=0.1, pcb_color="rgba(0, 0, 0, 0.000)",
                 schematic_color="rgba(0, 0, 0, 0.000)", wire_width=6)
    proj = {
        "board": {"design_settings": {"defaults": {}, "rules": {
            "min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.5, "min_through_hole_diameter": 0.3,
            "min_copper_edge_clearance": 0.3, "min_hole_to_hole": 0.25, "min_hole_clearance": 0.25,
            # JLCPCB: silkscreen under 1.0 mm high or 0.15 mm stroke may not be legible
            "min_text_height": 1.0, "min_text_thickness": 0.15}}},
        "meta": {"filename": path.name, "version": 1},
        "net_settings": {"classes": classes, "meta": {"version": 3}, "net_colors": None,
                         "netclass_assignments": None, "netclass_patterns": patterns},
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
    ds.m_MinSilkTextHeight = mm(1.0)  # JLCPCB: smaller silkscreen text may not be legible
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
        if part["asm"] == "none":
            fp.SetExcludedFromPosFiles(True)
            fp.SetExcludedFromBOM(part["asm"] == "none")
        x, y, rot = PLACE[part["ref"]]
        board.Add(fp)
        fp.SetPosition(pt(x, y))
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            num = pad.GetNumber()
            n = part["pins"].get(num)
            if n is None and num in ("MP", "") and part["ref"] == "J1":
                n = "GND"  # USB-C shell pegs
            if n is not None:
                pad.SetNet(net(n))
        refs = fp.Reference()
        refs.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
        refs.SetTextThickness(mm(0.15))
        refs.SetVisible(part["ref"] in ("J1", "U1"))  # the rest are labelled by name
        if part["ref"] == "J3":  # the one through-hole part: spokes, so its ground pin heats like the others
            for pad in fp.Pads():
                if pad.GetNetname() == "GND":
                    pad.SetZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        if part["ref"] == "J1":  # its name clear of the pin row (JLCPCB clips silkscreen within 0.15 mm of pads)
            refs.SetPosition(pt(USB_X + 2.2, USB_Y + 6.6))
        fp.Value().SetVisible(False)

    # USB-C VBUS: the pins are 0.5 mm apart, too tight for a 0.8 mm track, so each
    # VBUS pin gets a short pad-width stub out past the pin row. They're locked, so
    # Freerouting keeps them and joins them with full-width VBUS track.
    usb = board.FindFootprintByReference("J1")
    for pad in usb.Pads():
        if pad.GetNetname() == "VBUS" and pad.GetNumber() in ("A4", "B4"):
            c = pad.GetPosition()
            for x0, x1, w in ((0.0, 2.0, 0.6), (2.0, VBUS_STUB, 0.8)):  # pad width past the CC vias, then full
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(c.x + mm(x0), c.y))
                t.SetEnd(pcbnew.VECTOR2I(c.x + mm(x1), c.y))
                t.SetWidth(mm(w))
                t.SetLayer(pcbnew.F_Cu)
                t.SetNet(net("VBUS"))
                t.SetLocked(True)
                board.Add(t)
    # ...and a locked full-width track joins the two stubs behind the pin row. The CC pins sit
    # between the VBUS pins, so that walls them in on the front: each gets a short locked track
    # to a via, and leaves on the back. Without this the router took a CC line forwards, under
    # the socket's grounded metal shell, where a scratch in the solder mask would short it.
    ends = sorted(pad.GetPosition().y for pad in usb.Pads() if pad.GetNumber() in ("A4", "B4"))
    px = next(pad.GetPosition().x for pad in usb.Pads() if pad.GetNumber() == "A4")
    join = pcbnew.PCB_TRACK(board)
    join.SetStart(pcbnew.VECTOR2I(px + mm(VBUS_STUB), ends[0]))
    join.SetEnd(pcbnew.VECTOR2I(px + mm(VBUS_STUB), ends[1]))
    join.SetWidth(mm(0.8))
    join.SetLayer(pcbnew.F_Cu)
    join.SetNet(net("VBUS"))
    join.SetLocked(True)
    board.Add(join)
    def track(a, z, name, width=0.15, layer=pcbnew.F_Cu):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(a)
        t.SetEnd(z)
        t.SetWidth(mm(width))
        t.SetLayer(layer)
        t.SetNet(net(name))
        t.SetLocked(True)
        board.Add(t)

    def via(at, name, size=0.5):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(at)
        v.SetWidth(mm(size))
        v.SetDrill(mm(0.3))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(net(name))
        v.SetLocked(True)
        board.Add(v)

    # USB-C fan-out, locked so Freerouting keeps it. Down the pin row: CC1 (A5), D- (B7), D+ (A6), D- (A7),
    # D+ (B6), -, CC2 (B5). The two D- pins dive to the back straight behind their pads and join there; the
    # two D+ pins run back between those vias and join on the front behind them; the CC pins leave on the
    # back through vias clear of both (CC1 a little up, CC2 a little down, away from the VBUS stubs).
    P = {pad.GetNumber(): pad.GetPosition() for pad in usb.Pads() if pad.GetNumber()}
    dx = lambda p, d: pcbnew.VECTOR2I(p.x + mm(d), p.y)
    for n in ("B7", "A7"):  # D-
        track(P[n], dx(P[n], 1.315), "USB_DN")
        via(dx(P[n], 1.315), "USB_DN")
    track(dx(P["B7"], 1.315), dx(P["A7"], 1.315), "USB_DN", layer=pcbnew.B_Cu)
    for n in ("A6", "B6"):  # D+
        track(P[n], dx(P[n], 2.065), "USB_DP")
    track(dx(P["A6"], 2.065), dx(P["B6"], 2.065), "USB_DP")
    # The VBUS stubs and their join wall the pins in on the front, so D+ leaves on the back too.
    via(pcbnew.VECTOR2I(P["A6"].x + mm(2.065), (P["A6"].y + P["B6"].y) // 2), "USB_DP")
    for n, dy in (("A5", -0.45), ("B5", -0.45)):  # CC1 up, CC2 up (the VBUS stub sits just below it)
        c, name = P[n], ("CC1" if n == "A5" else "CC2")
        mid = dx(c, 0.95)
        end = pcbnew.VECTOR2I(c.x + mm(1.4), c.y + mm(dy))
        track(c, mid, name)
        track(mid, end, name)
        via(end, name)

    # The amplifier's ground pins (3, 11, 15) are too narrow for the pour's spokes: a short track from each
    # to its exposed pad, and a via in the pad down to the back pour. The module's exposed pad gets a 3 x 3
    # grid of vias (0.3 mm, JLCPCB's standard) in place of the 0.2 mm ones the footprint came with.
    amp = board.FindFootprintByReference("U7")
    ep = next(p.GetPosition() for p in amp.Pads() if p.GetNumber() == "17")
    for p in amp.Pads():
        if p.GetNumber() in ("3", "11", "15"):  # straight in, along the pin, onto the pad
            q = p.GetPosition()
            side = abs(q.x - ep.x) > abs(q.y - ep.y)
            track(q, pcbnew.VECTOR2I(ep.x, q.y) if side else pcbnew.VECTOR2I(q.x, ep.y), "GND", width=0.25)
    via(ep, "GND")
    # Speaker: short locked runs from the amplifier's outputs (facing down) into the socket's pads. The
    # router wouldn't take them between the amplifier's 0.5 mm pins; drawn here they clear by 0.25 mm.
    J4 = {p.GetNumber(): p.GetPosition() for p in board.FindFootprintByReference("J4").Pads()}
    A = {p.GetNumber(): p.GetPosition() for p in amp.Pads()}
    at = lambda x, y: pcbnew.VECTOR2I(mm(X0 + x), mm(Y0 + y))
    xy = lambda v: (pcbnew.ToMM(v.x) - X0, pcbnew.ToMM(v.y) - Y0)
    (p9x, p9y), (p10x, p10y), (j1x, j1y), (j2x, j2y) = xy(A["9"]), xy(A["10"]), xy(J4["1"]), xy(J4["2"])
    top = j1y - 1.5  # just inside the socket pads' upper ends
    for pts, name in (([(p9x, p9y), (p9x, p9y + 2.06), (j1x, p9y + 2.06 + (j1x - p9x)), (j1x, top)], "SPK_P"),
                      ([(p10x, p10y), (p10x, p10y + 1.16), (j2x, p10y + 1.16), (j2x, top)], "SPK_N")):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            track(at(x0, y0), at(x1, y1), name, width=0.25)

    # The amplifier's 5 V: a locked full-width bus from its 22 uF (C14) up past its supply pins to its
    # 10 uF (C13), with short pad-width stubs into pins 7 and 8 and a short run to the 100 nF (C15). The
    # router only joins C14 to the rest of the 5 V net.
    pad = lambda ref, n: xy(next(p.GetPosition() for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber() == n))
    (c14x, c14y), (c13x, c13y), (c15x, c15y) = pad("C14", "1"), pad("C13", "1"), pad("C15", "1")
    (p7x, p7y), (p8x, p8y) = xy(A["7"]), xy(A["8"])
    bus = p7x - 1.16  # 0.25 mm clear of the unused pins 5 and 6 above pin 7
    for (x0, y0), (x1, y1) in (((c14x, c14y), (bus, c14y)), ((bus, c14y), (bus, c13y)), ((bus, c13y), (c13x, c13y))):
        track(at(x0, y0), at(x1, y1), "+5V", width=1.0)
    for x, y in ((p7x, p7y), (p8x, p8y)):
        track(at(x, y), at(bus, y), "+5V", width=0.25)
    track(at(bus, c13y), at(c15x, c15y), "+5V", width=0.56)

    # The ESD clamps' supply pins (reference only, no current): short locked links to the nearest 5 V pad,
    # which the router kept missing. U4 (USB) to the fuse's output; U3 (leads) to the LED buffer's supply pin.
    (u4x, u4y), (f1x, f1y) = pad("U4", "5"), pad("F1", "2")
    for (x0, y0), (x1, y1) in (((u4x, u4y), (u4x + 1.3, u4y)), ((u4x + 1.3, u4y), (f1x - 0.6, f1y + 0.3))):
        track(at(x0, y0), at(x1, y1), "+5V", width=0.6)
    (u3x, u3y), (u2x, u2y) = pad("U3", "5"), pad("U2", "5")
    for (x0, y0), (x1, y1) in (((u3x, u3y), (u3x, 31.5)), ((u3x, 31.5), (u2x, 31.5)), ((u2x, 31.5), (u2x, u2y))):
        track(at(x0, y0), at(x1, y1), "+5V", width=0.4)

    mod = board.FindFootprintByReference("U6")
    mep = max((p for p in mod.Pads() if p.GetNumber() == "41"), key=lambda p: p.GetSize().x).GetPosition()
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            via(pcbnew.VECTOR2I(mep.x + mm(1.1 * i), mep.y + mm(1.1 * j)), "GND", 0.6)
    add_outline(board)
    # The module's own footprint carries Espressif's antenna keep-out (no copper under or around it).
    # No tracks or vias on the front under the USB-C socket's metal shell (it sits on the board).
    add_no_tracks(board, 0.0, USB_Y - 4.75, USB_X + 2.35, USB_Y + 4.75, "under the USB-C shell")
    add_pour(board, net("GND"), pcbnew.F_Cu)
    add_pour(board, net("GND"), pcbnew.B_Cu)

    # Labels. The front is packed: there it names only BOOT and USB-C; the lead sockets' pin orders
    # .
    add_text(board, "BOOT", 42.4, 36.6)
    add_text(board, "USB-C", 4.5, 7.6)
    add_text(board, "RING: GND DIN 5V", 7.55, RING_Y + 2.6, 1.0, pcbnew.B_SilkS)
    add_text(board, "NFC: GND 5V SDA SCL", 22.75, CONN_Y - 2.0, 1.0, pcbnew.B_SilkS)
    add_text(board, "SPK: + -", 34.5, CONN_Y + 1.4, 1.0, pcbnew.B_SilkS)
    add_text(board, "MagicBand Reader v2.0", 33.0, 24.0, 1.2, pcbnew.B_SilkS)

    pcbnew.SaveBoard(str(out), board)
    print(f"wrote {out} with {len(PARTS)} footprints and {len(nets)} nets")



if __name__ == "__main__" and sys.argv[1] == "--classes":
    write_project(Path(sys.argv[2]).with_suffix(".kicad_pro"))
elif __name__ == "__main__":
    main(Path(sys.argv[1]))
