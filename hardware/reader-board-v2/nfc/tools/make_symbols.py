#!/usr/bin/env python3
"""Write tools/lib/MagicbHAnds.kicad_sym: the PN532 (KiCad has no symbol for it) and the centre-tapped loop
antenna. Pin numbers and names from the PN532/C1 data sheet rev 3.6, Table 3 (HVQFN40, SOT618-1).

Run once (build.sh does); the library is committed.
"""

from pathlib import Path

OUT = Path(__file__).parent / "lib" / "MagicbHAnds.kicad_sym"

# (number, name, electrical type). Left side top to bottom, then right side top to bottom.
PN532_LEFT = [
    ("40", "VBAT", "power_in"), ("23", "PVDD", "power_in"), ("39", "DVDD", "power_out"),
    ("8", "AVDD", "power_in"), ("5", "TVDD", "power_in"), ("37", "SVDD", "power_out"),
    ("", None, None),
    ("4", "TX1", "output"), ("6", "TX2", "output"), ("10", "RX", "input"), ("9", "VMID", "output"),
    ("2", "LOADMOD", "output"), ("12", "AUX1", "output"), ("13", "AUX2", "output"),
    ("", None, None),
    ("14", "OSCIN", "input"), ("15", "OSCOUT", "output"),
]
PN532_RIGHT = [
    ("27", "NSS/P50_SCL/HSU_RX", "bidirectional"), ("28", "MOSI/SDA/HSU_TX", "bidirectional"),
    ("29", "MISO/P71", "bidirectional"), ("30", "SCK/P72", "bidirectional"),
    ("16", "I0", "input"), ("17", "I1", "input"), ("38", "RSTPD_N", "input"), ("26", "RSTOUT_N", "output"),
    ("25", "P70_IRQ", "bidirectional"), ("18", "TESTEN", "input"),
    ("24", "P30/UART_RX", "bidirectional"), ("31", "P31/UART_TX", "bidirectional"),
    ("32", "P32_INT0", "bidirectional"), ("33", "P33_INT1", "bidirectional"),
    ("34", "P34/SIC_CLK", "bidirectional"), ("35", "SIGOUT", "output"), ("36", "SIGIN", "input"),
    ("19", "P35", "bidirectional"),
]
PN532_BOTTOM = [("1", "DVSS", "power_in"), ("3", "TVSS1", "power_in"), ("7", "TVSS2", "power_in"),
                ("11", "AVSS", "power_in"), ("41", "EP", "power_in")]
PN532_NC = [("20", "NC", "no_connect"), ("21", "NC", "no_connect"), ("22", "NC", "no_connect")]


def pin(etype, x, y, rot, name, num, hide=False):
    return (f'      (pin {etype} line (at {x} {y} {rot}) (length 2.54){" hide" if hide else ""} '
            f'(name "{name}" (effects (font (size 1.016 1.016)))) (number "{num}" (effects (font (size 1.016 1.016)))))')


def pn532() -> str:
    rows = max(len(PN532_LEFT), len(PN532_RIGHT))
    top = round(rows / 2 * 2.54 / 2.54) * 2.54
    half_w = 15.24
    lines = []
    y = top
    for num, name, et in PN532_LEFT:
        if name:
            lines.append(pin(et, -half_w - 2.54, round(y, 2), 0, name, num))
        y -= 2.54
    y = top
    for num, name, et in PN532_RIGHT:
        lines.append(pin(et, half_w + 2.54, round(y, 2), 180, name, num))
        y -= 2.54
    bottom = round(top - rows * 2.54, 2)
    for i, (num, name, et) in enumerate(PN532_BOTTOM):
        lines.append(pin(et, round(-5.08 + i * 2.54, 2), round(bottom - 2.54, 2), 90, name, num))
    for i, (num, name, et) in enumerate(PN532_NC):
        lines.append(pin(et, round(-12.7 + i * 2.54, 2), round(top + 2.54, 2), 270, name, num, hide=False))
    return f'''  (symbol "PN532" (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 {round(top + 5.08, 2)} 0) (effects (font (size 1.27 1.27))))
    (property "Value" "PN532" (at 0 {round(bottom - 6.35, 2)} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "Package_DFN_QFN:HVQFN-40-1EP_6x6mm_P0.5mm_EP4.1x4.1mm" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "https://www.nxp.com/docs/en/nxp/data-sheets/PN532_C1.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "ki_description" "NXP PN532 NFC controller, HVQFN40 (PN5321A3HN/C106). Host interface set by I0/I1 (UM0701 Table 7: I2C = I0 high, I1 low)" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "PN532_0_1"
      (rectangle (start {-half_w} {top + 1.27}) (end {half_w} {round(bottom + 1.27, 2)}) (stroke (width 0.254) (type default)) (fill (type background)))
    )
    (symbol "PN532_1_1"
{chr(10).join(lines)}
    )
  )
'''


def antenna() -> str:
    return '''  (symbol "NFC_Loop_CT" (in_bom no) (on_board yes)
    (property "Reference" "ANT" (at 0 6.35 0) (effects (font (size 1.27 1.27))))
    (property "Value" "NFC_Loop_CT" (at 0 -6.35 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "MagicbHAnds:NFC_Loop_4T_42.7x40.4mm" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "ki_description" "13.56 MHz PCB loop antenna with centre tap (pin 2)" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "NFC_Loop_CT_0_1"
      (arc (start 0 5.08) (mid 2.54 2.54) (end 0 0) (stroke (width 0.254) (type default)) (fill (type none)))
      (arc (start 0 0) (mid 2.54 -2.54) (end 0 -5.08) (stroke (width 0.254) (type default)) (fill (type none)))
      (rectangle (start 3.81 6.35) (end 6.35 -6.35) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "NFC_Loop_CT_1_1"
      (pin passive line (at -2.54 5.08 0) (length 2.54) (name "A" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
      (pin passive line (at -2.54 0 0) (length 2.54) (name "CT" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))
      (pin passive line (at -2.54 -5.08 0) (length 2.54) (name "B" (effects (font (size 1.016 1.016)))) (number "3" (effects (font (size 1.016 1.016)))))
    )
  )
'''


if __name__ == "__main__":
    OUT.write_text("(kicad_symbol_lib (version 20220914) (generator magicbhands)\n" + pn532() + antenna() + ")\n")
    print(f"wrote {OUT}")
