"""MagicBand Reader board v2, hybrid: parts and connections (one source for schematic and PCB).

Board v2's circuit for JLCPCB's cheaper Economic PCBA: in place of the ESP32-S3-WROOM-1 module (which
JLCPCB places only with Standard PCBA), two 1x22 2.54 mm female sockets take an Espressif
ESP32-S3-DevKitC-1 (N16R8), exactly as on the v1 carrier (XJ1/XJ3, same pin maps). Everything else is
factory-fitted as on v2 main:

- USB-C power only (the dev board is flashed over its own UART USB-C port): CH224A fixed at 5 V,
  polyfuse, TVS. No USB data, so no USBLC6.
- 5 V to the dev board's 5V pin through an SS34 Schottky (as on the carrier): the dev board's own
  USB can never back-feed the LED ring or the amplifier.
- 3.3 V comes from the dev board's own regulator (its 3V3 pins): no LDO here, just 10 uF + 100 nF
  where it enters, for the I2C pull-ups and the amplifier's SD_MODE.
- MAX98357A amplifier, LED data buffer, ESD clamp, and the same locking sockets for the leads:
  LED ring (push-in terminal for a JST-SM pigtail: 5V, DIN, GND), speaker (JST-PH 2-pin),
  NFC (JST-PH 4-pin: GND, 5V, SDA, SCL).

GPIOs match esphome/magicband-reader.yaml (I2S LRC/BCLK/DIN 5/6/7, I2C SDA/SCL 8/9, LEDs 10), so the
normal reader firmware runs unchanged.

Each part: ref, symbol (lib:name; "MagicbHAnds" = tools/lib), value, footprint, MPN, LCSC part
number, assembly ("smt" or "tht": both fitted by JLCPCB; the dev board sockets are "tht" and are
left out of the fab-no-headers/ order), and {pin: net}. Pins not listed are left unconnected.
"""

GND, V5, VBUS, V3 = "GND", "+5V", "VBUS", "+3V3"

R0402, C0402, C0805 = "Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0805_2012Metric"


def r(ref, value, mpn, lcsc, a, b):
    return dict(ref=ref, sym="Device:R_Small", value=value, fp=R0402, mpn=mpn, lcsc=lcsc, asm="smt", pins={"1": a, "2": b})


def c(ref, value, a, b=GND):
    fp, mpn, lcsc = {"100nF": (C0402, "CL05B104KO5NNNC", "C1525"), "1uF": (C0402, "CL05A105KA5NQNC", "C52923"),
                     "10uF": (C0805, "CL21A106KAYNNNE", "C15850"), "22uF": (C0805, "CL21A226MAQNNNE", "C45783")}[value]
    return dict(ref=ref, sym="Device:C_Small", value=value, fp=fp, mpn=mpn, lcsc=lcsc, asm="smt", pins={"1": a, "2": b})


R10K = ("10k", "0402WGF1002TCE", "C25744")

# Dev board sockets, as on the carrier (hardware/reader-carrier/tools/netlist.py). XJ1 takes the
# DevKitC-1's J1 row, XJ3 its J3 row; pin n of each = the dev board's pin n, 1 nearest the antenna.
# J1: 1-2 3V3, 5/6/7 GPIO5/6/7 (I2S), 12 GPIO8 (SDA), 15 GPIO9 (SCL), 16 GPIO10 (LEDs), 21 5V, 22 GND.
# J3: 1, 21, 22 GND.
J1_PINS = {"1": V3, "2": V3, "5": "I2S_LRC", "6": "I2S_BCLK", "7": "I2S_DIN",
           "12": "I2C_SDA", "15": "I2C_SCL", "16": "LED_3V3", "21": "ESP_5V", "22": GND}
J3_PINS = {"1": GND, "21": GND, "22": GND}
# 1x22 2.54 mm female header, vertical, 8.5 mm tall (Hong Cheng, LCSC C41376161; in stock Dec 2026).
# Same size and pitch: Megastar ZX-PM2.54-1-22PY (C7499337).
HDR = dict(sym="Connector_Generic:Conn_01x22", fp="Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical",
           mpn="HC-PM254-8.5H-1x22PZ", lcsc="C41376161", asm="tht")

PARTS = [
    # --- USB-C: power only (PD sink fixed at 5 V). D+/D- are left open: the dev board is flashed
    # over its own USB port. -------------------------------------------------------------------
    dict(ref="J1", sym="Connector:USB_C_Receptacle_USB2.0_16P", value="USB-C (power)",
         fp="MagicbHAnds:USB_C_Receptacle_HRO_TYPE-C-31-M-12_EdgeTrim", mpn="TYPE-C-31-M-12", lcsc="C165948", asm="smt",
         pins={"A4": VBUS, "A9": VBUS, "B4": VBUS, "B9": VBUS,
               "A1": GND, "A12": GND, "B1": GND, "B12": GND, "S1": GND,
               "A5": "CC1", "B5": "CC2"}),
    # As on the carrier: CH224A, CFG1 held high by two 200k (5 V only), R1/R2 0 ohm (a CH224K: 1k and 10k).
    dict(ref="U1", sym="MagicbHAnds:CH224K", value="CH224A",
         fp="MagicbHAnds:CH224K_ESSOP-10", mpn="CH224A", lcsc="C42459160", asm="smt",
         pins={"1": "PD_VDD", "2": GND, "3": GND, "6": "CC2", "7": "CC1",
               "8": "PD_VSENSE", "9": "PD_CFG1", "10": "PG", "11": GND}),
    r("R1", "0R", "0402WGF0000TCE", "C17168", VBUS, "PD_VDD"),
    c("C1", "1uF", "PD_VDD"),
    r("R2", "0R", "0402WGF0000TCE", "C17168", VBUS, "PD_VSENSE"),
    r("R3", "200k", "0402WGF2003TCE", "C25764", "PD_VDD", "PD_CFG1"),
    r("R9", "200k", "0402WGF2003TCE", "C25764", "PD_VDD", "PD_CFG1"),
    r("R4", "1k", "0402WGF1001TCE", "C11702", V5, "PG_LED"),
    dict(ref="D1", sym="Device:LED_Small", value="green", fp="LED_SMD:LED_0603_1608Metric",
         mpn="KT-0603G", lcsc="C12624", asm="smt", pins={"1": "PG", "2": "PG_LED"}),
    dict(ref="F1", sym="Device:Polyfuse_Small", value="3.5A hold", fp="Fuse:Fuse_1812_4532Metric",
         mpn="SMD1812P350TF/16", lcsc="C46970911", asm="smt", pins={"1": VBUS, "2": V5}),
    dict(ref="D2", sym="Diode:SMAJ5.0A", value="SMAJ5.0A", fp="Diode_SMD:D_SMA",
         mpn="SMAJ5.0A", lcsc="C113952", asm="smt", pins={"1": V5, "2": GND}),
    c("C2", "10uF", V5),
    c("C3", "100nF", V5),
    # --- Dev board: 5 V in through a Schottky (as on the carrier), 3.3 V out from its regulator ---------
    dict(ref="D3", sym="Device:D_Schottky_Small", value="SS34", fp="Diode_SMD:D_SMA",
         mpn="SS34", lcsc="C8678", asm="smt", pins={"1": "ESP_5V", "2": V5}),
    dict(ref="XJ1", value="DevKitC-1 J1", pins=J1_PINS, **HDR),
    dict(ref="XJ3", value="DevKitC-1 J3", pins=J3_PINS, **HDR),
    c("C9", "10uF", V3),   # where 3.3 V enters, at XJ1 pins 1-2
    c("C11", "100nF", V3),
    # --- Amplifier: MAX98357A, mono (L+R)/2, 9 dB --------------------------------------------
    # SD_MODE through 680k to 3.3 V: with the chip's internal 100k pull-down that's 0.42 V, in the middle
    # of the (L+R)/2 band (0.16 to 0.77 V, datasheet), as Adafruit's 3006 gets with 1M from 5 V. GAIN_SLOT
    # open = 9 dB.
    dict(ref="U7", sym="Audio:MAX98357A", value="MAX98357AETE+T",
         fp="Package_DFN_QFN:TQFN-16-1EP_3x3mm_P0.5mm_EP1.23x1.23mm", mpn="MAX98357AETE+T", lcsc="C910544", asm="smt",
         pins={"1": "I2S_DIN", "16": "I2S_BCLK", "14": "I2S_LRC", "4": "AMP_SD", "7": V5, "8": V5,
               "3": GND, "11": GND, "15": GND, "17": GND, "9": "SPK_P", "10": "SPK_N"}),
    r("R12", "680k", "0402WGF6803TCE", "C4131", V3, "AMP_SD"),
    c("C13", "10uF", V5),
    c("C14", "22uF", V5),
    c("C15", "100nF", V5),
    dict(ref="J4", sym="Connector_Generic_MountingPin:Conn_01x02_MountingPin", value="Speaker",
         fp="Connector_JST:JST_PH_B2B-PH-SM4-TB_1x02-1MP_P2.00mm_Vertical", mpn="B2B-PH-SM4-TB(LF)(SN)", lcsc="C160352", asm="smt",
         pins={"1": "SPK_P", "2": "SPK_N", "MP": GND}),
    # --- NFC board (JST-PH 4-pin): pull-ups here, the NFC board has none ----------------------
    r("R5", "4.7k", "0402WGF4701TCE", "C25900", V3, "I2C_SDA"),
    r("R6", "4.7k", "0402WGF4701TCE", "C25900", V3, "I2C_SCL"),
    dict(ref="J2", sym="Connector_Generic_MountingPin:Conn_01x04_MountingPin", value="NFC",
         fp="Connector_JST:JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical", mpn="B4B-PH-SM4-TB(LF)(SN)", lcsc="C160354", asm="smt",
         pins={"1": GND, "2": V5, "3": "I2C_SDA", "4": "I2C_SCL", "MP": GND}),
    # --- LED ring: 3.3 V -> 5 V buffer, 470 ohm, bulk capacitor, push-in terminal -------------
    dict(ref="U2", sym="74xGxx:74AHCT1G125", value="74AHCT1G125", fp="Package_TO_SOT_SMD:SOT-23-5",
         mpn="SN74AHCT1G125DBVR", lcsc="C7484", asm="smt",
         pins={"1": GND, "2": "LED_3V3", "3": GND, "4": "LED_5V", "5": V5}),
    c("C4", "100nF", V5),
    r("R7", "470R", "0402WGF4700TCE", "C25117", "LED_5V", "LED_DATA"),
    r("R8", *R10K, "LED_3V3", GND),  # GPIO10 floats while the ESP32 boots: keep the ring dark
    dict(ref="C5", sym="Device:C_Polarized_Small", value="1000uF 10V", fp="Capacitor_SMD:CP_Elec_10x10.5",
         mpn="XT1A102M1010", lcsc="C3646862", asm="smt", pins={"1": V5, "2": GND}),
    dict(ref="J3", sym="Connector_Generic:Conn_01x03", value="LED ring",
         fp="MagicbHAnds:Terminal_PushIn_KF250NH-3.5-3P", mpn="KF250NH-3.5-3P", lcsc="C976557", asm="tht",
         pins={"1": V5, "2": "LED_DATA", "3": GND}),
    # ESD clamp on the lines that leave the box on leads.
    dict(ref="U3", sym="Power_Protection:SRV05-4", value="SRV05-4", fp="Package_TO_SOT_SMD:SOT-23-6",
         mpn="SRV05-4.TCT", lcsc="C13612", asm="smt",
         pins={"1": "I2C_SDA", "2": GND, "3": "I2C_SCL", "4": "LED_DATA", "5": V5}),
    # No test points: 5 V can be measured on C2, 3.3 V on C9 (USB-C ground: J1's shell).
] + [
    dict(ref=f"H{i}", sym="Mechanical:MountingHole", value="M3", fp="MountingHole:MountingHole_3.2mm_M3",
         mpn="", lcsc="", asm="none", pins={})
    for i in range(1, 3)
]

PWR_FLAGS = [VBUS, GND, V3]

# Track widths (mm), as v2 main. +5V 1.0 mm: by IPC-2221 at 1 oz that carries ~2.4 A for a 10 C rise.
# +5V feeds the ring (up to 1.44 A by the firmware cap), the amplifier (0.65 A) and, through D3,
# the dev board (up to ~0.5 A). ESP_5V (D3 to the dev board) carries that 0.5 A at most: 0.6 mm, as
# on the carrier.
POWER_NETS = {GND: 0.5, V5: 1.0, VBUS: 0.8, V3: 0.5, "ESP_5V": 0.6,
              "SPK_P": 0.25, "SPK_N": 0.25}  # speaker: 0.65 A at most, from 0.25 mm pins
POWER_VIAS = {"+5V": (1.4, 0.8), "VBUS": (1.4, 0.8)}
# Supply pins that carry no current (the ESD clamp's reference): a narrow link to one is fine at any length.
SENSE_PINS = {"U3.5"}
POWER_VIA_DEFAULT = (0.8, 0.4)
# Loads reachable from the fuse at full width: the ring and its capacitor, the amplifier's supply
# capacitor, the Schottky to the dev board and the NFC lead.
POWER_LOADS = {"+5V": ("F1.2", {"J3.1": 1.0, "C5.1": 1.0, "C14.1": 0.8, "D3.2": 1.0, "J2.2": 0.5})}
