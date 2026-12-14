# MagicBand Reader board v2, hybrid (KiCad)

Part of the [reader board v2](../). The [main board](../main/)'s circuit for
JLCPCB's cheaper **Economic PCBA**: a 70 × 38.8 mm, 2-layer board with every
part on the top, where the ESP32-S3 module is replaced by **two 1×22 sockets
for an ESP32-S3-DevKitC-1 (N16R8)**, as on the [v1 carrier](../../reader-carrier/).
JLCPCB fits the USB-C power, the amplifier and the locking sockets for the
leads (and, if you choose, the two dev board sockets). You plug in the dev
board, the LED ring, the speaker and a PN532 V3 NFC module.

[Schematic (KiCad)](magicband-reader-hybrid.kicad_sch) · [Front](docs/front.svg) ·
[Back](docs/back.svg) · [DRC report](fab/drc.rpt)

> **Status: routed, design rules pass, not yet built.** Every net in the
> schematic matches the board pin for pin, and the build checks every power
> track's width in the routed copper. Treat the first order as a prototype
> (5 boards) and keep a working reader until one has been proven.

## How it differs

| | v2 main | **Hybrid** | v1 carrier |
|---|---|---|---|
| ESP32-S3 | WROOM-1 module, fitted by JLCPCB | **DevKitC-1 N16R8 in two 1×22 sockets** | DevKitC-1 in two 1×22 sockets |
| JLCPCB assembly | Standard PCBA (the module needs it): $25 setup, edge rails to 70 × 70 | **Economic PCBA**, single-sided | Economic, small SMD parts only |
| You solder | Nothing | **Nothing** (`fab/`), or the two dev board sockets (`fab-no-headers/`) | Six headers and two capacitors |
| Amplifier | MAX98357A on the board | MAX98357A on the board | Amplifier kit or Adafruit 3006 on a header |
| Leads | Push-in terminal, JST-PH sockets | Push-in terminal, JST-PH sockets | 2.54 mm female headers |
| USB-C | Power **and** flashing | **Power only**: flash over the dev board's own USB, as the carrier | Power only |
| 3.3 V | LDO on the board | **The dev board's** (its 3V3 pins) | The dev board's |
| Firmware | `magicband-reader-v2.yaml` (*Install the reader (board v2)*) | **`magicband-reader.yaml`** (*Install the reader*) | `magicband-reader.yaml` |
| Size | 46 × 46 mm | **70 × 38.8 mm** | 90 × 64 mm |

Taken out of v2 main: the module (U6), the 3.3 V regulator (U5) and its
capacitors (C8, C10, C12), BOOT and its resistors (SW2, R10, R11: the dev
board has its own buttons) and the USB data ESD clamp (U4: nothing uses the
USB-C's data pins now). Added: the sockets XJ1/XJ3 and the SS34 (D3) that
feeds the dev board's 5V pin, both as on the carrier; C9 (10 µF) and C11
(100 nF) where 3.3 V comes in from the dev board. Everything else is v2 main's,
with the same reference designators.

## What's on it

| | Part | LCSC | Notes |
|---|---|---|---|
| XJ1, XJ3 | **2 × 1×22 female header**, 2.54 mm, vertical, 8.5 mm (Hong Cheng HC-PM254-8.5H-1x22PZ) | C41376161 | The dev board's J1 and J3 rows, 22.86 mm apart, pin 1 at the antenna end (right). Same size and pitch: Megastar ZX-PM2.54-1-22PY, C7499337 |
| D3 | SS34 Schottky | C8678 | 5 V to the dev board's 5V pin (XJ1 pin 21): the dev board's own USB can't back-feed the ring, the amplifier or the NFC module |
| U7 | **MAX98357A** amplifier (TQFN-16) | C910544 | Mono (L+R)/2: SD_MODE through **680 kΩ to 3.3 V**; 9 dB. 22 µF + 10 µF + 100 nF at its supply |
| J1 | USB-C (16-pin, power only) | C165948 | 5 V in. D+/D− left open |
| U1 | CH224A USB PD sink, fixed at 5 V | C42459160 | CFG1 held high by two 200 kΩ (either alone keeps it at 5 V), R1/R2 0 Ω |
| F1, D2 | 3.5 A polyfuse (16 V), SMAJ5.0A TVS | C46970911, C113952 | As on the carrier and v2 main |
| U2, R7, R8 | 74AHCT1G125 + 470 Ω, 10 kΩ pull-down | C7484 | 3.3 V → 5 V LED data; the ring stays dark while the ESP32 boots |
| U3 | SRV05-4 | C13612 | ESD clamp on SDA, SCL and LED data (the lines that leave the box) |
| R5, R6 | 4.7 kΩ to 3.3 V | C25900 | I²C pull-ups |
| C5 | 1000 µF 10 V, SMD 10 × 10.5 mm | C3646862 | LED ring supply |
| C9, C11 | 10 µF, 100 nF | C15850, C1525 | At XJ1 pins 1–2, where the dev board's 3.3 V comes in |
| D1 | Green "5V OK" LED | C12624 | Lights once the charger has agreed 5 V. At the left end, beside the dev board, so it shows with the dev board fitted |
| H1, H2 | M3 holes | | Bottom left (past the dev board's USB end) and top right |

GPIOs (through the sockets, the carrier's pin maps): I²S LRC/BCLK/DIN on
GPIO 5/6/7 (XJ1 pins 5/6/7), I²C SDA/SCL on GPIO 8/9 (pins 12/15), LEDs on
GPIO 10 (pin 16), 5V on pin 21 (through D3), GND on XJ1 pin 22 and XJ3 pins
1, 21 and 22, 3V3 from pins 1–2. These match `esphome/magicband-reader.yaml`:
**the normal reader firmware runs unchanged.**

## Sockets

The leads plug in along the top edge, the dev board along the bottom. The
pin names are printed on the back, each over its own pin.

| | Socket | Pins (left to right, viewed from the front) | Plug in |
|---|---|---|---|
| XJ1, XJ3 | 2 × 1×22, 2.54 mm | Pin 1 at the **right** (square pad) | The **DevKitC-1, antenna end right**, J1 row in XJ1 (top), J3 row in XJ3 (bottom). The front says *antenna end -->*. Fitted backwards, the dev board can be damaged |
| J3 | **Push-in terminal**, 3-way, 3.5 mm (Kefa KF250NH-3.5-3P, C976557), wire openings facing the top edge | 5V, DIN, GND | A **JST-SM 3-pin pigtail** that mates with your ring's plug, 20 AWG (as v2 main: strip 8–9 mm, push in, press the orange tab to release). Red to 5V, data to DIN, the other to GND |
| J2 | **JST-PH 2.0 mm, 4-pin**, vertical, SMD (B4B-PH-SM4-TB, C160354) | SCL, SDA, 5V, GND (pin 1 = GND, at the right) | The **PN532 V3** (Elechouse style): a JST-PH 4-pin to 2.54 mm Dupont female lead, pin 1 to the module's GND, then VCC, SDA, SCL, the module's own header order. Set the module's switches to I²C |
| J4 | **JST-PH 2.0 mm, 2-pin**, vertical, SMD (B2B-PH-SM4-TB, C160352) | −, + (pin 1 = +, at the right) | The speaker's own JST-PH plug (4 Ω 3 W) |

**In the housing:** the dev board sits about 11 mm up on its sockets. Its
antenna end overhangs the board's right edge (below), so keep metal away
from that end, and the NFC module at least 10 mm from this board and from
any metal. Height with the dev board fitted: about 25 mm.

## Board and antenna

**70 × 38.8 mm**, 2 layers, 1.6 mm, every part on the top. The board is as
long as the dev board and stops at its **antenna end: the antenna overhangs
the right edge**, so there's no copper under it at all (smaller than the
carrier's copper-free strip, which needs the board to run on past the
antenna). Pin 1 of each socket is 1.7 mm from the right edge; Espressif's
drawing puts the antenna's start 1.57 mm past pin 1, and the ground pours stop
0.3 mm in from the edge, 1.4 mm past pin 1.

The tall parts (C5, 10.5 mm; J3; the USB-C; the JST sockets) are all in the
12 mm strip along the top edge, clear of the dev board. Under the dev board
there are only low SMT parts (the tallest are the SMA diodes, about 2.4 mm),
well under its ~11 mm. The **USB-C shell sits about 0.5 mm past the left
edge** (as on v2 main), so if JLCPCB ever adds edge rails they go on the top
and bottom edges, not the left.

Power tracks, as v2 main: VBUS 0.8 mm, +5V 1.0 mm (fuse to the ring, its
1000 µF, the amplifier, D3 and the NFC socket at full width), ESP_5V
(D3 to the dev board) 0.6 mm, 3V3 and ground 0.5 mm, speaker 0.25 mm; ground
pours on both sides with stitching vias. `tools/check_widths.py` checks them.

## Ordering (JLCPCB)

Two order sets from the same layout (identical Gerbers):

| | JLCPCB fits the dev board sockets | You solder |
|---|---|---|
| **`fab/`** | Yes: XJ1 and XJ3 are in the BOM and CPL (through-hole, LCSC C41376161) | Nothing |
| **`fab-no-headers/`** | No: left out of the BOM and CPL | The two 1×22 sockets: **44 through-hole joints** (any 1×22 2.54 mm female header, 8.5 mm tall; square pad = pin 1, at the right) |

The difference is the two headers (about $0.25 each at LCSC in December 2026)
plus JLCPCB's through-hole soldering for 44 joints and, if the header is an
"extended" part, its one-off fee per order: a few dollars per board for a
5-board order. Check the two quotes side by side.

1. Upload **`magicband-reader-hybrid-gerbers.zip`** (from `fab/` or
   `fab-no-headers/`, they're the same) under *Standard PCB/PCBA*. JLCPCB should
   detect a **2-layer board of 70 × 38.8 mm**. Set:

   | Setting | Value | Why |
   |---|---|---|
   | Base material, Layers | FR-4, 2 | |
   | Dimensions | 70 × 38.8 mm (as detected) | |
   | PCB Qty | 5 | The smallest order |
   | Delivery format | Single PCB | No panel, no rails |
   | PCB thickness | 1.6 mm | |
   | PCB colour | Green | Cheapest and quickest |
   | Silkscreen | White | |
   | Material type | FR4 TG135 | |
   | **Surface finish** | **LeadFree HASL** | Not OSP: HASL pads stay solderable for longer (and for the sockets, if you solder them) |
   | Outer copper weight | 1 oz | The power tracks are sized for 1 oz |
   | Via covering | Tented | |
   | Min via hole/diameter | 0.3 mm (0.4/0.45 mm) | The board's smallest via is 0.3 mm drill, 0.5 mm pad |
   | Board outline tolerance | ±0.2 mm (regular) | |
   | Confirm production file | **Yes** | You see the final files before production, including any tooling holes JLCPCB adds |
   | Mark on PCB | Remove Mark | |
   | Electrical test | Flying probe fully test | |
   | Gold fingers, castellated holes, edge plating, blind slots, UL marking | No | |

2. Turn on **PCB Assembly** and set:

   | Setting | Value | Why |
   |---|---|---|
   | **PCBA type** | **Economic** | Single-sided SMT and through-hole: everything on this board |
   | Assembly side | Top side | Every part is on the top |
   | PCBA Qty | 5 (or 2, the least) | Fewer assembled boards cost less; the rest arrive bare |
   | Tooling holes | Added by JLCPCB | The board has none of its own. In the production file, check they miss every part and pad, and the right-hand end where the antenna overhangs |
   | **Confirm parts placement** | **Yes** | Several rotations aren't confirmed yet (step 3): JLCPCB sends the placement for you to approve |
   | Parts selection | By customer (self-service) | The BOM already names every LCSC part |
   | Bake components, board cleaning, conformal coating, flying probe test, function test, photo confirmation, special stencil, stencil storage | No | |
   | Packaging | Antistatic bubble film | |
   | Solder paste | High temp. | |
   | Nitrogen reflow soldering | As JLCPCB sets it for Economic | |

   Then upload **`bom.csv`** and **`cpl.csv`** from the same folder as your
   choice: `fab/` (sockets fitted) or `fab-no-headers/` (you solder them).
3. **Check the placement preview** for every part that can be the wrong way
   round. `cpl.csv` carries the corrections known from the carrier (U1, U2,
   U3), moves J1 1.3 mm into the board for JLCPCB's model, as on v2 main, and,
   from the first preview of this board (December 2026): U7 a quarter-turn
   round, and J3 and the sockets placed by the centre of their pins (KiCad's
   origin is pin 1). Rotate any part that's still off and note it (it goes in
   `tools/make_fab.py`, `JLC_ROTATION`):
   - **U7** (amplifier): JLCPCB's pin-1 dot at the corner the board marks (bottom left).
   - **C5** (1000 µF): the minus stripe away from pad 1 (the "+" is on the left).
   - **D3** (SS34): cathode bar at the right-hand end (pad 1). Reversed, the dev board gets no power from the board.
   - **J2, J4** (JST sockets): openings facing up, pins on their pads, metal
     tabs on the big side pads.
   - **J3** (push-in terminal): over its three pads, wire openings facing the **top edge**.
   - **XJ1, XJ3** (`fab/` only): lying along their rows of pads (XJ1 across
     the middle, XJ3 along the bottom edge), every pin on its pad.
   Also, as on the carrier: **U3** turned half round still fits its pads and
   shorts the 5 V rail; **D2** reversed shorts it too.
4. Every part had an LCSC number in stock in December 2026 (the fewest:
   the fuse, about 180). If one has run out, pick the same MPN or an
   equivalent; keep R1/R2 matched to the chip (0 Ω for a CH224A).

## First power-up

1. **Before anything is plugged into it**: look at U3, D2 and D3 the right way
   round, and nothing bridged at U1, U7 or the USB-C pins. Meter **C2's ends**
   (5 V to ground): not a short.
2. **No dev board, no leads.** Plug in the USB-C charger: the **5V OK** LED
   lights. **C2 reads 4.75–5.25 V**.
   Over 5.5 V, a flickering LED or anything warm: unplug at once. Also
   measure **XJ1 pin 21 (the dev board's 5V: the second hole from the left end
   of the top socket) to GND: about 4.6–4.8 V** through D3.
3. Unplug. Fit the dev board (**antenna end right**). Plug in the charger: the
   dev board's LED lights and **C9 reads 3.2–3.4 V**. Once, for your dev
   board, do the carrier's back-feed check (its README, first power-up step 2):
   with the charger in, its USB port's 5 V pin should read about 0 V.
4. **Flash it** over the **dev board's own USB-C (UART) port**, as on the
   carrier: from the web installer's **Install the reader** (the normal
   reader build, `esphome/magicband-reader.yaml`, not the board v2 build).
   Once it's on the board the dev board never needs its own USB for power:
   the charger powers everything. On the dev board's USB alone the ring, the
   NFC module and the amplifier are off (D3 blocks it from feeding them) and
   the log shows I²C errors: expected.
5. **PN532 check, before its data lines meet the ESP32** (as on the carrier):
   dev board out, NFC module plugged into J2, charger in. Measure XJ1 pins
   12 and 15 (SDA, SCL; count from the right) to GND: both **under 3.6 V**.
   Near 5 V: stop, that module would damage the ESP32.
6. Add the speaker and the ring one at a time (power off for each), running
   [the checks for every build](../../README.md#checking-a-build-works),
   then pair it in Home Assistant as usual.
7. **Full-load test** as on the carrier: set **LED count**, then the ring at
   full white and a sound at full volume; 5 V at J3 above 4.5 V, nothing more
   than warm after a few minutes.

## How it's made

As v2 main and the carrier: `tools/netlist.py` is the one source (parts,
nets, track widths); `make_schematic.py`, `make_pcb.py` (placement, the
hand-drawn USB-C VBUS and CC fan-out; a locked 1.0 mm 5 V trunk from the fuse
to the 1000 µF, the ring terminal, D3 and the amplifier, so the router can't
run the rail through a small part's pad; the amplifier's supply bus, speaker
runs and BCLK exit; ground vias in its exposed pad), Freerouting 1.9.0 for the
rest (its result varies from run to run: if a rebuild reports unrouted
connections, nudge a part in `make_pcb.py`),
`fix_ids.py` (no long digit runs in KiCad's IDs), `check_widths.py` and
`check_netlist.py`, the design-rule check, then `make_fab.py` for both order
sets (`--no-headers` leaves XJ1/XJ3 out). `make_v2_fps.py` draws the push-in
terminal's footprint. Run it all with
`FREEROUTING=/path/to/freerouting-1.9.0.jar tools/build.sh`.
`magicband-reader-hybrid.kicad_dru` lets the USB-C CC fan-out use 0.15 mm
spacing. The build makes no schematic PDF.
