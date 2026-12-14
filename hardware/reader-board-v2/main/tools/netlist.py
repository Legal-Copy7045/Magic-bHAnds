"""MagicBand Reader board, version 2: parts and connections (one source for schematic and PCB).

Everything on one factory-assembled board, nothing to solder: the ESP32-S3-WROOM-1-N16R8 module
(the same chip, flash and PSRAM as the DevKitC-1 N16R8 the reader firmware is built for), a
MAX98357A amplifier, USB-C for power and flashing, and locking sockets for the leads:

- LED ring: a 3-way push-in terminal (no screws). A JST-SM 3-pin pigtail that mates with the
  ring's plug pushes into it (5V, DIN, GND).
- Speaker: JST-PH 2-pin (surface mount, plugs in from above), the speaker's own plug.
- NFC: JST-PH 4-pin (surface mount, from above), to the version 2 NFC board (GND, 5V, SDA, SCL).

USB-C: a CH224A fixed at 5 V (as on the carrier), and the data pins go to the ESP32-S3's own USB
(GPIO19/20) through an ESD clamp, so the web installer flashes it over the same socket. GPIOs
match esphome/magicband-reader.yaml (I2S 5/6/7, I2C 8/9, LEDs 10), so the firmware is unchanged.

Each part: ref, symbol (lib:name; "MagicbHAnds" = tools/lib), value, footprint, MPN, LCSC part
number, assembly ("smt" or "tht": both fitted by JLCPCB), and {pin: net}. Pins not listed are
left unconnected.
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

PARTS = [
    # --- USB-C: power (PD sink fixed at 5 V) and the ESP32-S3's USB ------------------------
    dict(ref="J1", sym="Connector:USB_C_Receptacle_USB2.0_16P", value="USB-C",
         fp="MagicbHAnds:USB_C_Receptacle_HRO_TYPE-C-31-M-12_EdgeTrim", mpn="TYPE-C-31-M-12", lcsc="C165948", asm="smt",
         pins={"A4": VBUS, "A9": VBUS, "B4": VBUS, "B9": VBUS,
               "A1": GND, "A12": GND, "B1": GND, "B12": GND, "S1": GND,
               "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN", "B7": "USB_DN"}),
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
    # USB data ESD clamp: flow-through, the ESP32 side is the same net.
    dict(ref="U4", sym="Power_Protection:USBLC6-2SC6", value="USBLC6-2SC6", fp="Package_TO_SOT_SMD:SOT-23-6",
         mpn="USBLC6-2SC6", lcsc="C7519", asm="smt",
         pins={"1": "USB_DN", "6": "USB_DN", "3": "USB_DP", "4": "USB_DP", "2": GND, "5": V5}),
    # --- 3.3 V for the ESP32-S3 (ceramic-stable LDO, 1.2 A) --------------------------------
    dict(ref="U5", sym="Regulator_Linear:AMS1117-3.3", value="LDL1117S33R", fp="Package_TO_SOT_SMD:SOT-223-3_TabPin2",
         mpn="LDL1117S33R", lcsc="C435835", asm="smt", pins={"1": GND, "2": V3, "3": V5}),
    c("C8", "10uF", V5),
    c("C9", "22uF", V3),   # at the module's 3V3 pin
    c("C10", "22uF", V3),  # at the regulator's output
    c("C11", "100nF", V3),
    # --- ESP32-S3 module ----------------------------------------------------------------------
    dict(ref="U6", sym="RF_Module:ESP32-S3-WROOM-1", value="ESP32-S3-WROOM-1-N16R8",
         fp="MagicbHAnds:ESP32-S3-WROOM-1_NoVias", mpn="ESP32-S3-WROOM-1-N16R8", lcsc="C2913202", asm="smt",
         pins={"1": GND, "40": GND, "41": GND, "2": V3, "3": "EN", "27": "BOOT",
               "5": "I2S_LRC", "6": "I2S_BCLK", "7": "I2S_DIN", "12": "I2C_SDA", "17": "I2C_SCL", "18": "LED_3V3",
               "13": "USB_DN", "14": "USB_DP"}),
    # EN: 10k up, 1 uF down (Espressif's RC delay). No RESET button: unplugging the USB-C resets it,
    # and esptool resets the ESP32-S3 into its bootloader over USB by itself.
    r("R10", *R10K, V3, "EN"),
    c("C12", "1uF", "EN"),
    # GPIO0: 10k up. BOOT is the fallback if the USB flash ever can't reach the bootloader: hold it while
    # plugging the USB-C in.
    r("R11", *R10K, V3, "BOOT"),
    dict(ref="SW2", sym="Switch:SW_Push", value="BOOT", fp="MagicbHAnds:SW_TS-1187A",
         mpn="TS-1187A-B-A-B", lcsc="C318884", asm="smt", pins={"1": "BOOT", "2": GND}),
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
    # No test points: 5 V and 3.3 V can be measured on C2 and C9 (USB-C ground: J1's shell).
] + [
    dict(ref=f"H{i}", sym="Mechanical:MountingHole", value="M3", fp="MountingHole:MountingHole_3.2mm_M3",
         mpn="", lcsc="", asm="none", pins={})
    for i in range(1, 3)
]

PWR_FLAGS = [VBUS, GND, V3]

# Track widths (mm). +5V is 1.0 mm on this compact board (1.2 on the carrier): by IPC-2221 at 1 oz that
# carries ~2.4 A for a 10 C rise and the worst case (~2.75 A, everything at maximum, seconds) for ~15 C.
# +5V feeds the ring (up to 1.44 A by the firmware cap), the
# amplifier (0.65 A) and the 3.3 V regulator (0.5 A peak).
POWER_NETS = {GND: 0.5, V5: 1.0, VBUS: 0.8, V3: 0.5, "SPK_P": 0.25, "SPK_N": 0.25}  # speaker: 0.65 A at most, from 0.25 mm pins
POWER_VIAS = {"+5V": (1.4, 0.8), "VBUS": (1.4, 0.8)}
# Supply pins that carry no current (the ESD clamps' reference): a narrow link to one is fine at any length.
SENSE_PINS = {"U3.5", "U4.5"}
POWER_VIA_DEFAULT = (0.8, 0.4)
# Loads reachable from the fuse at full width: the ring and its capacitor, the amplifier's supply
# capacitors, the regulator's input and the NFC lead.
POWER_LOADS = {"+5V": ("F1.2", {"J3.1": 1.0, "C5.1": 1.0, "C14.1": 0.8, "U5.3": 1.0, "J2.2": 0.5})}
