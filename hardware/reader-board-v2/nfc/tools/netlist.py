"""MagicBand Reader NFC board: parts and connections (one source for schematic, PCB and fab files).

A PN532 NFC controller with its loop antenna, fully assembled by JLCPCB, replacing the Elechouse-style
PN532 "V3" module. It plugs into the reader's main board with a 4-wire JST-PH lead (GND, +5V, SDA, SCL)
and talks I2C at the PN532's standard address (0x48 write / 0x49 read, 0x24 as a 7-bit address), so
ESPHome's pn532_i2c works unchanged.

Sources for every value (see README "Where the values come from"):
- NXP PN532/C1 data sheet rev 3.6 (DS): pins (Table 3), power scheme (8.4, Fig 19), crystal
  (12.5: 27.12 MHz, CL 10 pF), application circuit (Fig 51).
- NXP UM0701-02 PN532 user manual (UM): host interface straps (Table 7: I2C = I0 1, I1 0) and
  I2C address (0x48).
- Elechouse PN532 module V3 schematic (2013-11-05) (EH): the RF front end values for a ~40 mm loop.

Each part: ref, symbol (lib:name; "MagicbHAnds" = tools/lib), value, footprint, MPN, LCSC part number,
assembly ("smt" placed by JLCPCB (every fitted part: there are no through-hole parts), "dnp" footprint left empty for bench
tuning, "none" not a part), and {pin: net}. Pins not listed are left unconnected.
"""

GND, V5, V3, DVDD = "GND", "+5V", "+3V3", "DVDD"

R0402, C0402, C0603, C0805 = ("Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric",
                              "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric")


def cap(ref, value, fp, mpn, lcsc, a, b, asm="smt"):
    return dict(ref=ref, sym="Device:C_Small", value=value, fp=fp, mpn=mpn, lcsc=lcsc, asm=asm, pins={"1": a, "2": b})


def res(ref, value, mpn, lcsc, a, b, asm="smt", fp=R0402):
    return dict(ref=ref, sym="Device:R_Small", value=value, fp=fp, mpn=mpn, lcsc=lcsc, asm=asm, pins={"1": a, "2": b})


C100N = ("100nF", C0402, "CL05B104KO5NNNC", "C1525")
C4U7 = ("4.7uF", "Capacitor_SMD:C_0603_1608Metric", "CL10A475KO8NNNC", "C19666")
C1U = ("1uF", C0402, "CL05A105KA5NQNC", "C52923")
# Matching capacitors: 0603 C0G (NP0), 50 V. 0603 so they can be swapped with an iron when retuning.
C0_220P = ("220pF C0G", C0603, "CL10C221JB8NNNC", "C27675")
C1_22P = ("22pF C0G", C0603, "CL10C220JB8NNNC", "C1653")
C2_200P = ("200pF C0G", C0603, "0603CG201J500NT", "C1649")
SPARE = ("DNP (tuning)", C0603, "", "")

PARTS = [
    # --- Lead to the main board -----------------------------------------------------------------------
    # JST-PH 2.0 mm, SMD, vertical (top entry): 1 GND, 2 +5V, 3 SDA, 4 SCL. The main board has the same
    # socket in the same order, so one ready-made JST-PH 4-pin cable joins them. Its two metal tabs (MP)
    # are soldered to GND for strength. The main board has the I2C pull-ups (4.7k to 3.3 V) and the ESD
    # clamp, so there are none here.
    dict(ref="J1", sym="Connector_Generic_MountingPin:Conn_01x04_MountingPin", value="JST-PH 4p (GND 5V SDA SCL)",
         fp="Connector_JST:JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical", mpn="B4B-PH-SM4-TB(LF)(SN)",
         lcsc="C160354", asm="smt", pins={"1": GND, "2": V5, "3": "SDA", "4": "SCL", "MP": GND}),
    cap("C1", "10uF", C0805, "CL21A106KAYNNNE", "C15850", V5, GND),
    # --- 3.3 V for the PN532's host interface (PVDD) ----------------------------------------------------
    # PVDD sets the I2C pins' logic level (DS Table 3: pins 24-33 and 38 are PVDD-referenced), so it must be
    # 3.3 V: the ESP32-S3 is not 5 V tolerant. ME6211: 500 mA, enough for the whole PN532 (~180 mA peak,
    # DS 8.4: IDVDD 25 + IAVDD 6 + ITVDD 150 mA) should R8 be fitted (Elechouse supply, see R8).
    dict(ref="U2", sym="Regulator_Linear:AP2112K-3.3", value="ME6211C33M5G-N", fp="Package_TO_SOT_SMD:SOT-23-5",
         mpn="ME6211C33M5G-N", lcsc="C82942", asm="smt", pins={"1": V5, "2": GND, "3": V5, "5": V3}),
    cap("C2", *C1U, V5, GND),
    cap("C3", *C1U, V3, GND),
    # --- PN532 --------------------------------------------------------------------------------------------
    # DS 8.4 / Fig 19 / Fig 51: VBAT (2.7-5.5 V) is the main supply and feeds the internal LDO, which makes
    # DVDD (3.0 V); DVDD is routed out to AVDD and TVDD (they "must always be at the same supply voltage"),
    # each decoupled; PVDD comes from the host's 1.6-3.6 V supply.
    dict(ref="U1", sym="MagicbHAnds:PN532", value="PN5321A3HN/C106",
         fp="Package_DFN_QFN:HVQFN-40-1EP_6x6mm_P0.5mm_EP4.1x4.1mm", mpn="PN5321A3HN/C106,55", lcsc="C28925",
         asm="smt",
         pins={"40": V5, "23": V3, "39": DVDD, "8": DVDD, "5": DVDD,
               "1": GND, "3": GND, "7": GND, "11": GND, "41": GND,
               "4": "TX1", "6": "TX2", "10": "RX", "9": "VMID",
               "14": "XIN", "15": "XOUT",
               "27": "SCL", "28": "SDA",  # I2C mode: pin 27 = P50_SCL, pin 28 = SDA (DS Table 72)
               "16": "I0", "17": "I1", "38": "RSTPD_N",
               "18": GND}),  # TESTEN: "connect to ground for normal operation" (DS Table 3)
    cap("C4", *C100N, V5, GND),     # VBAT (EH C4)
    cap("C5", *C100N, V3, GND),     # PVDD (DS Fig 51, EH C14)
    cap("C6", *C4U7, DVDD, GND),    # DVDD 4.7 uF + 100 nF (DS Fig 19)
    cap("C7", *C100N, DVDD, GND),
    cap("C8", *C100N, DVDD, GND),   # AVDD 100 nF (DS Fig 19, EH C16)
    cap("C9", *C4U7, DVDD, GND),    # TVDD 4.7 uF + 100 nF (DS Fig 19, EH C5/C6)
    cap("C10", *C100N, DVDD, GND),
    # Supply option: fit 0R here to run DVDD/AVDD/TVDD from the 3.3 V regulator, as the Elechouse V3 does
    # (it ties them to its 3.3 V rail). Left empty: NXP's scheme (DS 8.4), where the PN532's own LDO makes DVDD.
    res("R8", "DNP (0R: Elechouse supply)", "0402WGF0000TCE", "C17168", V3, DVDD, asm="dnp"),
    # Host interface straps (UM Table 7: I2C = I0 1, I1 0; I0/I1 are DVDD-referenced, DS Table 3).
    # Through 10k, like the Elechouse V3's 10k + switch, so a strap can be moved with an iron.
    res("R6", "10k", "0402WGF1002TCE", "C25744", "I0", DVDD),
    res("R7", "10k", "0402WGF1002TCE", "C25744", "I1", GND),
    # RSTPD_N high = running (DS 12.7: VIH >= 0.9 x PVDD, max 3.6 V). EH uses 10k/20k from 5 V (3.33 V);
    # 10k to the 3.3 V rail gives the same level without depending on the 5 V.
    res("R5", "10k", "0402WGF1002TCE", "C25744", "RSTPD_N", V3),
    # 27.12 MHz crystal, CL 10 pF (DS 12.5). Load capacitors: 2 x (CL - stray) = 2 x (10 - ~3) = 15 pF.
    dict(ref="Y1", sym="Device:Crystal_GND24", value="27.12MHz 10pF", fp="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
         mpn="X32252712MMB4SI", lcsc="C29975", asm="smt", pins={"1": "XIN", "2": GND, "3": "XOUT", "4": GND}),
    cap("C11", "15pF C0G", C0402, "0402CG150J500NT", "C1548", "XIN", GND),
    cap("C12", "15pF C0G", C0402, "0402CG150J500NT", "C1548", "XOUT", GND),
    # --- RF front end (EH values; NXP's topology, DS Fig 51) -------------------------------------------
    # EMC low-pass: L0 560 nH + C0 220 pF per side (EH L2/L3, C9/C11; DS Fig 51 shows the same values).
    dict(ref="L1", sym="Device:L_Small", value="560nH", fp="Inductor_SMD:L_0603_1608Metric",
         mpn="LQW18CNR56J00D", lcsc="C91630", asm="smt", pins={"1": "TX1", "2": "EMC1"}),
    dict(ref="L2", sym="Device:L_Small", value="560nH", fp="Inductor_SMD:L_0603_1608Metric",
         mpn="LQW18CNR56J00D", lcsc="C91630", asm="smt", pins={"1": "TX2", "2": "EMC2"}),
    cap("C15", *C0_220P, "EMC1", GND),
    cap("C16", *C0_220P, "EMC2", GND),
    # Series matching C1 22 pF (EH C7/C12), each with an empty pad beside it for retuning.
    cap("C17", *C1_22P, "EMC1", "ANT1"),
    cap("C18", *C1_22P, "EMC2", "ANT2"),
    cap("C19", *SPARE, "EMC1", "ANT1", asm="dnp"),
    cap("C20", *SPARE, "EMC2", "ANT2", asm="dnp"),
    # Parallel matching C2 200 pF to ground (EH C8/C10), each with an empty pad beside it.
    cap("C21", *C2_200P, "ANT1", GND),
    cap("C22", *C2_200P, "ANT2", GND),
    cap("C23", *SPARE, "ANT1", GND, asm="dnp"),
    cap("C24", *SPARE, "ANT2", GND, asm="dnp"),
    # Damping (Q) resistors RQ (DS Fig 51: "several ohms"; EH has none). 1 ohm brings the loop's Q to ~40,
    # near NXP's usual ~35 for 106 kbit/s, and makes the match less touchy (tools/rf_match.py). 0R = EH.
    res("R3", "1R", "0402WGF100KTCE", "C25086", "ANT1", "LOOP_B"),
    res("R4", "1R", "0402WGF100KTCE", "C25086", "ANT2", "LOOP_A"),
    # The loop (tools/make_antenna_fp.py): ends to the matching network, centre tap to ground.
    dict(ref="ANT1", sym="MagicbHAnds:NFC_Loop_CT", value="NFC loop 4T (Elechouse V3)", fp="MagicbHAnds:NFC_Loop_4T_42.7x40.4mm",
         mpn="", lcsc="", asm="none", pins={"1": "LOOP_A", "2": GND, "3": "LOOP_B"}),
    # Receiver: from the TX2-side filter output through 1.6k + 1 nF to RX, RX biased from VMID through 1k,
    # VMID decoupled 100 nF (EH R5, C15, R4, C13; DS Fig 51 draws the same divider, 1k / 2.7k / 1 nF).
    res("R1", "1.6k", "0402WGF1601TCE", "C4908", "EMC2", "RX_IN"),
    cap("C14", "1nF", C0402, "0402B102K500NT", "C1523", "RX_IN", "RX"),
    res("R2", "1k", "0402WGF1001TCE", "C11702", "RX", "VMID"),
    cap("C13", *C100N, "VMID", GND),
    # --- Power LED (3.3 V rail) -------------------------------------------------------------------------
    res("R9", "1k", "0402WGF1001TCE", "C11702", V3, "LED_A"),
    dict(ref="D1", sym="Device:LED_Small", value="green", fp="LED_SMD:LED_0603_1608Metric",
         mpn="KT-0603G", lcsc="C12624", asm="smt", pins={"1": GND, "2": "LED_A"}),
    # --- Test points and mounting holes --------------------------------------------------------------------
    dict(ref="TP1", sym="Connector:TestPoint", value="3V3", fp="TestPoint:TestPoint_Pad_D1.0mm",
         mpn="", lcsc="", asm="none", pins={"1": V3}),
    dict(ref="TP2", sym="Connector:TestPoint", value="DVDD", fp="TestPoint:TestPoint_Pad_D1.0mm",
         mpn="", lcsc="", asm="none", pins={"1": DVDD}),
    dict(ref="TP3", sym="Connector:TestPoint", value="GND", fp="TestPoint:TestPoint_Pad_D1.0mm",
         mpn="", lcsc="", asm="none", pins={"1": GND}),
] + [
    # The Elechouse V3's two holes (M3), in the same places (make_pcb.py HOLES), so its standoffs fit.
    dict(ref=f"H{i}", sym="Mechanical:MountingHole", value="M3", fp="MountingHole:MountingHole_3.2mm_M3",
         mpn="", lcsc="", asm="none", pins={})
    for i in range(1, 3)
]

PWR_FLAGS = [V5, GND, DVDD]

# Track width and clearance (mm) for every net. 0.25 mm fits the PN532's 0.25 mm pads at 0.5 mm pitch and
# carries the largest current here (~180 mA on +5V and DVDD) with a few mV drop over these short runs.
TRACK, CLEARANCE = 0.25, 0.2
