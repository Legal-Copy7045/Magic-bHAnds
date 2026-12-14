#!/usr/bin/env python3
"""Write the NFC loop antenna footprint (tools/lib/MagicbHAnds.pretty/NFC_Loop_*.kicad_mod) and print its
estimated inductance.

The loop is drawn, not routed: a 4-turn octagonal spiral (a square with chamfered corners, so the mounting
holes in the board corners stay clear of it) on the back copper (B.Cu, the side that faces the user), with a
centre tap after two turns, the way the Elechouse PN532 V3 module and NXP's reference designs feed a
symmetric antenna (TX1 -> one end, TX2 -> the other, centre tap to ground).

Feed point: the middle of the bottom edge. Each turn stops 2.5 mm either side of the centre line and a short
diagonal jog steps it one pitch inwards, so the terminals are:
  pad 1  outer end (A)        a via on the outer turn, then a 0.8 mm strip on the front (component side)
                              that crosses over the turns to the terminal inside the loop
  pad 2  centre tap (CT)      a via on the jog between turns 2 and 3, then a front strip in, as pad 1
  pad 3  inner end (B)        a short back-copper stub in from the inner turn to a via
All three terminals end on the same line inside the loop (TERM_Y), 2.5 mm apart.

The copper of the spiral is footprint graphics joining pads 1, 2 and 3, so the footprint is a KiCad net tie
(net_tie_pad_groups "1,2,3"): DRC allows those three nets to touch through it. make_pcb.py adds keep-out
areas over the band so nothing else is routed across it.

Inductance: the target is what the Elechouse V3 / NXP matching values (L0 560 nH, C0 220 pF, C1 22 pF,
C2 200 pF) resonate with at 13.56 MHz: about 1.2 uH (tools/rf_match.py). Two estimates are printed:
Mohan's current-sheet formula for a square spiral and a segment-by-segment Neumann sum (partial self and
mutual inductances of the drawn centre-lines). Both are estimates (+-10 %); the tuning pads on the board
take up the difference (README, "Antenna tuning").

Run once (build.sh does); the footprint is committed.
"""

from __future__ import annotations

import math
from pathlib import Path

# --- Geometry (mm). Footprint origin = loop centre = board centre. -------------------------------------
OUTER = 44.0  # outer edge of the outer turn, square (sets L: see the estimate this prints)
CHAMFER = 8.0  # corner chamfer leg on the outer edge
TURNS = 4
WIDTH = 1.0  # track width
GAP = 0.6  # gap between turns
PITCH = WIDTH + GAP
FEED_HALF = 2.5  # each turn stops this far either side of the centre line (bottom edge)
TERM_Y = 13.5  # terminals inside the loop (y down, so +14.5 = 14.5 mm below the centre)
VIA = (0.8, 0.4)  # pad, drill of the vias in the antenna
STRIP = 0.8  # width of the front-side strips to the terminals
NAME = "NFC_Loop_4T_44x44mm"
OUT = Path(__file__).parent / "lib" / "MagicbHAnds.pretty" / f"{NAME}.kicad_mod"

HALF = OUTER / 2
CUT = 2 * HALF - CHAMFER  # |x| + |y| on the outer edge's chamfer line


def inset(k: int) -> float:
    """Distance from the outer edge in to turn k's centre line."""
    return WIDTH / 2 + k * PITCH


def side(k: int) -> float:
    return HALF - inset(k)


def corner(k: int) -> float:
    """Where turn k's chamfer meets its straight sides (the other coordinate is side(k))."""
    t = inset(k)
    return CUT - t * math.sqrt(2) - side(k)


def spiral() -> list[tuple[float, float]]:
    """Centre-line of the whole spiral, from pad 1 (outer end) to the inner end."""
    a = FEED_HALF
    pts: list[tuple[float, float]] = []
    for k in range(TURNS):
        s, e = side(k), corner(k)
        pts += [(a, s), (e, s), (s, e), (s, -e), (e, -s), (-e, -s), (-s, -e), (-s, e), (-e, s), (-a, s)]
    return pts


def terminals() -> dict[str, tuple[float, float]]:
    s = [side(k) for k in range(TURNS)]
    half = TURNS // 2
    return {"A": (FEED_HALF, s[0]), "CT": (0.0, (s[half - 1] + s[half]) / 2), "B": (-FEED_HALF, s[-1])}


def band() -> tuple[float, float]:
    """Inner and outer edges of the copper band, as distances from the board centre on the straight sides."""
    return side(TURNS - 1) - WIDTH / 2, HALF


# --- Inductance estimates -------------------------------------------------------------------------------
MU0 = 4e-7 * math.pi


def mohan() -> float:
    d_out = OUTER
    d_in = OUTER - 2 * (TURNS * WIDTH + (TURNS - 1) * GAP)
    d_avg, rho = (d_out + d_in) / 2, (d_out - d_in) / (d_out + d_in)
    return MU0 * TURNS**2 * d_avg * 1e-3 * 1.27 / 2 * (math.log(2.07 / rho) + 0.18 * rho + 0.13 * rho**2)


def neumann(pts: list[tuple[float, float]], n: int = 24) -> float:
    """Sum of partial inductances of straight segments: self (flat bar formula) + mutual (Neumann
    integral by Gauss-Legendre quadrature between centre-lines; segments that share an end use a
    centre-line offset of half the track width to stay off the singularity)."""
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1) if pts[i] != pts[i + 1]]
    xs, ws = gauss(n)
    total = 0.0
    tw = WIDTH * 1e-3
    thick = 35e-6
    for i, (p, q) in enumerate(segs):
        li = math.dist(p, q) * 1e-3
        total += MU0 * li / (2 * math.pi) * (math.log(2 * li / (tw + thick)) + 0.5 + 0.2235 * (tw + thick) / li)
        for j in range(i + 1, len(segs)):
            total += 2 * mutual((p, q), segs[j], xs, ws)
    return total


def gauss(n: int):
    # Legendre roots by Newton's method
    xs, ws = [], []
    for i in range(1, n + 1):
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-14:
                break
        xs.append(x)
        ws.append(2 / ((1 - x * x) * dp * dp))
    return xs, ws


def mutual(s1, s2, xs, ws) -> float:
    (a, b), (c, d) = s1, s2
    u = ((b[0] - a[0]) * 1e-3, (b[1] - a[1]) * 1e-3)
    v = ((d[0] - c[0]) * 1e-3, (d[1] - c[1]) * 1e-3)
    dot = u[0] * v[0] + u[1] * v[1]
    if abs(dot) < 1e-18:
        return 0.0  # perpendicular segments: no mutual inductance
    floor = (WIDTH * 1e-3) / 2  # geometric-mean-distance floor for touching segments
    acc = 0.0
    for xi, wi in zip(xs, ws):
        ti = (xi + 1) / 2
        p = (a[0] * 1e-3 + u[0] * ti, a[1] * 1e-3 + u[1] * ti)
        for xj, wj in zip(xs, ws):
            tj = (xj + 1) / 2
            q = (c[0] * 1e-3 + v[0] * tj, c[1] * 1e-3 + v[1] * tj)
            r = max(math.hypot(p[0] - q[0], p[1] - q[1]), floor)
            acc += wi * wj / r
    return MU0 / (4 * math.pi) * dot * acc / 4


# --- Footprint -----------------------------------------------------------------------------------------
def f(v: float) -> str:
    return f"{v:.4f}".rstrip("0").rstrip(".")


def write() -> None:
    pts = spiral()
    term = terminals()
    lines = []
    a_end = pts[-1]
    for p, q in zip(pts, pts[1:]):
        lines.append(f'  (fp_line (start {f(p[0])} {f(p[1])}) (end {f(q[0])} {f(q[1])}) '
                     f'(stroke (width {f(WIDTH)}) (type solid)) (layer "B.Cu"))')
    # inner end: back-copper stub in to pad 3's via
    lines.append(f'  (fp_line (start {f(a_end[0])} {f(a_end[1])}) (end {f(a_end[0])} {f(TERM_Y)}) '
                 f'(stroke (width {f(WIDTH)}) (type solid)) (layer "B.Cu"))')
    pad, drill = VIA
    pads = []
    for num, (x, y) in (("1", term["A"]), ("2", term["CT"]), ("3", (term["B"][0], TERM_Y))):
        pads.append(f'  (pad "{num}" thru_hole circle (at {f(x)} {f(y)}) (size {f(pad)} {f(pad)}) (drill {f(drill)}) '
                    f'(layers "*.Cu") (zone_connect 0))')
    for num, key in (("1", "A"), ("2", "CT")):
        x, y = term[key]
        length = y - TERM_Y + STRIP
        pads.append(f'  (pad "{num}" smd rect (at {f(x)} {f((y + TERM_Y) / 2)}) (size {f(STRIP)} {f(length)}) '
                    f'(layers "F.Cu"))')
        # the terminal the routing lands on, clear of the keep-out over the band
        pads.append(f'  (pad "{num}" smd rect (at {f(x)} {f(TERM_Y)}) (size 1 1) (layers "F.Cu" "F.Mask"))')
    lo, hi = band()
    # silkscreen on the user side (back): the outline of the band's outside, and the feed pins
    silk = [f'  (fp_text reference "ANT1" (at 0 {f(-hi + 4.5)}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
            f'  (fp_text value "{NAME}" (at 0 {f(-hi + 6.5)}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    crt = [f'  (fp_rect (start {f(-hi)} {f(-hi)}) (end {f(hi)} {f(hi)}) (stroke (width 0.05) (type default)) '
           f'(fill none) (layer "F.Fab"))']
    text = "\n".join([
        f'(footprint "{NAME}" (version 20221018) (generator make_antenna_fp)',
        '  (layer "F.Cu")',
        f'  (descr "PN532 13.56 MHz loop antenna: {TURNS} turns, {f(OUTER)} mm square outside, chamfered corners, '
        f'{f(WIDTH)} mm track, {f(GAP)} mm gap, on B.Cu; centre tap after {TURNS // 2} turns. Generated by '
        f'tools/make_antenna_fp.py")',
        '  (tags "NFC antenna loop PN532 13.56MHz")',
        '  (attr exclude_from_pos_files exclude_from_bom allow_soldermask_bridges)',
        '  (net_tie_pad_groups "1,2,3")',
        *silk, *crt, *lines, *pads, ")"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    write()
    pts = spiral()
    length = sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))
    print(f"{TURNS} turns, {OUTER} mm outside, inner opening {2 * band()[0]:.1f} mm, track length {length:.0f} mm")
    print(f"L (Mohan square spiral)   = {mohan() * 1e6:.3f} uH")
    print(f"L (Neumann segment sum)   = {neumann(pts) * 1e6:.3f} uH")
    r_dc = 1.72e-8 * length * 1e-3 / (WIDTH * 1e-3 * 35e-6)
    skin = math.sqrt(1.72e-8 / (math.pi * 13.56e6 * MU0))
    r_ac = 1.72e-8 * length * 1e-3 / (2 * (WIDTH * 1e-3) * skin)  # both faces, rough
    print(f"R dc = {r_dc:.2f} ohm, R at 13.56 MHz ~ {max(r_ac, r_dc):.2f} ohm (skin depth {skin * 1e6:.0f} um)")
