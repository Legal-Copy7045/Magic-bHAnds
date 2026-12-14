#!/usr/bin/env python3
"""Footprints for the version 2 board that KiCad's library doesn't have, from the makers' drawings.

- KF250NH-3.5-3P (Cixi Kefa, LCSC C976557): 3-way push-in terminal for the LED ring's pigtail.
  Drawing KF250NH-3.5 rev A: pitch 3.50, holes 1.40, one row; the body is 10.0 deep with the pins
  5.70 from the wire-entry face, and (poles x 3.5) + 0.6 = 11.1 wide.
- TS-1187A (XKB, LCSC C318884): 5.1 x 5.1 mm SMD tact switch (BOOT and RESET).
  Drawing TS-1187A-X-X-X: pads at x +-3.0 (5.0 to 7.0 apart), y +-1.875 (3.0 to 4.5 apart).
  A and B are joined inside, and so are C and D: pads 1/1 and 2/2, so the 2-pin symbol fits.

- ESP32-S3-WROOM-1_NoVias: KiCad's ESP32-S3-WROOM-1 without the 0.2 mm thermal vias in its exposed
  pad (JLCPCB's standard minimum drill is 0.3 mm); the routing adds 0.3 mm ground vias instead.

Writes tools/lib/MagicbHAnds.pretty/{Terminal_PushIn_KF250NH-3.5-3P,SW_TS-1187A,ESP32-S3-WROOM-1_NoVias}.kicad_mod.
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


def switch() -> str:
    s = '(footprint "SW_TS-1187A" (version 20221018) (generator make_v2_fps)\n'
    s += '  (layer "F.Cu")\n  (descr "XKB TS-1187A 5.1x5.1 mm SMD tact switch; A-B and C-D joined")\n  (attr smd)\n'
    s += text("reference", "REF**", 0, -3.6, "F.SilkS")
    s += text("value", "TS-1187A", 0, 3.6, "F.Fab", True)
    s += rect(-2.55, -2.55, 2.55, 2.55, "F.Fab", 0.1)
    s += line(-2.0, -2.67, 2.0, -2.67, "F.SilkS") + line(-2.0, 2.67, 2.0, 2.67, "F.SilkS")
    s += rect(-3.75, -2.9, 3.75, 2.9, "F.CrtYd", 0.05)
    for num, (x, y) in (("1", (-3.0, -1.875)), ("1", (3.0, -1.875)), ("2", (-3.0, 1.875)), ("2", (3.0, 1.875))):
        s += f'  (pad "{num}" smd rect (at {x} {y}) (size 1.0 0.75) (layers "F.Cu" "F.Paste" "F.Mask"))\n'
    return s + ")\n"


if __name__ == "__main__":
    (OUT / "Terminal_PushIn_KF250NH-3.5-3P.kicad_mod").write_text(terminal())
    (OUT / "SW_TS-1187A.kicad_mod").write_text(switch())
    src = Path("/usr/share/kicad/footprints/RF_Module.pretty/ESP32-S3-WROOM-1.kicad_mod").read_text()
    out, i = [], 0
    while True:  # drop every (pad ... thru_hole ...) s-expression
        j = src.find("(pad ", i)
        if j < 0:
            out.append(src[i:])
            break
        depth, k = 0, j
        while True:
            depth += {"(": 1, ")": -1}.get(src[k], 0)
            k += 1
            if depth == 0:
                break
        out.append(src[i:j])
        if " thru_hole " not in src[j:k]:
            out.append(src[j:k])
        i = k
    fp = "".join(out).replace('(footprint "ESP32-S3-WROOM-1"', '(footprint "ESP32-S3-WROOM-1_NoVias"', 1)
    (OUT / "ESP32-S3-WROOM-1_NoVias.kicad_mod").write_text(fp)
    print("wrote", OUT)
