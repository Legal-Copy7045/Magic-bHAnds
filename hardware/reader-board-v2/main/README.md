# MagicBand Reader main board v2 (KiCad)

Part of the [reader board v2](../). A 46 × 46 mm, 2-layer board with
**everything fitted by JLCPCB**: the ESP32-S3 module, the amplifier, USB-C
power, and locking sockets for the leads. You plug in the LED ring, the
speaker and the [NFC board](../nfc/), then flash it over the same USB-C
socket. Nothing to solder.

[Schematic (KiCad)](magicband-reader-v2.kicad_sch) · [Front](docs/front.svg) ·
[Back](docs/back.svg) · [DRC report](fab/drc.rpt)

> **Status: routed, design rules pass, not yet built.** Every net in the
> schematic matches the board pin for pin, and the build checks every power
> track's width in the routed copper. Treat the first order as a prototype
> (5 boards) and keep a working reader until one has been proven.

## What's on it

| | Part | LCSC | Notes |
|---|---|---|---|
| U6 | **ESP32-S3-WROOM-1-N16R8** module | C2913202 | The same chip, 16 MB flash and 8 MB PSRAM as the DevKitC-1 N16R8: the **standard reader firmware runs unchanged** (GPIO 5/6/7 I²S, 8/9 I²C, 10 LEDs, as on every build). Antenna 0.5 mm in from the top edge, no copper under or beside it (Espressif's keep-out) |
| U7 | **MAX98357A** amplifier (TQFN-16) | C910544 | Mono (L+R)/2: SD_MODE through **680 kΩ to 3.3 V** = 0.42 V with the chip's internal 100 kΩ, mid-band of 0.16–0.77 V. 9 dB gain (GAIN open). 22 µF + 10 µF + 100 nF at its supply |
| J1 | USB-C (16-pin, **power and data**) | C165948 | 5 V in, and the ESP32-S3's own USB (GPIO 19/20) for flashing and the log |
| U1 | CH224A USB PD sink, fixed at 5 V | C42459160 | As on the carrier: CFG1 held high by two 200 kΩ (either alone keeps it at 5 V), R1/R2 0 Ω (a CH224K: 1 kΩ / 10 kΩ) |
| F1, D2 | 3.5 A polyfuse (16 V), SMAJ5.0A TVS | C46970911, C113952 | As on the carrier |
| U4 | USBLC6-2SC6 | C7519 | ESD clamp on the USB data pins |
| U5 | LDL1117S33R, 3.3 V 1.2 A LDO | C435835 | Stable with ceramic capacitors; 22 µF at its output and at the module |
| U2, R7, R8 | 74AHCT1G125 + 470 Ω, 10 kΩ pull-down | C7484 | 3.3 V → 5 V LED data; the ring stays dark while the ESP32 boots |
| U3 | SRV05-4 | C13612 | ESD clamp on SDA, SCL and LED data (the lines that leave the box) |
| C5 | 1000 µF 10 V, SMD 10 × 10.5 mm | C3646862 | LED ring supply |
| D1 | Green "5V OK" LED | C12624 | Lights once the charger has agreed 5 V |
| SW2 | BOOT button | C318884 | Only needed if a flash over USB ever fails: hold it while plugging the USB-C in |
| H1, H2 | M3 holes | | Top left, right side |

**In the housing:** nothing metal over or beside the ESP32's antenna end (the
top edge), and the NFC board at least **10 mm** from this board and from any
metal (no metal face plate, no metal standoffs near the loop).

There's **no RESET button**: unplugging the USB-C resets it, and the web
installer resets the ESP32-S3 into its bootloader over USB by itself.

## Sockets (all on the edge, labels on the back)

| | Socket | Pins | Plug in |
|---|---|---|---|
| J3 | **Push-in terminal**, 3-way, 3.5 mm (Kefa KF250NH-3.5-3P, C976557) | 5V, DIN, GND (5V on the right, viewed from the front) | A **JST-SM 3-pin pigtail** that mates with your ring's plug: strip 8–9 mm and push each wire in (press the orange tab to release). The terminal is rated **20–16 AWG**: buy a pigtail with 20 AWG wires (most LED-strip pigtails are), or crimp a ferrule on thinner wire. Red to 5V, the data wire (often green) to DIN, the remaining wire to GND |
| J2 | **JST-PH 2.0 mm, 4-pin**, vertical, SMD (B4B-PH-SM4-TB, C160354) | 1 GND, 2 5V, 3 SDA, 4 SCL | The NFC board, with a **ready-made JST-PH 4-pin cable, both ends plugs, pin 1 to pin 1** (the NFC board has the same socket). 15–30 cm |
| J4 | **JST-PH 2.0 mm, 2-pin**, vertical, SMD (B2B-PH-SM4-TB, C160352) | 1 +, 2 − | The speaker's own JST-PH plug (4 Ω 3 W) |

## Power

The same 5 V path as the [carrier](../../reader-carrier/README.md#power-tracks):
USB-C, fuse, TVS, then the ring, amplifier and the 3.3 V regulator. The 5 V
track is **1.0 mm** here (1.2 mm on the carrier): at 1 oz copper that carries
about 2.4 A for a 10 °C rise and the full worst case (~2.75 A, everything at
maximum at once, which the firmware's ring cap keeps rare and short) for about
15 °C. The build's width check (`tools/check_widths.py`) traces full-width
copper from the fuse to every load.

**On a computer's USB** (to flash it) the board gets the computer's 5 V
without PD: enough for the ESP32 and an idle ring, not for full brightness.
Flash it with the ring plugged in or not; use the charger for normal running.

## Ordering (JLCPCB)

1. Upload **`fab/magicband-reader-v2-gerbers.zip`** under *Standard PCB/PCBA*.
   JLCPCB should detect a **2-layer board of 46 × 46 mm**. Set:

   | Setting | Value | Why |
   |---|---|---|
   | Base material, Layers | FR-4, 2 | |
   | Dimensions | 46 × 46 mm detected; JLCPCB changes it to **70 × 70** once Standard PCBA is on | Standard PCBA adds edge rails to reach 70 mm: see step 2 |
   | PCB Qty | 5 | The smallest order |
   | Delivery format | Single PCB | No panel, no rails |
   | PCB thickness | 1.6 mm | The housing and the USB-C plug are sized for it |
   | PCB colour | Green (or anything but black or white) | Green is the cheapest and quickest |
   | Silkscreen | White | |
   | Material type | FR4 TG135 | |
   | **Surface finish** | **LeadFree HASL** | Not OSP (the new default): HASL pads stay solderable for longer |
   | Outer copper weight | 1 oz | The power tracks are sized for 1 oz |
   | Via covering | Tented | |
   | Min via hole/diameter | 0.3 mm (0.4/0.45 mm) | The board's smallest via is 0.3 mm drill, 0.5 mm pad |
   | Board outline tolerance | ±0.2 mm (regular) | |
   | Confirm production file | **Yes** (about $1) | You see the final files before production, including where JLCPCB puts the edge rails and tooling holes |
   | Mark on PCB | Remove Mark | Keeps JLCPCB's order number off the board (if it adds a charge, *Order number* is fine: there's room on the back) |
   | Electrical test | Flying probe fully test | |
   | Gold fingers, castellated holes, edge plating, blind slots, UL marking | No | |

2. Turn on **PCB Assembly** and set:

   | Setting | Value | Why |
   |---|---|---|
   | **PCBA type** | **Standard** | JLCPCB places the ESP32-S3 module only with Standard PCBA (its parts and reflow limits), and says so when you pick Economic: choose **Switch**. Standard adds a $25 setup fee and needs 70 × 70 mm, so JLCPCB adds **edge rails** that break off |
   | Assembly side | Top side | Every part is on the top |
   | PCBA Qty | 5 (or 2, the least) | Fewer assembled boards cost less; the rest arrive bare |
   | Tooling holes, fiducials | Added by JLCPCB (on the edge rails) | The board has none of its own. In the production file, check none land on the board itself |
   | **Confirm parts placement** | **Yes** | The new parts' rotations aren't confirmed yet: JLCPCB sends the placement for you to approve before it builds |
   | Stencil storage, fixture storage | No | |
   | Parts selection | By customer (self-service) | The BOM already names every LCSC part |
   | Bake components, board cleaning, conformal coating, flying probe test, function test, photo confirmation, special stencil | No | |
   | Nitrogen reflow soldering | As JLCPCB sets it | |
   | Packaging | Antistatic bubble film | |
   | Solder paste | High temp. | |
   | **Depanel boards and edge rails** | **Yes** if offered for a small fee | The boards arrive at 46 × 46; otherwise snap the rails off along their V-cut |
   | Edge rails | Added by JLCPCB, on the **top and bottom** edges | Not on the left: the USB-C shell sits 0.5 mm past the left edge. Check it in the production file |

   Then upload **`fab/bom.csv`** and **`fab/cpl.csv`**. Leave the stencil off.
   (Economic PCBA would be cheaper, but JLCPCB won't place the ESP32-S3
   module with it.)
3. **Check the placement preview** for every part that can be the wrong way
   round. `cpl.csv` carries the corrections already known from the carrier
   (U1, U2, U3, and U4, the same SOT-23-6 as U3) and moves J1 1.3 mm into the
   board for JLCPCB's model. From the hybrid board's preview (December 2026),
   which shares these parts: U7 a quarter-turn round, and J3 placed by the
   centre of its pins (KiCad's origin is pin 1). The other **new parts have no
   correction yet**: rotate any that's off and note it (it goes in
   `tools/make_fab.py`):
   - **U6** (ESP32 module): antenna end at the **top edge**, over the bare strip.
   - **U7** (amplifier): JLCPCB's pin-1 dot at the corner the board marks.
   - **U5** (regulator): the tab on the big pad.
   - **C5** (1000 µF): the minus stripe away from pad 1.
   - **J2, J4** (JST sockets): the openings facing up, pins on their pads,
     metal tabs on the big side pads.
   - **J3** (push-in terminal): over its three pads, the wire openings facing the **bottom edge**.
   - **SW2**: on its four pads.
4. Every part had an LCSC number in stock in December 2026. Many are
   "extended" parts (JLCPCB charges a small one-off fee per extended part per
   order): a 5-board order is mostly that fee and the module.

## First power-up

1. **Before anything is plugged into it**: look at U4, U3 and D2 the right way
   round, and nothing bridged at U1, U7 or the USB-C pins. Meter **C2's ends**
   (5 V to ground): not a short.
2. Plug in the **charger**, nothing else connected: the **5V OK** LED lights.
   **C2 reads 4.75–5.25 V and C9 3.2–3.4 V.** Over 5.5 V, a flickering LED or
   anything warm: unplug at once.
3. Plug it into a **computer** (Chrome or Edge) and use the web installer's
   **Install the reader (board v2)** (under *Other boards*), not *Install the
   reader*: this build sends its log and the Wi-Fi setup over the ESP32-S3's
   own USB, the only port this board has, and updates from its own manifest.
   The USB shows up as the serial port. If it doesn't, hold **BOOT** while
   plugging in and try again.
4. Add the NFC board, the speaker and the ring one at a time (power off for
   each), running [the checks for every build](../../README.md#checking-a-build-works),
   then pair it in Home Assistant as usual.
5. **Full-load test** as on the carrier: set **LED count**, then the ring at
   full white and a sound at full volume; 5 V at J3 above 4.5 V, nothing more
   than warm after a few minutes.
6. **Regulator temperature, in the box.** U5 drops 5 V to 3.3 V: at the
   ESP32-S3's ~0.5 A peaks that's 0.85 W (on average, with Wi-Fi on, it's
   nearer 0.15–0.25 W). With the board closed in its housing and the reader
   busy for 15 minutes (Wi-Fi and Bluetooth on, a few taps and shows), touch
   or measure U5: up to about 60–70 °C is fine for it. If it's hotter, the next
   revision gets a small buck converter instead of bigger copper.

## How it's made

As the carrier: `tools/netlist.py` is the one source (parts, nets, track
widths); `make_schematic.py`, `make_pcb.py` (placement, the hand-drawn USB-C
fan-out, the amplifier's supply and speaker runs, ground vias in the exposed
pads), Freerouting 1.9.0 for the rest, `check_widths.py` and
`check_netlist.py`, the design-rule check, then `make_fab.py`. `make_v2_fps.py`
draws the push-in terminal and button footprints from their makers' drawings
and a copy of Espressif's module footprint without its 0.2 mm vias. Run it
all with `FREEROUTING=/path/to/freerouting-1.9.0.jar tools/build.sh`.
`magicband-reader-v2.kicad_dru` lets the USB-C fan-out use 0.15 mm spacing.
