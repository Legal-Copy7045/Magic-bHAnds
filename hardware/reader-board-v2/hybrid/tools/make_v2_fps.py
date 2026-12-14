#!/usr/bin/env python3
"""Footprint for the hybrid board that KiCad's library doesn't have, from the maker's drawing (as v2 main).

- KF250NH-3.5-3P (Cixi Kefa, LCSC C976557): 3-way push-in terminal for the LED ring's pigtail.
  Drawing KF250NH-3.5 rev A: pitch 3.50, holes 1.40, one row; the body is 10.0 deep with the pins
  5.70 from the wire-entry face, and (poles x 3.5) + 0.6 = 11.1 wide.

Writes tools/lib/MagicbHAnds.pretty/Terminal_PushIn_KF250NH-3.5-3P.kicad_mod.
"""

from pathlib import Path

OUT = Path(__file__).parent / "lib" / "MagicbHAnds.pretty"


def line(x0, y0, x1, y1, layer, w=0.12):
    return f'  (fp_line (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {w}) (type solid)) (layer "{layer}"))\n'


def rect(x0, y0, x1, y1, layer, w=0.12):
    return (line(x0, y0, x1, y0, layer, w) + line(x1, y0, x1, y1, layer, w) +
            line(x1, y1, x0, y1, layer, w) + line(x0, y1, x0, y0, layer, w))


def text(kind, val, x, y, layer, hide=False):
    h = " hide" if hide else ""
    return (f'  (fp_text {kind} "{val}" (at {x:.2f} {y:.2f}) (layer "{layer}"){h}\n'
            f'    (effects (font (size 1 1) (thickness 0.15))))\n')


def terminal() -> str:
    n, p = 3, 3.5
    x0, x1 = -(n * p + 0.6 - (n - 1) * p) / 2, (n - 1) * p + (n * p + 0.6 - (n - 1) * p) / 2
    y0, y1 = -5.7, 4.3  # wire-entry face at -y
    s = '(footprint "Terminal_PushIn_KF250NH-3.5-3P" (version 20221018) (generator make_v2_fps)\n'
    s += '  (layer "F.Cu")\n  (descr "Kefa KF250NH-3.5-3P push-in terminal, 3.5 mm, wire entry at -y")\n'
    s += '  (attr through_hole)\n'
    s += text("reference", "REF**", (n - 1) * p / 2, y0 - 1.6, "F.SilkS")
    s += text("value", "KF250NH-3.5-3P", (n - 1) * p / 2, y1 + 1.6, "F.Fab", True)
    s += rect(x0, y0, x1, y1, "F.Fab", 0.1)
    s += rect(x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, "F.SilkS")
    s += rect(x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5, "F.CrtYd", 0.05)
    for i in range(n):
        shape = "rect" if i == 0 else "circle"
        s += (f'  (pad "{i + 1}" thru_hole {shape} (at {i * p:.2f} 0) (size 2.2 2.2) (drill 1.4) '
              f'(layers "*.Cu" "*.Mask"))\n')
    return s + ")\n"


if __name__ == "__main__":
    (OUT / "Terminal_PushIn_KF250NH-3.5-3P.kicad_mod").write_text(terminal())
    print("wrote", OUT)
