# The first design: how the walker works, and why it is built like this

A tub, two TT gearmotors with a shaft on both sides, four cranks, two printed chains and four legs on Theo Jansen's linkage. The legs' proportions are Jansen's published numbers; layout, sizes and parts were
worked out here, with [`sim/linkage.py`](../sim/linkage.py) and the bearings, screws and motors that were already on the bench.

## How it works

Each motor shaft carries a crank at both ends, so the left and right cranks of an axle are locked
together. The chains lock the front axle to the rear axle. All four cranks are therefore one
mechanism and the two motors simply add their torque. Both motors get the same power, so
the robot walks in a straight line and cannot steer.

The chains are there for timing, not for power: without them the two motors would drift apart
and the gait would fall out of step.

![The drive unit: two motors, two chains, four cranks](manual/img/fig-drivetrain.png)

A Jansen leg turns the rotation of its crank into a foot path with a long, nearly flat bottom
(the foot on the ground, pushing) and a quick lifted return. One foot is on the ground for about
half a turn. With four legs in two alternating diagonal pairs there are always two feet down,
and the wide feet stop it tipping sideways.

![One leg on a bench, with its foot path from sim/linkage.py](manual/img/fig-linkage.png)

## Decisions

| Decision | Reason |
| --- | --- |
| Rear legs are mirrored and reach backward; both motor cans point outward | With all four legs facing the same way the tub has to be about 230 mm long, because the pivot posts and both motors sit inside it. Mirroring the rear legs gives a 194 mm tub that prints in one piece on the Ender-3 V3 KE, puts the feet symmetrically about the centre of mass, and shortens each chain from 46 to 26 links. A mirrored Jansen leg driven the same way still walks the same way, as in Jansen's own paired legs |
| Cranks on one side are parallel | Follows from the mirroring: it is what makes diagonal legs step together. Body bob comes out at 2.2 mm |
| 1 mm per unit of Jansen's numbers | Crank radius 15 mm: the motors turn it with a margin, and every link still has room for an M3 insert |
| ESP32 and L298N on a deck | App control over BLE with the existing `olivaw-fw` and `olivaw-pilot` |
| 627ZZ bearings in the walls, 623ZZ at the crank pins | From the owned kit |
| Bar k is curved | In our layer order the fixed post passes through the plane of bar k, and a straight bar would come within 5.9 mm of the post centre |
| Screws no longer than 20 mm, heat-set inserts everywhere | The owned kits |
| Battery tray under the tub | Keeps the centre of mass low and central |

## Numbers

From `python3 sim/report.py` at scale 1.0:

| | |
| --- | --- |
| Step length (one support period) | 63 mm |
| Travel per crank turn | 126 mm |
| Step height | 22.5 mm |
| Lowest foot below the axle | 91.8 mm |
| Body bob | 2.2 mm |
| Speed at about 120 rpm | about 0.25 m/s |
| Torque margin at 824 g | 1.5 |

The leg at crank angle 0 as a flat drawing is in [`sim/out/leg.svg`](../sim/out/leg.svg); the
figures above draw the same numbers as parts. Their sources are in [`figures/`](figures/).

## Steering, later

Version 1 keeps the coupled drivetrain. The chassis is ready for a version 2 in which each motor
drives one side:

- Front motor keeps its left coupler keyed and gets a right coupler with a round bore that spins
  freely on the shaft stub. The rear motor does the opposite. Each chain then carries one side.
- With only two legs per side, the left and right sides must stay in step when walking straight,
  so each side needs an index sensor: the couplers already have a magnet pocket and the walls a
  hall sensor pocket.
- Firmware then needs a phase lock between the sides, and steers by letting one side slip a
  controlled amount. That is new code on top of `olivaw-drive`.
