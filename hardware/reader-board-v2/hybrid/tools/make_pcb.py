#!/usr/bin/env python3
"""Place the MagicBand Reader board v2, hybrid, from netlist.py (KiCad 7 pcbnew API).

Writes an unrouted .kicad_pcb (footprints, nets, outline, ground pours, silkscreen) and the
.kicad_pro with the net classes the autorouter uses. build.sh then routes it with Freerouting.

Board: W x H mm (below), 2 layers, every part on the top (JLCPCB Economic PCBA is single-sided).
The ESP32-S3-DevKitC-1 lies along the bottom in two 1x22 sockets (as on the carrier: XJ1 the top
row, XJ3 the bottom row, pin 1 at the right). The board stops at the dev board's antenna end, so
the antenna (on the module, past the dev board's end) overhangs the right edge with no copper
under it at all. Along the top edge, clear of the dev board: USB-C (left edge), the 1000 uF, the
LED ring's push-in terminal (wire openings facing the top edge), the NFC and speaker sockets and
one M3 hole. Under the dev board, which sits about 11 mm up on its sockets, only low SMT parts
(the tallest are the SMA diodes, ~2.4 mm): the PD controller, fuse, TVS, buffer, ESD clamp and
amplifier. The left end, past the dev board's USB end, holds the second M3 hole.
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
W = 70.0
# Dev board sockets: 22.86 mm (0.9 in) apart. XJ1's row sits 1.3 mm (plus the dev board's half-width
# past its pins, 1.27) below the tall parts along the top edge; XJ3's pads 0.8 mm in from the bottom edge.
ROW1 = 14.3
ROW3 = ROW1 + 22.86
H = round(ROW3 + 1.6, 1)
# Both sockets' pin 1 (antenna end) at the right. Espressif's DevKitC-1 v1.1 drawing: pin 1 is 1.57 mm
# from the dev board's end, and the module's antenna starts there and sticks out 6.29 mm past it. The
# board's right edge is 1.7 mm past pin 1 (the sockets' silkscreen needs 0.3 mm to the edge), so the
# antenna overhangs it: copper (pads, and the pours 0.3 mm in from the edge) stops 1.4 mm past pin 1,
# short of the antenna's start.
PIN1_X = W - 1.7
VBUS_STUB = 2.6  # mm the VBUS pins' pad-width stubs run back from the pin row before joining (as the carrier)
USB_X = 3.19  # USB-C: as on the carrier and v2, the shell sits ~0.5 mm past the left edge
USB_Y = 6.0
FINE_NETS = ("CC1", "CC2")
CONN_Y = 4.0  # vertical JST-PH sockets, turned round: pin row near the top edge
# Speaker: its socket's pins line up with the gaps either side of XJ1 pin 6, so the amplifier's outputs
# run straight up between the dev board socket's pins (0.3 mm clear of each) into the socket.
SPK_X = PIN1_X - 5 * 2.54  # J4 centre = XJ1 pin 6: J4's pins at -/+ 1.0, the gaps at -/+ 1.27
AMP = (SPK_X, 19.6)  # U7 centre, turned 90 so its outputs (pins 9, 10) face up, towards J4
TRUNK_Y = 12.0  # the 5 V trunk on the front, between the tall parts and the dev board socket
BACK_Y = 25.0  # ...and on the back, under the dev board
RING_Y = 6.3  # push-in terminal: wire-entry face 5.7 mm above its pins, 0.6 mm in from the top edge

# ref: (x, y, rotation) relative to the board's top-left corner. 270 turns a footprint whose pins
# run down (+y) so they run left (-x).
PLACE = {
    "H1": (3.5, H - 3.5, 0), "H2": (W - 4.5, 4.5, 0),
    "XJ1": (PIN1_X, ROW1, 270), "XJ3": (PIN1_X, ROW3, 270),
    # Top edge, left to right: USB-C, 1000 uF, ring terminal, NFC, speaker
    "J1": (USB_X, USB_Y, 270),
    "C5": (18.0, 6.0, 0),
    "J3": (27.3, RING_Y, 0),
    "J2": (44.0, CONN_Y, 180),
    "J4": (SPK_X, CONN_Y, 180),
    # Left end, below the USB-C and clear of the dev board: fuse, TVS, 5 V capacitors, the 5V OK LED
    "F1": (3.5, 16.0, 90), "D2": (3.5, 22.6, 90), "C2": (1.4, 29.6, 90), "C3": (3.0, 29.6, 90),
    "D1": (5.5, 28.4, 180), "R4": (5.4, 30.3, 0),
    # PD controller and its parts, under the dev board's USB end: CC pins towards the USB-C, PG towards the LED
    "U1": (13.0, 30.5, 180), "R2": (8.2, 30.5, 0), "R1": (17.6, 30.6, 0), "C1": (17.6, 32.5, 0),
    "R3": (13.0, 33.7, 180), "R9": (13.0, 34.75, 180),
    # Under the dev board (low parts only)
    "D3": (20.5, 19.5, 180),
    "U2": (29.0, 20.5, 0), "C4": (28.2, 17.6, 180), "R7": (31.0, 24.0, 0), "R8": (26.0, 23.4, 90),
    "U3": (33.0, 21.0, 90), "R5": (40.0, 19.5, 90), "R6": (41.5, 19.5, 90),
    "U7": (AMP[0], AMP[1], 90), "R12": (AMP[0] + 0.75, AMP[1] + 3.2, 90),
    "C14": (AMP[0] + 4.6, AMP[1] - 2.4, 0), "C15": (AMP[0] + 4.0, AMP[1] - 0.25, 0), "C13": (AMP[0] + 4.6, AMP[1] + 2.0, 0),
    "C9": (64.5, 19.5, 90), "C11": (66.5, 19.5, 90),
}


def mm(v: float) -> int:
    return pcbnew.FromMM(v)


def pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(X0 + x), mm(Y0 + y))


def add_outline(board: pcbnew.BOARD, r: float = 0.5) -> None:
    """Board outline, corners rounded 0.5 mm (the sockets' pin-1 ends sit close to the right-hand corners)."""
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
        refs.SetVisible(part["ref"] == "J1")  # the rest are labelled by name
        if part["ref"] in ("J3", "XJ1", "XJ3"):  # through-hole parts: spokes, so their ground pins heat like the others
            for pad in fp.Pads():
                if pad.GetNetname() == "GND":
                    pad.SetZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)
                    if part["ref"] == "XJ3" and pad.GetNumber() == "1":  # in the board's corner: square spokes
                        pad.SetThermalSpokeAngleDegrees(45)  # would only reach inwards; diagonal ones get two
        if part["ref"] == "J1":  # its name clear of the pin row (JLCPCB clips silkscreen within 0.15 mm of pads)
            refs.SetPosition(pt(USB_X + 6.0, USB_Y + 4.0))
            refs.SetTextAngleDegrees(90)
        fp.Value().SetVisible(False)

    # USB-C VBUS: the pins are 0.5 mm apart, too tight for a 0.8 mm track, so each VBUS pin gets a
    # short pad-width stub out past the pin row, joined by a locked full-width track (as the carrier).
    usb = board.FindFootprintByReference("J1")

    def track(a, z, name, width=0.15, layer=pcbnew.F_Cu):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(a)
        t.SetEnd(z)
        t.SetWidth(mm(width))
        t.SetLayer(layer)
        t.SetNet(net(name))
        t.SetLocked(True)
        board.Add(t)

    def via(at, name, size=0.5, drill=0.3):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(at)
        v.SetWidth(mm(size))
        v.SetDrill(mm(drill))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(net(name))
        v.SetLocked(True)
        board.Add(v)

    P = {pad.GetNumber(): pad.GetPosition() for pad in usb.Pads() if pad.GetNumber()}
    dx = lambda p, d: pcbnew.VECTOR2I(p.x + mm(d), p.y)
    for n in ("A4", "B4"):
        track(P[n], dx(P[n], VBUS_STUB), "VBUS", 0.6)
    track(dx(P["A4"], VBUS_STUB), dx(P["B4"], VBUS_STUB), "VBUS", 0.8)
    # The CC pins sit between the VBUS pins, so the stubs wall them in on the front: each gets a short
    # locked track to a via and leaves on the back. (D+/D- are left open: power only.)
    for n, dy in (("A5", 0.0), ("B5", -0.45)):  # CC2 (B5) sits 0.7 mm from a VBUS stub: its via moves in
        c, name = P[n], ("CC1" if n == "A5" else "CC2")
        mid = dx(c, 0.95)
        end = pcbnew.VECTOR2I(c.x + mm(1.4), c.y + mm(dy))
        track(c, mid, name, 0.2)
        track(mid, end, name, 0.2)
        via(end, name, 0.6)

    # The amplifier's ground pins (3, 11, 15) are too narrow for the pour's spokes: a short track from each
    # to its exposed pad, and a via in the pad down to the back pour (as v2 main).
    amp = board.FindFootprintByReference("U7")
    ep = next(p.GetPosition() for p in amp.Pads() if p.GetNumber() == "17")
    for p in amp.Pads():
        if p.GetNumber() in ("3", "11", "15"):
            q = p.GetPosition()
            side = abs(q.x - ep.x) > abs(q.y - ep.y)
            track(q, pcbnew.VECTOR2I(ep.x, q.y) if side else pcbnew.VECTOR2I(q.x, ep.y), "GND", width=0.25)
    via(ep, "GND")

    at = lambda x, y: pcbnew.VECTOR2I(mm(X0 + x), mm(Y0 + y))
    xy = lambda v: (pcbnew.ToMM(v.x) - X0, pcbnew.ToMM(v.y) - Y0)
    pad = lambda ref, n: xy(next(p.GetPosition() for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber() == n))

    def path(pts, name, width, layer=pcbnew.F_Cu):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            track(at(x0, y0), at(x1, y1), name, width, layer)

    # Speaker: from the amplifier's outputs (facing up) up through the gaps either side of XJ1 pin 6 and into
    # J4's pads, 0.3 mm clear of the socket pins. The router wouldn't take them between the 0.5 mm pins.
    (p9x, p9y), (p10x, p10y) = pad("U7", "9"), pad("U7", "10")
    (j1x, j1y), (j2x, j2y) = pad("J4", "1"), pad("J4", "2")
    gp, gn = PIN1_X - 5 * 2.54 + 1.27, PIN1_X - 5 * 2.54 - 1.27  # the gaps beside pin 6
    jog = ROW1 + 1.6  # below the socket pads (0.85 mm half-size) with room for the turn
    path([(p9x, p9y), (p9x, p9y - 0.7), (gp, jog), (gp, j1y + 2.0)], "SPK_P", 0.25)
    path([(p10x, p10y), (p10x, p10y - 0.7), (gn, jog), (gn, j2y + 2.0)], "SPK_N", 0.25)

    # The speaker runs fence XJ1 pin 6 (BCLK) in on the front, so BCLK leaves it on the back, straight down
    # and across to a via beside the amplifier's pin 16.
    (b16x, b16y), (p6x, p6y) = pad("U7", "16"), pad("XJ1", "6")
    bv = b16x - 1.55
    path([(p6x, p6y), (p6x, p6y + 2.2), (bv, p6y + 2.2 + (p6x - bv)), (bv, b16y)], "I2S_BCLK", 0.25, pcbnew.B_Cu)
    via(at(bv, b16y), "I2S_BCLK")
    track(at(bv, b16y), at(b16x, b16y), "I2S_BCLK", 0.25)

    # The amplifier's 5 V: a locked full-width bus just right of its supply pins (7, 8), clear of the unused
    # pins 5 and 6, from its 22 uF (C14, above) down to its 10 uF (C13, below), with pad-width stubs into
    # pins 7 and 8 and a short run to the 100 nF (C15). The router only joins C14 to the rest of the 5 V net.
    (p7x, p7y), (p8x, p8y) = pad("U7", "7"), pad("U7", "8")
    bus = p7x + 1.16
    (c14x, c14y), (c13x, c13y), (c15x, c15y) = pad("C14", "1"), pad("C13", "1"), pad("C15", "1")
    path([(c14x, c14y), (bus, c14y), (bus, c13y), (c13x, c13y)], "+5V", 1.0)
    for x, y in ((p7x, p7y), (p8x, p8y)):
        track(at(x, y), at(bus, y), "+5V", width=0.25)
    track(at(bus, c15y), at(c15x, c15y), "+5V", width=0.56)

    # The 5 V trunk, locked, so every load is reached at full width whatever the router does (left to
    # itself it sometimes ran the rail through a small part's pad). Front: from the fuse along y = TRUNK_Y,
    # under the 1000 uF and the ring terminal, into both. Then down to the back past the left end of the
    # dev board socket (a wall of pads on both layers), along under the dev board to the Schottky (D3)
    # and the amplifier's supply bus.
    (f1x, f1y), (c5x, c5y), (j3x, j3y) = pad("F1", "2"), pad("C5", "1"), pad("J3", "1")
    (d3x, d3y) = pad("D3", "2")
    vsz, vdr = POWER_VIAS["+5V"]
    path([(f1x, f1y), (f1x + (f1y - TRUNK_Y), TRUNK_Y), (j3x, TRUNK_Y), (j3x, j3y)], "+5V", 1.0)
    path([(c5x, TRUNK_Y), (c5x, c5y)], "+5V", 1.0)
    down = PIN1_X - 21 * 2.54 - 2.35  # 0.8 mm clear of XJ1 pin 22's pad
    via(at(down, TRUNK_Y), "+5V", vsz, vdr)
    vy = c13y + 2.0  # the via below the amplifier's bus
    path([(down, TRUNK_Y), (down, BACK_Y), (bus - (BACK_Y - vy), BACK_Y), (bus, vy)], "+5V", 1.0, pcbnew.B_Cu)
    via(at(bus, vy), "+5V", vsz, vdr)
    track(at(bus, c13y), at(bus, vy), "+5V", 1.0)
    via(at(d3x, d3y + 2.5), "+5V", vsz, vdr)
    track(at(d3x, d3y), at(d3x, d3y + 2.5), "+5V", 1.0)
    track(at(d3x, d3y + 2.5), at(d3x, BACK_Y), "+5V", 1.0, pcbnew.B_Cu)

    # The ESD clamp's supply pin (reference only, no current): a locked link over the top of its unused
    # pin 6 to the LED buffer's supply pin, which the router kept missing at the 5 V net's full width. It is
    # full width up to the short neck into the clamp's pin: the router may join the rest of the 5 V net to it.
    (u3x, u3y), (u2x, u2y) = pad("U3", "5"), pad("U2", "5")
    path([(u3x, u2y - 1.15), (u2x, u2y - 1.15), (u2x, u2y)], "+5V", 1.0)
    path([(u3x, u3y), (u3x, u2y - 1.15)], "+5V", 0.4)
    # ...and the buffer's 100 nF (C4) on the same corner.
    (c4x, c4y) = pad("C4", "1")
    path([(c4x, c4y), (u2x, c4y), (u2x, u2y - 1.15)], "+5V", 0.56)

    add_outline(board)
    # No tracks or vias on the front under the USB-C socket's metal shell (it sits on the board).
    add_no_tracks(board, 0.0, USB_Y - 4.75, USB_X + 2.35, USB_Y + 4.75, "under the USB-C shell")
    add_pour(board, net("GND"), pcbnew.F_Cu)
    add_pour(board, net("GND"), pcbnew.B_Cu)

    # Labels. Front: what matters while fitting the dev board (its way round) and the 5V OK LED. Back: each
    # lead socket's pin names, each over its own pin (mirrored text, so they read the right way and line up
    # with the pins when the board is turned over).
    add_text(board, "ESP32-S3-DevKitC-1   antenna end -->", 40.0, (ROW1 + ROW3) / 2 + 4.0)
    add_text(board, "XJ1 pin 1 (3V3) this end", PIN1_X - 9.0, ROW1 + 11.0)  # a dev board fitted backwards is damaged
    add_text(board, "5V OK", 4.7, 27.0)
    for ref, title, names, y, angle in (("J3", "RING", {"1": "5V", "2": "DIN", "3": "GND"}, 2.4, 0),
                                        ("J2", "NFC", {"1": "GND", "2": "5V", "3": "SDA", "4": "SCL"}, 10.0, 90),
                                        ("J4", "SPK", {"1": "+", "2": "-"}, 9.2, 0)):
        xs = {p.GetNumber(): pcbnew.ToMM(p.GetPosition().x) - X0 for p in board.FindFootprintByReference(ref).Pads()
              if p.GetNumber() in names}
        for n, name in names.items():
            add_text(board, name, xs[n], y, 1.0, pcbnew.B_SilkS, angle)
        add_text(board, title, min(xs.values()) - 1.6 - 0.45 * len(title), y, 1.0, pcbnew.B_SilkS)
    mid = (ROW1 + ROW3) / 2
    add_text(board, "MagicBand Reader v2 hybrid 1.0", 40.0, mid - 1.0, 1.2, pcbnew.B_SilkS)
    add_text(board, "github.com/Legal-Copy7045/Magic-bHAnds", 40.0, mid + 1.5, 1.0, pcbnew.B_SilkS)
    add_text(board, "Dev board 5V via a Schottky: its USB can't power the ring or amp", 40.0, mid + 4.0, 1.0,
             pcbnew.B_SilkS)

    pcbnew.SaveBoard(str(out), board)
    print(f"wrote {out} with {len(PARTS)} footprints and {len(nets)} nets, board {W} x {H} mm")

    # Check the dev board sockets: pin 1 at the antenna end, pins running left.
    for fp in board.GetFootprints():
        if fp.GetReference() in ("XJ1", "XJ3"):
            p = {pad.GetNumber(): pcbnew.ToMM(pad.GetPosition().x) - X0 for pad in fp.Pads()}
            assert p["1"] > p["22"], f"{fp.GetReference()} is reversed"



if __name__ == "__main__" and sys.argv[1] == "--classes":
    write_project(Path(sys.argv[2]).with_suffix(".kicad_pro"))
elif __name__ == "__main__":
    main(Path(sys.argv[1]))
