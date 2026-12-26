# Bill of materials

Version 1: coupled drivetrain, forward and reverse only. Quantities for one robot. Numbers come
from [`params.toml`](params.toml); the fastener counts follow the joints described in
[`cad/FUSION_PROMPT.md`](cad/FUSION_PROMPT.md).

## Already owned

| Part | Qty | Used for | Notes |
| --- | --- | --- | --- |
| TT gearmotor, 1:48, dual shaft | 2 | one per axle | the pair on the Olivaw car; measure the shaft before printing couplers |
| L298N module | 1 | both motors, one channel each | on the Olivaw car; remove the 5V-EN jumper on 3S, feed its 5 V pin from the buck |
| ESP32 DevKit V1 (30 pin, WROOM-32) | 1 | BLE control | one of the three ELEGOO boards; not an S2 Mini, which has no Bluetooth |
| 5 V buck, MP1584EN fixed 5 V, 3 A | 1 | ESP32 and L298N logic | one of the five on the bench; 22 x 17 mm, so it does not fit the deck clip drawn for a 43 x 21 mm LM2596 (tape it) |
| 627ZZ bearing (7 x 22 x 7) | 4 | crank axles, in the chassis walls | from the 68-piece kit |
| 623ZZ bearing (3 x 10 x 4) | 8 | crank pins, two per leg | from the kit |
| M3 heat-set inserts | 58 | see below | from the 600-piece kit (52 for the mechanism, 6 for the hull) |
| M3 button-head screws | 62 | see below | from the 2640-piece kit (52 for the mechanism, 10 for the hull) |
| M3 washers | about 30 | pivots and posts | from the kit |
| Filament: PETG black 2 kg, PLA+ orange 1 kg, TPU 95A black 1 kg; ELEGOO PLA+ white, black, ice blue and yellow | | every printed part | see [Printed parts](#printed-parts); about 404 g in total with the Vanguard hull (an estimate: nothing has been printed or weighed) |

## Optional: voice and eye

Run by `olivaw-fw` with `--features voice,eyes`; wiring in the manual, step E1. Compiled, never
flashed or heard.

| Part | Qty | Used for | Notes |
| --- | --- | --- | --- |
| KY-006 passive buzzer module | 1 owned | the voice, GPIO 4 | in the tail's card guides; element type and pinout `[measure]` (use `S` and `-`) |
| Bare passive buzzer 12085, 16 ohm | 5 owned | spares or instead of the KY-006 | magnetic, about 16 ohm `[measure]`: needs the transistor stage and the diode |
| NPN transistor (2N2222, S8050 or BC337) | 1 | buzzer driver | to find |
| 1N4148 diode | 1 | across a magnetic buzzer | to find |
| Resistors 1 kOhm, 10 kOhm, 33 Ohm; capacitor 10 uF | 1 each | buzzer driver: base, base pull-down, series, decoupling | to find |
| 0.96 inch OLED, SSD1306, I2C, 128 x 64 | 1, none free | the eye, I2C0 on GPIO 32 / 33, address 0x3C | six are owned, all planned for other robots: buy one or take one of those. Controller (SSD1306 or SH1106) `[measure]`; no pin header; three M2 x 3 self-tapping screws |
| GY-6500 board (MPU-6500) | 1 | motion sensor for recordings, I2C1 on GPIO 21 / 26 | optional; no holder in the CAD, taped on the deck; feature `twin` |
| Braided sleeve, 4 mm | 10 cm | round the display's four wires | optional; the hull's mass budget counts it in every build (1 g) |
| Steel: screws, nuts or washers | 6 g, or 2 g with the buzzer | in the tail box, balances the display | only with the display and without the speaker |
| PAM8403 amplifier module | 1 owned | the full voice, later | not driven yet: the car firmware has only the buzzer back end |
| Speaker | 1 owned | the full voice, later | for the speaker box; size `[measure]` |

## In transit

| Part | Qty | Used for | Notes |
| --- | --- | --- | --- |
| OVONIC 3S LiPo 2200 mAh 95C, XT60 | 1 of 2 | power | LiHV, 3.8 V a cell nominal: charge it as LiHV. Until it arrives the car's 3S 3300 mAh pack works, but it is heavier |
| ELEGOO Rapid PETG white, 2 kg x 2 | | not needed by the walker any more | delivered 24 December 2026; the Vanguard hull prints the structure (keel, deck, tray) in black PETG and the armour in white PLA+ |

Count the kit before printing: the bearing assortment is 68 pieces across six sizes, so there
should be around ten of each. Four 627ZZ and eight 623ZZ are needed. The 693ZZ, 624ZZ, 685ZZ and
687ZZ sizes are not used.

## To buy or find

| Part | Qty | Notes |
| --- | --- | --- |
| Electrolytic capacitor, 1000 uF, 16 V or more | 1 | across the L298N supply |
| Resistors 100 kOhm and 22 kOhm, capacitor 100 nF | 1 each | battery divider to GPIO34, same as the car |
| Rocker switch, 20 x 13 mm cut-out, 3 A or more | 1 | in the battery lead |
| XT60 pigtail | 1 | |
| Hook-and-loop strap, 20 mm | 1 | battery tray |
| 3S cell alarm | 1 | on the balance lead, always |

## Motor driver: which one

| Driver | Fits TT motors | Verdict |
| --- | --- | --- |
| L298N | Yes. 2 A per channel against a 2 to 3 A stall, with about 2 V lost in the bridge | Use it. Owned, and `olivaw-fw` already drives it on the same pins. The voltage drop helps here: with 3S and the 55 percent duty cap the motors see about 5 V |
| TB6612FNG or DRV8833 | Yes. About 1.2 A continuous per channel, almost no drop, a fifth of the size | The better part if one is ever bought: cooler, lighter, fits inside the tub. The `Motors` trait in `olivaw-drive` was written to allow the swap |
| BTS7960 | No | 43 A half-bridge pair, one module per motor, each bigger than the L298N, together about 130 g. Nothing here draws more than 3 A. Keep it for a robot with 12 V 5 A motors |

## Microcontroller

The ESP32 DevKit V1. It is the board `olivaw-fw` targets, so the existing firmware and the
`olivaw-pilot` app work without changes: both motors receive the same command, giving forward and
reverse. The ESP32-S2 Mini boards cannot be used with that firmware because the S2 has Wi-Fi only.

## Fasteners

| Screw | Qty | Where |
| --- | --- | --- |
| M3 x 20 | 8 | 4 crank axles (crank into coupler), 4 pivot posts (outer end) |
| M3 x 16 | 4 | 4 crank pins |
| M3 x 12 | 8 | 4 pivots E; 4 motor clamp screws |
| M3 x 8 | 34 | 12 pivots C, D, F; 8 post flanges; 4 deck (until the hull goes on); 4 battery tray; hull: 2 chin to keel, 2 head to chin, 2 spine (through the roofs) |
| M3 x 12 | 4 more | hull: the 4 deck screws again, through the masses' 4 mm feet (the deck's M3 x 8 come out) |
| M3 x 6 | 4 | L298N |
| M3 washer | 24 and spares | one under each pivot, post and crank pin screw head (not on the crank axles) |
| M3 x 6, each with an M3 washer | 2 | optional: the tail box's lid, into the rear mass's bosses (printed holes). Without the washer they are 0.4 mm too long |
| M2 x 3 self-tapping | 3 | optional: the 0.96 inch display, into the head's posts (hot glue on the fourth). M2 x 5 comes out through the face |

The lengths at the pivots follow the CAD, which moved the insert collars (see
`cad/CAD_REPORT.md`, item 6). The mechanism takes 52 screws and 52 inserts; the Vanguard hull adds
six of each, and four M3 x 12 that replace the deck's M3 x 8 when the masses go on.

| Heat-set insert M3 | Qty | Where |
| --- | --- | --- |
| Couplers | 4 | crank axle screws |
| Crank arms | 4 | crank pins |
| Pivot posts | 4 | outer screws |
| Chassis wall | 8 | post flanges |
| Bars j, f, k | 16 | pivots C, D, F (12) and E (4) |
| Chassis | 12 | motor clamps (4), deck (4), battery tray (4) |
| Deck | 4 | L298N standoffs |
| Hull: keel front wall | 2 | chin (pressed from outside, into the front face) |
| Hull: head rail | 2 | head to chin |
| Hull: spine beam | 2 | spine to the front and rear roofs |
| Total | 58 | |

Chain pins: 52 lengths of 1.75 mm filament, 10 mm each.

## Printed parts

The spools follow the Olivaw colours: white armour, orange legs and accents, black structure,
drive parts and feet. The ready OrcaSlicer beds, with the slicer's grams and times, are in
[`print/PRINT.md`](print/PRINT.md); the grams below are the CAD's estimates. Every hull piece also
slices without supports and without a warning (`cad/hull/slicecheck.py`); none has been printed yet.

| Colour | Spool | About | What |
| --- | --- | --- | --- |
| White | ELEGOO PLA+ white | 49 g | the Vanguard armour: front and rear masses, head; the name and model plates (pause at 1.6 mm, swap to orange for the letters) |
| Orange | ELEGOO PLA+ orange | 85 g | legs (bar_k, bar_j, bar_c, bar_f, triangles), the chevron and pinstripe inlays |
| Black | PETG black and ELEGOO PLA+ black | 263 g | keel and deck (replace the Fusion chassis and deck), battery tray, spacer, motor clamps, drive, chain; spine, chin, mast, bezel, caps, small inlays (+ 7 g for the optional tail box: speaker or steel) |
| Ice blue | ELEGOO matte PLA | 0.8 g | the blank eye lens (left out when the display is fitted) |
| Yellow | ELEGOO matte PLA | under 0.1 g | status window, hazard inlay |
| TPU | black TPU 95A | 5.6 g | foot pads |

The Fusion `chassis` and `deck` (in `cad/stl/1-body/`) are not printed: `hull_keel` and
`hull_deck` carry every one of their keep zones and replace them.

## Mass and torque budget

Estimated all-up mass 824 g (`[mass]` in `params.toml`, with 399 g of printed parts from the CAD
report; the first estimate was 705 g). With that mass `python3 sim/report.py` gives a peak crank
torque of 0.086 N m (assuming half the motor torque is lost in the chain and pivots) against
0.130 N m of stall torque from the two motors at about 5 V: a margin of 1.5.
The stall figure is the commonly quoted 0.8 kgf cm at 6 V and has not been measured on these
motors. If the robot stalls on carpet, the first fix is a lighter pack (a 2S 1000 mAh pack saves
about 110 g and needs the duty cap raised), not a bigger driver.

With the Vanguard hull (net +78.5 g over the Fusion chassis and deck) the estimate is about 902 g
and `torque_report()` gives a margin of 1.385; with the buzzer 1.380, with the full voice 1.361,
with the eye display and its 6 g ballast 1.353. All of them estimates, none weighed: see
[`../docs/design/2026-12-stage-b-vanguard.md`](../docs/design/2026-12-stage-b-vanguard.md).
