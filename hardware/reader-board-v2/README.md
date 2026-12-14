# MagicBand Reader board v2: factory-made, nothing to solder

Build option 5 of [the ways to build the reader](../README.md). Two small
boards that JLCPCB makes **and assembles**; you plug things in and flash it.

| Board | Size | What it does |
|---|---|---|
| **[Main board](main/)** | 46 × 46 mm | ESP32-S3 module, amplifier, USB-C (power and flashing), sockets for the ring, speaker and NFC board |
| **[NFC board](nfc/)** | 42.7 × 40.4 mm | PN532 and a printed antenna, sits inside the LED ring behind the reader's face |
| **[Hybrid board](hybrid/)** (alternative to the main board) | 70 × 38.8 mm | The main board's circuit with two sockets for an ESP32-S3-DevKitC-1 in place of the module, so JLCPCB can build it with the cheaper Economic PCBA. Takes the dev board, the ring, the speaker and a PN532 V3 module (or the NFC board) |

The original [carrier board](../reader-carrier/) (build 4) is unchanged: it
still takes the dev board and amplifier you already have.

The **[hybrid board](hybrid/)** sits between the two: everything of the main
board except the ESP32-S3 module, which JLCPCB places only with Standard PCBA
($25 setup and edge rails). It carries two 1×22 sockets for a DevKitC-1 N16R8
instead (JLCPCB fits them too, or you solder them: two order sets), so the
whole board goes through **Economic PCBA**. It runs the normal reader
firmware (*Install the reader*, flashed over the dev board's own USB), not
the board v2 build.

**The firmware doesn't change**: the main board uses the same ESP32-S3
(N16R8) and the same GPIOs as every other build, and the NFC board the same
PN532 at the same I²C address. Install it from the web installer's
**Install the reader**, over the board's own USB-C.

## What you buy besides the two boards

- A **USB-C PD charger** that offers 5 V 3 A, and a 3 A cable.
- A **JST-PH 2.0 mm 4-pin cable**, plugs both ends, pin 1 to pin 1, 15–30 cm
  (main board to NFC board).
- A **JST-SM 3-pin pigtail** that mates with your ring's plug, **20 AWG**
  wires (it pushes into the main board's terminal).
- The speaker with its JST-PH 2-pin plug (you have it), and the LED ring.
- M3 screws and standoffs: main board, 2 holes; NFC board, 2 holes in the same places as the V3 module's.

## Before you order

- **Assembly:** the main board needs **JLCPCB Standard PCBA**: JLCPCB places
  the ESP32-S3 module only with Standard. That adds a $25 setup fee and edge
  rails to reach 70 × 70 mm, which break off. The NFC board can use the cheaper
  **Economic PCBA** (small boards, single-sided, SMT and through-hole).
- **Check every rotation in JLCPCB's placement preview** and note any
  correction in that board's `tools/make_fab.py`: the parts new on v2 have no
  confirmed correction yet. Main board: U5, U6, U7, C5, J2, J3, J4, SW2. NFC
  board: U1, U2, J1, D1. The NFC socket matters most: turned round it still
  fits but swaps 5 V and ground with SDA and SCL. JLCPCB doesn't power-test
  the boards.
- **In the housing:** the NFC board at least 10 mm from the main board and from
  any metal, and nothing metal at the ESP32's antenna end.

## Status

Both boards are routed and pass the design-rule check, with the schematic
matching the copper. Neither has been built: **prototype only**. Two things
need the prototype to settle:

- **The NFC match.** The loop copies the V3's and carries its values, but the
  model says those values may be well off for it. Compare the read distance
  with a genuine V3 in the same housing; the NFC board's README has the retune
  and the spare pads for it.
- **The 3.3 V regulator's temperature** in the closed housing (main board
  README, first power-up step 6).

Order 5 of each and keep a working reader until they're proven.
