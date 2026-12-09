# Bill of materials

Version 1: coupled drivetrain, forward and reverse only. Quantities for one robot. Numbers come
from [`params.toml`](params.toml); the fastener counts follow the joints described in
[`cad/FUSION_PROMPT.md`](cad/FUSION_PROMPT.md).

## Already owned

| Part | Qty | Used for | Notes |
| --- | --- | --- | --- |
| TT gearmotor, 1:48, dual shaft | 2 | one per axle | measure the shaft before printing couplers |
| L298N module | 1 | both motors, one channel each | remove the 5V-EN jumper on 3S, feed its 5 V pin from the buck |
| ESP32 DevKit V1 (30 pin, WROOM-32) | 1 | BLE control | one of the three ELEGOO boards; not an S2 Mini, which has no Bluetooth |
| 3S LiPo 2200 mAh, XT60 | 1 | power | about 175 g, the heaviest single item |
| 627ZZ bearing (7 x 22 x 7) | 4 | crank axles, in the chassis walls | from the 68-piece kit |
| 623ZZ bearing (3 x 10 x 4) | 8 | crank pins, two per leg | from the kit |
| M3 heat-set inserts | 52 | see below | from the 600-piece kit |
| M3 button-head screws | 60 | see below | from the 2640-piece kit |
| M3 washers | about 30 | pivots and posts | from the kit |
| Filament: PETG black, PLA+ orange, TPU 95A black | | printed parts | about 400 g in total (CAD estimate: 286 g PETG, 107 g PLA, 6 g TPU) |

Count the kit before printing: the bearing assortment is 68 pieces across six sizes, so there
should be around ten of each. Four 627ZZ and eight 623ZZ are needed. The 693ZZ, 624ZZ, 685ZZ and
687ZZ sizes are not used.

## To buy or find

| Part | Qty | Notes |
| --- | --- | --- |
| 5 V buck module, 2 A or more (LM2596 or MP1584) | 1 | powers the ESP32 and the L298N logic; the car's BOM lists one, a second is needed if that stays on the car |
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
| M3 x 8 | 28 | 12 pivots C, D, F; 8 post flanges; 4 deck; 4 battery tray |
| M3 x 6 | 4 | L298N |
| M3 washer | 24 and spares | one under each pivot, post and crank pin screw head (not on the crank axles) |

The lengths at the pivots follow the CAD, which moved the insert collars (see
`cad/CAD_REPORT.md`, item 6). The totals are unchanged: 52 screws, 52 inserts.

| Heat-set insert M3 | Qty | Where |
| --- | --- | --- |
| Couplers | 4 | crank axle screws |
| Crank arms | 4 | crank pins |
| Pivot posts | 4 | outer screws |
| Chassis wall | 8 | post flanges |
| Bars j, f, k | 16 | pivots C, D, F (12) and E (4) |
| Chassis | 12 | motor clamps (4), deck (4), battery tray (4) |
| Deck | 4 | L298N standoffs |
| Total | 52 | |

Chain pins: 52 lengths of 1.75 mm filament, 10 mm each.

## Printed parts

| Part | Qty | Material |
| --- | --- | --- |
| chassis, deck, battery_tray | 1 each | PETG |
| motor_clamp | 2 | PETG |
| coupler, crank, pivot_post | 4 each | PETG |
| pin_spacer | 12 | PETG |
| chain_link | 52 | PETG |
| bar_k | 2 left + 2 right | PLA+ |
| bar_j, bar_c, bar_f | 4 each (left and right are the same shape) | PLA+ |
| upper_triangle, lower_triangle | 2 left + 2 right each | PLA+ |
| foot_pad | 4 | TPU |

## Mass and torque budget

Estimated all-up mass 824 g (`[mass]` in `params.toml`, with 399 g of printed parts from the CAD
report; the first estimate was 705 g). With that mass `python3 sim/report.py` gives a peak crank
torque of 0.086 N m (assuming half the motor torque is lost in the chain and pivots) against
0.130 N m of stall torque from the two motors at about 5 V: a margin of 1.5.
The stall figure is the commonly quoted 0.8 kgf cm at 6 V and has not been measured on these
motors. If the robot stalls on carpet, the first fix is a lighter pack (a 2S 1000 mAh pack saves
about 110 g and needs the duty cap raised), not a bigger driver.
