# MagicBand Reader NFC board (KiCad)

Part of the [reader board v2](../). A 42.7 × 40.4 mm, 2-layer board that replaces the
off-the-shelf PN532 "V3" module (Elechouse style) **at the V3's own size**, with
the V3's loop antenna and mounting holes: a **PN532** NFC controller and a
**printed 4-turn loop antenna**, every part fitted by JLCPCB, so
there's nothing to solder. It plugs into the main board with a 4-wire **JST-PH**
lead and talks I²C exactly like the module it replaces: the firmware
(ESPHome `pn532_i2c`, address 0x24) doesn't change.

It sits inside the 35-LED ring (78 mm opening; the board's diagonal is 59 mm),
behind the reader's face, **antenna side (the back, B.Cu) towards the user**.

[Schematic (KiCad)](magicband-nfc.kicad_sch) ·
[Front](docs/front.svg) · [Back](docs/back.svg) · [DRC report](fab/drc.rpt)

> **Status: routed, design rules pass, not yet built.** Every net in the
> schematic matches the board pin for pin. The RF values and the loop are
> both copied from the V3 module, but its tuning can only be confirmed on the
> bench (it has spare pads for that, below). Order it as a
> prototype (5 boards) and keep a V3 module until one reads bands well.

## What's on it

Front (F.Cu, the side facing into the box): every part, inside the loop.
Back (B.Cu, facing the user): the antenna, and silkscreen only.

| | Part | LCSC | Notes |
|---|---|---|---|
| U1 | **NXP PN5321A3HN/C106** (HVQFN-40, 6 × 6 mm) | C28925 | The same chip as the V3 module. **I²C mode**: I0 high (R6, 10k to DVDD), I1 low (R7, 10k to GND), per the PN532 user manual (UM0701-02, Table 7). I²C address 0x48/0x49 (7-bit **0x24**, ESPHome's default) |
| J1 | JST-PH 2.0 mm, 4 pins, SMD, vertical (top entry), B4B-PH-SM4-TB(LF)(SN) | C160354 | **1 GND, 2 +5V, 3 SDA, 4 SCL** (pin 1 at the top). Its two metal tabs are soldered to GND. The same socket as the main board's |
| U2 | ME6211C33M5G-N, 3.3 V 500 mA LDO (SOT-23-5) | C82942 | 5 V → 3.3 V for **PVDD** (the PN532's I/O supply), so SDA/SCL stay 3.3 V logic. 500 mA covers the whole chip should R8 be fitted (below) |
| Y1 | 27.12 MHz crystal, 3225, **CL 10 pF**, ±10 ppm (YXC X32252712MMB4SI) | C29975 | NXP asks for CL 10 pF (data sheet 12.5), with C11/C12 = 15 pF |
| L1, L2, C15–C24, R1–R4, C13, C14 | RF front end | below | Values from the Elechouse V3 module (below) |
| C1–C10 | Decoupling | | 10 µF on the 5 V input; NXP's 4.7 µF + 100 nF on DVDD and on TVDD, 100 nF on AVDD, VBAT, PVDD |
| R5 | 10k | C25744 | RSTPD_N to 3.3 V (high = running) |
| R8 | **Not fitted** (0 Ω option) | C17168 | Supply option, below |
| D1, R9 | Green LED (KT-0603G) + 1 kΩ | C12624, C11702 | Power LED, on the 3.3 V rail |
| TP1–TP3 | Test pads | | 3V3, DVDD, GND |
| ANT1 | 4-turn loop, 41.4 × 39.1 mm outside: the V3's | | Copper on the back, drawn by `tools/make_antenna_fp.py` |
| H1, H2 | M3 holes where the V3 has them | | Diagonally opposite, inside the loop: 7.4 mm from the left and 7.6 mm from the top edge, and 7.5 mm from the right and 7.6 mm from the bottom edge (27.8 × 25.2 mm apart), so the V3's standoffs fit |

**No I²C pull-ups and no ESD parts here:** the main board has both (4.7 kΩ to
3.3 V). **No ground pour anywhere:** a copper plane inside or near the loop acts
as a shorted turn and detunes it, so ground is routed as tracks, and keep-out
areas stop any track or via crossing the antenna band.

### Power: how VBAT, DVDD and PVDD are fed

The PN532 has two supply inputs (data sheet 8.4, Fig 19):

- **VBAT** (2.7–5.5 V): the main supply. It feeds the chip's own LDO, which
  makes **DVDD** (3.0 V). DVDD is brought out and feeds **AVDD** and **TVDD**
  (the transmitter), which "must always be at the same supply voltage". Here
  VBAT is the lead's **+5 V**, as on the V3 module.
- **PVDD** (1.6–3.6 V): the host interface supply. The I²C pins (and RSTPD_N)
  work at PVDD's level, so PVDD is **3.3 V** from U2: the ESP32-S3 isn't 5 V
  tolerant.

That is NXP's reference scheme, and the board is built that way. The
Elechouse V3 instead ties DVDD, AVDD and TVDD to its 3.3 V regulator. To copy
that exactly, fit **R8 = 0 Ω** (0402, LCSC C17168): the transmitter then runs
from 3.3 V instead of 3.0 V (about 10 % more field), from U2. U2 is sized for
it (500 mA against the PN532's ≈ 180 mA peak: 25 mA digital + 6 mA analog +
150 mA transmitter, data sheet quick reference data). Leave it empty unless range is short
after tuning.

Current from the lead: ≈ 100–180 mA at 5 V while the field is on, a few mA
otherwise.

## Connector

| J1 pin | Signal | Main board |
|---|---|---|
| 1 | GND | GND |
| 2 | +5V | 5 V (VBAT, and U2 → 3.3 V) |
| 3 | SDA | GPIO8, 4.7 kΩ to 3.3 V on the main board |
| 4 | SCL | GPIO9, 4.7 kΩ to 3.3 V on the main board |

The pin names are printed beside the socket. The main board has the same
socket with the same pin order, so **one ready-made JST-PH 4-pin cable**
(PHR-4 housing at both ends, wired straight through: 1–1, 2–2, 3–3, 4–4)
joins them, up to about 50 cm. The plug goes in from above, on the parts side.
There are no through-hole parts: every part is surface mount on one side.

## Where the values come from

Three sources, all public:

- **[NXP PN532/C1 data sheet](https://www.nxp.com/docs/en/nxp/data-sheets/PN532_C1.pdf)**,
  rev 3.6 (DS): pins (Table 3), power scheme (8.4, Fig 19), crystal (12.5),
  application circuit (13, Fig 51).
- **[NXP UM0701-02 PN532 user manual](https://www.nxp.com/docs/en/user-guide/141520.pdf)** (UM):
  interface straps (Table 7) and I²C address (0x48).
- **[Elechouse PN532 module V3 schematic](https://www.elechouse.com/elechouse/images/product/PN532_module_V3/PN532_shematic_drowing.pdf)**
  (2013-11-05) (EH): the RF front end for its ~40 mm loop, the board this one
  replaces.

The RF circuit is NXP's (DS Fig 51) with the Elechouse V3's values, copied part
for part, because they're proven with a loop of this size and there's no VNA
before the first order:

| Part (per side: TX1 side / TX2 side) | Value | Fitted part (LCSC) | Source |
|---|---|---|---|
| L0: L1 / L2, EMC filter | 560 nH | Murata LQW18CNR56J00D, 0603 wire-wound, 450 mA (C91630) | EH L2, L3; DS Fig 51 shows the same |
| C0: C15 / C16, EMC filter | 220 pF C0G | Samsung CL10C221JB8NNNC, 0603 50 V (C27675) | EH C9, C11; DS Fig 51 the same |
| C1: C17 / C18, series match | 22 pF C0G | Samsung CL10C220JB8NNNC, 0603 50 V (C1653) | EH C7, C12 |
| C1 spare: C19 / C20 | empty | 0603 pad in parallel with C17 / C18 | for tuning |
| C2: C21 / C22, parallel match | 200 pF C0G | FH 0603CG201J500NT, 0603 50 V (C1649) | EH C8, C10 |
| C2 spare: C23 / C24 | empty | 0603 pad in parallel with C21 / C22 | for tuning |
| RQ: R3 / R4, damping | **1 Ω** | 0402 (C25086) | DS Fig 51 ("several ohms"). EH has none (0 Ω): see below |
| Antenna centre tap | to GND | | EH, DS |
| RX: R1 | 1.6 kΩ, from the TX2-side filter output | C4908 | EH R5 |
| RX: C14 | 1 nF | C1523 | EH C15; DS Fig 51 |
| RX: R2 | 1 kΩ, RX to VMID | C11702 | EH R4; DS Fig 51 |
| VMID: C13 | 100 nF | C1525 | EH C13; DS Fig 51 |
| Crystal load C11 / C12 | 15 pF C0G | C1548 | 2 × (CL − stray) = 2 × (10 − ~3 pF). EH and DS draw 22 pF, for a crystal of unstated CL; with this 10 pF crystal, 22 pF would pull it about 40 ppm low (the PN532 allows ±480 ppm, so either works) |

**One deliberate change: RQ = 1 Ω instead of 0 Ω.** This loop is wide copper
(≈ 0.4 Ω), so without damping its Q would be several hundred and the
match would only hold within about ±1 % of inductance. 1 Ω per side brings Q to
≈ 40, close to NXP's usual target (≈ 35 for 106 kbit/s, the MagicBands' rate)
and makes the tuning less touchy. For Elechouse's exact circuit, fit 0 Ω (C17168).

### The antenna

**Copied from the V3.** Elechouse's drawing of the V3 (page 2 of the
[schematic PDF](https://www.elechouse.com/elechouse/images/product/PN532_module_V3/PN532_shematic_drowing.pdf))
dimensions the board (42.70 × 40.40 mm) and the holes, and draws the loop to
scale; measured off it: **4 turns of 0.7 mm track at 1.0 mm pitch (0.3 mm
gaps)**, the outer turn's centre-line 0.8–1.1 mm in from the board edge, corners
chamfered about 3 mm. This board uses those numbers, with the loop centred (outer
centre-line 1.0 mm in all round): 41.4 × 39.1 mm outside, inner opening
34.0 × 31.7 mm, where all the parts sit. Two differences: the feed is at the
middle of the bottom edge (the V3 feeds on its right side), and it's on the back
copper. Each turn steps inward with a short jog at the feed, the **centre tap**
is on the jog after two turns, and the outer end and centre tap reach the
matching network through a via and a short strip on the front.

**Estimated inductance: 1.37 µH** (`tools/make_antenna_fp.py`, summing the
partial inductances of the drawn tracks; Mohan's square-spiral formula gives
1.42 µH). That is higher than the 1.21 µH at which the Elechouse values
resonate in `tools/rf_match.py`'s model, so either the model (or the V3 drawing's
scale) is off, or the V3 itself runs a little off resonance; cheap modules often
do, and still read. At 1.37 µH the model puts the fitted network at about
1.1 − j9.2 Ω instead of ~40 Ω, so **don't assume the V3 values are right for
this board**. They are fitted because the loop copies the V3's own loop, so
they are the values proven on this geometry, and the model's estimate is the
less certain number. The prototype decides: **compare its read distance with a
genuine V3 in the same housing before ordering more**. If it's shorter, the
first retune is the model's best match for 1.37 µH: **C21/C22 = 150 pF, 22 pF
on the spare pads C23/C24, 2.2 pF on C19/C20** (see Antenna tuning).

## Ordering (JLCPCB)

1. Upload **`fab/magicband-nfc-gerbers.zip`** at jlcpcb.com: 2 layers,
   1.6 mm, 1 oz, any colour. (FR-4's thickness and permittivity barely affect a
   13.56 MHz loop; the standard stack-up is fine.)
2. Turn on **PCB Assembly**, **Economic**, **top side** only, and upload
   **`fab/bom.csv`** and **`fab/cpl.csv`**. JLCPCB's Standard PCBA needs a
   board of at least 70 × 70 mm (or a panel); Economic takes boards from
   10 × 10 mm, one side, up to 50 boards. Every part is surface mount on that
   side. The empty tuning pads
   (C19, C20, C23, C24) and R8 aren't in the files, so they stay empty.
3. Every part has an LCSC number, checked in stock on 14 Dec 2026 (J1 about
   17,000; the fewest:
   the PN532, 457, and the Murata inductor, about 6,600; then the 200 pF, about
   8,000). If one runs out, keep the same value **and** dielectric (C0G for every
   pF capacitor) and an inductor of 560 nH, ≥ 300 mA, Q ≥ 25 at 25 MHz.
4. In the placement preview, check the parts that can go the wrong way:
   - **U1** (PN532): pin-1 dot at the board's pin-1 mark (top-left of the chip
     as the board reads, pin 1 then runs along the side nearest the antenna
     feed). `cpl.csv` adds 0° to KiCad's angle.
   - **U2** (regulator): pin-1 mark at the board's triangle. `cpl.csv` adds 180°,
     the correction JLCPCB needed for SOT-23-5 parts on the carrier board.
   - **J1** (JST socket): the 4 signal leads on the 4 long pads, the 2 metal
     tabs on the 2 big pads (on the side towards the board's centre), pin 1
     at the top. `cpl.csv` adds 0° (KiCad's footprint is drawn as JST draws
     the part), not yet confirmed in JLCPCB's preview. **This one matters:**
     turned half round it still lands on its pads, but swaps GND with SCL and
     +5V with SDA. Correct it in the preview if it's off.
   - **D1**: cathode mark at pad 1.
5. Ask for 5 boards assembled (the PN532 is most of the parts cost).

## First power-up

1. **Before plugging in:** look at the board: the PN532's corner dot on the
   marked corner, J1's tabs soldered. Check with a meter that +5V (J1 pin 2) to GND (pin
   1) isn't a short.
2. **Lead in, main board on.** The green **PWR** LED lights (3.3 V is up). On
   the test pads: **3V3** ≈ 3.3 V, **DVDD** ≈ 3.0 V (the PN532's own LDO is
   running, so VBAT and RSTPD_N are right; 3.3 V if R8 is fitted).
3. **I²C scan.** The reader's firmware has `scan: true`: in its log (Home
   Assistant → ESPHome → the reader → Logs, or the web installer's console)
   look for `Found i2c device at address 0x24`. If nothing is found: SDA/SCL
   swapped in the lead (pin 3 must be SDA), or the main board's pull-ups
   missing.
4. **Firmware version.** A few lines on, the pn532 component reports the chip:
   `Found chip PN532` and `Firmware ver. 1.6`. A `Error sending version
   command` means the PN532 isn't answering on I²C: check DVDD (step 2) and the
   lead.
5. **A tap reads.** Hold a MagicBand (or any MIFARE card) flat on the reader's
   face: the log shows the tag (and the reader's **Last band ID** changes).
   Try from a few centimetres away: Elechouse quotes 4–6 cm for cards with the
   V3 (bands, being smaller, read a little closer); this board should match the
   V3 in the same housing. If it only reads touching,
   or not at all, tune the antenna (next).

## Antenna tuning (if range is short)

Short range on a working chip (steps 3–4 pass) means the loop isn't resonant
where the network expects. Without a VNA:

1. **Measure the loop.** Remove R3 and R4 (the 1 Ω resistors by the feed), then
   measure the inductance between the loop's two ends, **ANT1 pad 1 and pad 3**
   (the two inner pads R4 and R3 went to), with an LCR meter at 100 kHz (most
   hobby LCR meters; the centre tap doesn't matter for this). Expect
   1.2–1.45 µH; subtract the meter's lead inductance (short its probes first).
2. **Look up the values:** `python3 tools/rf_match.py --L <µH>` prints the
   impedance with the fitted parts and the stocked capacitor combinations that
   bring it back to the target (≈ 40 Ω): a value for the **spare pads**
   C19/C20 (beside C17/C18, adds to C1) and C23/C24 (beside C21/C22, adds to
   C2), or a swap of C21/C22. Both sides always get the same values.
3. **Fit them** (0603 C0G, 50 V), refit R3 and R4, and try a tap again.

Rules of thumb if you can't measure: a loop **above 1.21 µH** needs **less C2**
(swap C21/C22 to 150 pF, 22 pF on the spares C23/C24 and 2.2 pF on C19/C20:
the same first retune as above); **below**, **more C2** (add 10–22 pF on the
spare pads C23/C24). Change one step at a time, both sides equally, and
compare the read distance. A NanoVNA across TX1–TX2 (chip unpowered) can
confirm the result: the real part near 40 Ω, the imaginary part small, at
13.56 MHz.

Handy 0603 C0G 50 V values at LCSC: 2.2 pF C1651, 3.3 pF C1660, 4.7 pF C1669,
10 pF C1634, 22 pF C1653, 33 pF C1663, 47 pF C1671, 56 pF C1676, 100 pF C14858,
150 pF C1645, 200 pF C1649, 220 pF C27675.

Other things that cut range: metal behind or near the loop (metal standoffs beyond the V3's two, a metal
face plate, the main board right behind it: keep 10 mm or more), and the LED
ring's own copper (the board sits inside its opening, which is fine). If
tuning doesn't help, try R8 = 0 Ω (above) and RQ = 0 Ω.

## How it's made

Everything is generated by the scripts in `tools/`, the same way as the
[carrier board](../../reader-carrier/README.md); `netlist.py` is the single
source for parts and connections.

| Script | Does |
|---|---|
| `netlist.py` | Every part (value, footprint, MPN, LCSC number, assembly) and every connection, with the source of each value |
| `make_symbols.py` | The PN532 and antenna symbols (`tools/lib/MagicbHAnds.kicad_sym`) |
| `make_antenna_fp.py` | The loop antenna footprint (`tools/lib/MagicbHAnds.pretty`), and its inductance estimate. The spiral is copper drawn in a net-tie footprint (pads 1, 2, 3 = end A, centre tap, end B), not routed |
| `rf_match.py` | The matching network's impedance at 13.56 MHz; the tuning calculator |
| `make_schematic.py` | The KiCad schematic, every pin labelled by net |
| `make_pcb.py` | Placement, outline, mounting holes, antenna keep-outs, silkscreen |
| `export_dsn.py`, `import_ses.py` | Freerouting round trip |
| `check_netlist.py` | Fails unless every schematic pin is on the same net on the board |
| `make_fab.py` | JLCPCB BOM and placement (with JLCPCB's rotations) |
| `build.sh` | All of it, then the DRC (must be 0 violations, 0 unconnected), Gerbers, drill files and the board SVGs. No schematic PDF (KiCad PDFs tripped the repo's private-terms check before; one exported locally is git-ignored) |

```
FREEROUTING=/path/to/freerouting-1.9.0.jar tools/build.sh
```

Needs KiCad 7 (with its Python module), Java 17+, `xvfb-run` and Freerouting
1.9.0.
