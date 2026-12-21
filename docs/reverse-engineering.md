# Reverse engineering the reference walker

Source: two short clips, `inspo/linkage.mp4` (5.4 s, hand-held, robot lifted and turned over) and
`inspo/linkage-2.mp4` (2 s, walking on carpet). Captioned "3D Printed Jansen Linkage Walker, 3D
printed chains, 2 of em". Stills are in [`frames/`](frames/). Everything below is read from those
frames; nothing was measured on a real part, so sizes are estimates scaled from the TT motor and
the bearings.

## What it is

| | |
| --- | --- |
| ![](frames/04-top-drivetrain.jpg) | ![](frames/02-side-crank-and-post.jpg) |
| Top: motors, couplers, chains, bearings | Side: crank, post, triangles |

- **Chassis.** One open-top tub, about 200 x 65 mm, rounded ends with screw bosses for a lid that
  is not fitted in the video.
- **Motors.** Two yellow TT gearmotors with a shaft out of both sides of the gearbox, one at each
  axle, standing on their narrow edge with the shaft across the tub.
- **Drive.** On each shaft end: an orange printed coupler, a sprocket just inside the wall, a
  ball bearing of about 22 mm outer diameter pressed into the wall, and a crank arm outside. A
  printed roller chain on each side joins the front sprocket to the rear one.
- **Legs.** Four, one per corner. Each is a standard Jansen linkage: two rigid triangular frames
  (orange), bar links (black) and a wide flat foot. The one fixed pivot of each leg is a black
  post that stands off the chassis wall.
- **Electronics.** A single blue board with a knob between the motors: a small PWM speed
  controller. There is no microcontroller and no radio.

## How it works

Each motor shaft carries a crank at both ends, so the left and right cranks of an axle are locked
together. The chains lock the front axle to the rear axle. All four cranks are therefore one
mechanism and the two motors simply add their torque. The knob sets one speed for everything, so
the robot walks in a straight line and cannot steer.

The chains are there for timing, not for power: without them the two motors would drift apart
and the gait would fall out of step.

![The drive unit of our version: two motors, two chains, four cranks](manual/img/fig-drivetrain.png)

A Jansen leg turns the rotation of its crank into a foot path with a long, nearly flat bottom
(the foot on the ground, pushing) and a quick lifted return. One foot is on the ground for about
half a turn. With four legs in two alternating diagonal pairs there are always two feet down,
and the wide feet stop it tipping sideways.

![One leg of our version on a bench, with its foot path from sim/linkage.py](manual/img/fig-linkage.png)

## What we could not tell

- Whether the left and right cranks are 180 degrees apart (they appear to be; a trot needs it).
- The exact scale. The post-to-axle distance looks like about 1.7 bearing diameters, which puts
  the scale near 1 mm per Jansen unit (crank radius about 15 mm).
- How the pivots are made. Orange caps are visible at each joint; they are most likely printed
  pins or screws with printed caps.
- The supply. No battery is visible; it is probably under the tub or the robot is tethered.

## What our version changes, and why

| Change | Reason |
| --- | --- |
| Rear legs are mirrored and reach backward; both motor cans point outward | In the video all four legs face the same way, which needs a tub about 230 mm long once the pivot posts and both motors are inside it. Mirroring the rear legs gives a 194 mm tub that prints in one piece on the Ender-3 V3 KE, puts the feet symmetrically about the centre of mass, and shortens each chain from 46 to 26 links. A mirrored Jansen leg driven the same way still walks the same way, as in Jansen's own paired legs |
| Cranks on one side are parallel instead of opposed | Follows from the mirroring: it is what makes diagonal legs step together. Body bob comes out at 2.2 mm |
| ESP32 and L298N on a deck instead of a knob | App control over BLE with the existing `olivaw-fw` and `olivaw-pilot` |
| 627ZZ bearings in the walls, 623ZZ at the crank pins | From the owned kit. The 627ZZ has the same 22 mm outer diameter as the bearings in the video |
| Bar k is curved | In our layer order the fixed post passes through the plane of bar k, and a straight bar would come within 5.9 mm of the post centre |
| Screws no longer than 20 mm, heat-set inserts everywhere | The owned kits |
| Battery tray under the tub | Keeps the centre of mass low and central |

## Numbers for our version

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
