#!/usr/bin/env python3
"""The PN532 antenna matching network, calculated: what the TX pins see at 13.56 MHz.

The board copies the Elechouse PN532 V3 module's front end (its published schematic, 2013-11-05), which is
NXP's application circuit (PN532/C1 data sheet rev 3.6, Fig 51) with values filled in:

    TX1 -- L0 560nH --+-- C1 22pF --+-- RQ --- antenna end A
                      |             |
                   C0 220pF      C2 200pF        antenna centre tap -- GND
                      |             |
                     GND           GND           (TX2 the same, to antenna end B)

The network is symmetric, so with the centre tap grounded each half sees half the antenna. Differential
impedance at TX1-TX2: Z = 2 * (j w L0 + (C0 || (C1 + (C2 || (RQ + Zant/2))))).

Usage:
  rf_match.py                       table of Z against antenna inductance for the fitted values
  rf_match.py --L 1.27 [--R 0.3]    for a measured antenna (uH, ohm): Z with the fitted values, and the
                                    fitted + spare capacitor combinations (E12/E24 0603 C0G, stocked
                                    at LCSC) that bring it back nearest the target
"""

from __future__ import annotations

import argparse
import itertools
import math

F = 13.56e6
W = 2 * math.pi * F
FITTED = dict(L0=560e-9, C0=220e-12, C1=22e-12, C2=200e-12, RQ=1.0)
TARGET = 40.0  # ohm, differential, real; NXP quote PN532 TX currents for a ~50 ohm match. 25-60 is fine.
CP = 3e-12  # antenna self-capacitance (turn to turn), estimate
# 0603 C0G 50 V values stocked at LCSC (README "Antenna tuning" lists the part numbers); 0 = pad left empty.
C1_SPARES = [0, 2.2e-12, 3.3e-12, 4.7e-12, 10e-12]          # beside C17/C18 (22 pF)
C2_MAIN = [200e-12, 150e-12, 220e-12]                        # C21/C22: as fitted, or swapped
C2_SPARES = [0, 10e-12, 22e-12, 33e-12, 47e-12, 56e-12, 100e-12]  # beside C21/C22


def par(a: complex, b: complex) -> complex:
    return a * b / (a + b)


def zc(c: float) -> complex:
    return 1 / (1j * W * c)


def z_diff(L: float, R: float = 0.3, L0=FITTED["L0"], C0=FITTED["C0"], C1=FITTED["C1"], C2=FITTED["C2"],
           RQ=FITTED["RQ"], Cp=CP) -> complex:
    zant = par(1j * W * L + R, zc(Cp))
    zb = par(zant / 2 + RQ, zc(C2))
    za = par(zb + zc(C1), zc(C0))
    return 2 * (za + 1j * W * L0)


def fmt(z: complex) -> str:
    return f"{z.real:6.1f} {z.imag:+6.1f}j ohm"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--L", type=float, help="measured antenna inductance, uH (pad 1 to pad 3)")
    ap.add_argument("--R", type=float, default=0.3, help="antenna series resistance, ohm (default 0.3)")
    args = ap.parse_args()
    if args.L is None:
        print("Fitted: L0 560 nH, C0 220 pF, C1 22 pF, C2 200 pF, RQ 1 ohm (Cp 3 pF assumed)")
        print("antenna L   Z at TX1-TX2")
        for i in range(-8, 9):
            L = (1.21 + 0.02 * i) * 1e-6
            print(f"  {L * 1e6:.2f} uH  {fmt(z_diff(L, args.R))}")
        print("Resonance (largest real part) sits near 1.21 uH; tools/make_antenna_fp.py estimates the V3 loop"
              " at ~1.37 uH (1.42 by Mohan's formula).")
        return
    L, R = args.L * 1e-6, args.R
    print(f"antenna {args.L} uH, {R} ohm: fitted values give {fmt(z_diff(L, R))}")
    best = []
    for s1, s2 in itertools.product(C1_SPARES, C2_SPARES):
        for c2_main in C2_MAIN:
            c1, c2 = FITTED["C1"] + s1, c2_main + s2
            z = z_diff(L, R, C1=c1, C2=c2)
            best.append((abs(z - TARGET), z, c1, c2, s1, s2, c2_main))
    best.sort(key=lambda b: b[0])
    print(f"nearest {TARGET:.0f} ohm (C1 = 22 pF fitted + spare; C2 = fitted value + spare), both sides the same:")
    seen = set()
    for _, z, c1, c2, s1, s2, c2m in best:
        key = (round(c1 * 1e13), round(c2 * 1e13))
        if key in seen:
            continue
        seen.add(key)
        print(f"  C1 {c1 * 1e12:5.1f} pF (spare {s1 * 1e12:4.1f}), C2 {c2 * 1e12:5.1f} pF "
              f"(fitted {c2m * 1e12:.0f} + spare {s2 * 1e12:.0f}):  {fmt(z)}")
        if len(seen) == 6:
            break


if __name__ == "__main__":
    main()
