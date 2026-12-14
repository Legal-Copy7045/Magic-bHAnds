# MagicBand Reader board v2: factory-made, nothing to solder

Build option 5 of [the ways to build the reader](../README.md). Two small
boards that JLCPCB makes **and assembles**; you plug things in and flash it.

| Board | Size | What it does |
|---|---|---|
| **[Main board](main/)** | 46 × 46 mm | ESP32-S3 module, amplifier, USB-C (power and flashing), sockets for the ring, speaker and NFC board |
| **[NFC board](nfc/)** | 42.7 × 40.4 mm | PN532 and a printed antenna, sits inside the LED ring behind the reader's face |

The original [carrier board](../reader-carrier/) (build 4) is unchanged: it
still takes the dev board and amplifier you already have.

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

## Status

Both boards are routed and pass the design-rule check, with the schematic
matching the copper. Neither has been built. The NFC antenna is new copper
with values copied from a proven module, so it may need tuning on the bench
(the NFC board's README has the procedure, and spare pads for it). Order 5 of
each as a prototype and keep a working reader until they're proven.
