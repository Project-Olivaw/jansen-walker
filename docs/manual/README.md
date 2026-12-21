# Jansen Walker: assembly manual

**Juan Manuel Young Hoyos** · [@Youngermaster](https://github.com/Youngermaster) · Project Olivaw

[This robot](https://github.com/Project-Olivaw/jansen-walker) · [Firmware](https://github.com/Project-Olivaw/olivaw-fw) · [App](https://github.com/Project-Olivaw/olivaw-pilot) · [Project Olivaw](https://github.com/Project-Olivaw)

PDF version: [jansen-walker-assembly-manual.pdf](jansen-walker-assembly-manual.pdf)

<p align="center"><img src="img/hero.png" width="640"></p>

A four-leg walker with Jansen-linkage legs, two TT gearmotors and two printed chains. 109 printed pieces, 12 bearings, 52 screws.

## How this manual works

Six small builds, then they go together. Do them in this order.

<p align="center"><img src="img/map.png" width="74%"></p>

|  | Build | What you make |
| --- | --- | --- |
| **A** | Drive unit | 2 motors, 4 couplers, 2 chains |
| **B** | Chassis | bearings, posts, drive unit, cranks |
| **C** | Leg, 4 times | 2 left-hand legs, 2 right-hand legs |
| **D** | Legs on the chassis | the robot can walk by hand |
| **E** | Deck | boards, switch, wiring |
| **F** | Battery | tray, pack, strap |

In every picture the **coloured** parts are the ones you add in that step. **Pale** parts are already there. A blue arrow shows the way a part goes on.

Screws are colour-coded by length in the pictures (real ones are all the same colour):

| Screw | Colour in the pictures |
| --- | --- |
| M3 x 6 | pink |
| M3 x 8 | blue |
| M3 x 12 | green |
| M3 x 16 | yellow |
| M3 x 20 | red |

Yellow cylinders are heat-set inserts, light grey discs are washers.

## How it walks

Each leg is a Jansen linkage: one crank turning a full circle moves the foot along a flat path on the ground and a raised one back. One turn of the crank is one step of 63 mm, and the foot lifts 22.5 mm on the way back. The figure is the front-left leg on a bench, its foot path drawn from `sim/linkage.py`.

<p align="center"><img src="img/fig-linkage.png" width="70%"></p>

The two motors are tied together. Each one turns an axle, and a printed chain on each side links the front axle to the rear one, so all four cranks turn as one. On each axle the left and right cranks point opposite ways; front and rear cranks on the same side point the same way. That puts diagonal legs in step: the robot trots.

<p align="center"><img src="img/fig-drivetrain.png" width="70%"></p>

## Parts

Printed parts. The number is how many you need. Files and print settings: [`hardware/cad/PRINT_ORDER.md`](../../hardware/cad/PRINT_ORDER.md).

| Spool | Parts |
| --- | --- |
| white PETG | chassis, deck, battery tray |
| black PETG | couplers, cranks, pivot posts, pin spacers, chain links, motor clamps |
| orange PLA+ | bars k, j, c, f and both triangles |
| black TPU 95A | foot pads |

| <img src="img/part-chassis.png" width="150"> | <img src="img/part-deck.png" width="150"> | <img src="img/part-battery_tray.png" width="150"> | <img src="img/part-motor_clamp.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** chassis | **1 x** deck | **1 x** battery tray | **2 x** motor clamp |

| <img src="img/part-coupler.png" width="150"> | <img src="img/part-crank.png" width="150"> | <img src="img/part-pivot_post.png" width="150"> | <img src="img/part-pin_spacer.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **4 x** coupler | **4 x** crank | **4 x** pivot post | **12 x** pin spacer |

| <img src="img/part-chain_link.png" width="150"> | <img src="img/part-bar_k_L.png" width="150"> | <img src="img/part-bar_j.png" width="150"> | <img src="img/part-bar_c.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **52 x** chain link | **4 x** bar k | **4 x** bar j | **4 x** bar c |

| <img src="img/part-bar_f.png" width="150"> | <img src="img/part-upper_triangle_L.png" width="150"> | <img src="img/part-lower_triangle_L.png" width="150"> | <img src="img/part-foot_pad.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **4 x** bar f | **4 x** upper triangle | **4 x** lower triangle | **4 x** foot pad |


> Bar k and both triangles come in two hands: print 2 of the `_L` file and 2 of the `_R` file. Bars j, c and f are the same for both hands.

Bought parts.

| <img src="img/part-brg_627.png" width="150"> | <img src="img/part-brg_623.png" width="150"> | <img src="img/part-tt_motor.png" width="150"> | <img src="img/part-l298n.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **4 x** 627ZZ | **8 x** 623ZZ | **2 x** TT motor | **1 x** L298N |

| <img src="img/part-esp32.png" width="150"> | <img src="img/part-buck.png" width="150"> | <img src="img/part-switch.png" width="150"> | <img src="img/part-battery.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** ESP32 | **1 x** 5 V buck | **1 x** switch | **1 x** 3S battery |


| Hardware | Qty | Where |
| --- | --- | --- |
| M3 x 20 | 8 | 4 crank axles, 4 pivot posts |
| M3 x 16 | 4 | 4 crank pins |
| M3 x 12 | 8 | 4 pivots E, 4 motor clamp screws |
| M3 x 8 | 28 | 12 pivots C, D, F; 8 post flanges; 4 deck; 4 battery tray |
| M3 x 6 | 4 | L298N |
| M3 washer | 24 | 6 per leg |
| M3 heat-set insert | 52 | see Inserts |
| 1.75 mm filament | 52 x 10 mm | chain pins |
| 20 mm hook-and-loop strap | 1 | battery |

Tools: 2 mm hex key, soldering iron for the inserts and the wiring, multimeter (to set the buck to 5.0 V), wire stripper, calipers, flush cutters, a small vice or clamp.

## Fit tests

Three small prints that tell you if your printer makes holes the right size, before you print 109 pieces that depend on them. Nothing else gets built onto them: test, write down the result, keep them.

### T1  Bearing seats  (`fit_bearing`, PETG)

**You need:** 1 x 627ZZ, 1 x 623ZZ

<p align="center"><img src="img/fit-bearing.png" width="640"></p>

Push the 627ZZ into the upright square and the 623ZZ into the flat ring. Use your thumb, square to the hole. If it needs more, squeeze it in a vice with something flat on the **outer** ring. Never hammer.

> **Good:** it goes in with a firm push and stops flush against the lip. It does not fall out when you shake the piece. The inner ring still spins freely with a finger. No cracks or white marks in the plastic. A tight bearing that stays put is the result you want.

| If | Then | Change in `walker_params.py` |
| --- | --- | --- |
| it drops in, falls out, or the outer ring turns in the seat | too loose | `press` from 0.05 to 0.10 (then 0.15) |
| it will not go in by vice, the plastic cracks, or the bearing feels rough afterwards | too tight | `press` from 0.05 to 0.00 |

> Why the big seat stands upright: in the chassis it prints the same way, with its axis lying down, so the hole comes out very slightly oval. The test piece copies that. To get a bearing back out, push it from behind through the small hole.

### T2  Motor shaft socket  (`fit_shaft`, PETG)

**You need:** 1 x TT motor

<p align="center"><img src="img/fit-shaft.png" width="640"></p>

Push the top of the piece (the hole with two flats) onto the TT motor shaft. The bottom hole is for the key of a printed crank: try that once the first crank is printed.

> **Good:** it pushes on by hand and you cannot twist it on the shaft. No wobble.

| If | Then | Change |
| --- | --- | --- |
| it rocks or twists on the shaft | too loose | `fit` from 0.15 to 0.10 |
| it will not go on by hand | too tight | `fit` from 0.15 to 0.20 |

### T3  A leg pivot  (`fit_pivot`, PLA, two pieces)

**You need:** 1 x M3 insert, 1 x M3 washer, 1 x M3 x 8 (blue)

<p align="center"><img src="img/fit-pivot-2.png" width="640"></p>

Melt the insert into the piece with the pin, from its flat face, until it is flush. Put the ring piece on the pin with its wide recess down. Add the washer and the screw and tighten.

> **Good:** with the screw tight the ring still turns freely, and it does not rock from side to side.

| If | Then | Change |
| --- | --- | --- |
| the ring locks when you tighten the screw | pin too short | `pivot_play` from 0.2 to 0.3 |
| the ring is stiff even without the screw | hole too small | `pivot_bore` from 6.3 to 6.4 |
| the ring rocks or rattles | hole too big | `pivot_bore` from 6.3 to 6.2 |

> After changing a number: rebuild and re-export ([`hardware/cad/README.md`](../../hardware/cad/README.md)), then reprint only the test piece that failed.

## Inserts

52 M3 heat-set inserts. Set them all before you build. Soldering iron at about 220 C for PLA and 240 C for PETG, push straight and slowly, stop when the insert is flush.

| <img src="img/ins-bar-j.png" width="260"> | <img src="img/ins-bar-f.png" width="260"> | <img src="img/ins-bar-k.png" width="260"> |
| :---: | :---: | :---: |
| **bar j: 1, flat face, x 4** | **bar f: 2, flat face, x 4** | **bar k: 1, flat face, x 4** |

| <img src="img/ins-crank.png" width="260"> | <img src="img/ins-coupler.png" width="260"> | <img src="img/ins-post.png" width="260"> |
| :---: | :---: | :---: |
| **crank: 1, arrow face, x 4** | **coupler: 1, inside the key socket, x 4** | **post: 1, flange end, 1.5 mm below flush, x 4** |

| <img src="img/ins-chassis-top.png" width="390"> | <img src="img/ins-chassis-under.png" width="390"> |
| :---: | :---: |
| **chassis: 4 deck, 4 motor clamp, 4 post holes on each side wall** | **chassis, underside: 4 battery tray** |

| <img src="img/ins-deck.png" width="780"> |
| :---: |
| **deck: 4 for the L298N** |

| Part | Each | Parts | Inserts |
| --- | --- | --- | --- |
| bar j | 1 | 4 | 4 |
| bar f | 2 | 4 | 8 |
| bar k | 1 | 4 | 4 |
| crank | 1 | 4 | 4 |
| coupler | 1 | 4 | 4 |
| pivot post | 1 | 4 | 4 |
| chassis | 20 | 1 | 20 |
| deck | 4 | 1 | 4 |
| **Total** |  |  | **52** |

## A  Drive unit

### A1  Couplers on a motor  (x 2)

**You need:** 1 x TT motor, 2 x coupler

<p align="center"><img src="img/a1.png" width="640"></p>

Push a coupler onto each end of the shaft.

### A2  Two chains  (x 2)

**You need:** 26 x chain link, 26 x filament pin

<p align="center"><img src="img/a2.png" width="640"></p>

Join 26 links with filament pins. Leave each chain open for now.

### A3  Close the chains

<p align="center"><img src="img/a3.png" width="640"></p>

Lay the motors 64 mm apart, shaft to shaft, cans pointing out. Turn every sprocket so its dot is up. Wrap each chain round two sprockets and push in the last pin.

## B  Chassis

### B1  Bearings

**You need:** 4 x 627ZZ

<p align="center"><img src="img/b1.png" width="640"></p>

Press them in from the inside until they stop.

### B2  Pivot posts  (both sides)

**You need:** 4 x pivot post, 8 x M3 x 8 (blue)

<p align="center"><img src="img/b2.png" width="640"></p>

Flange into the pocket in the wall. Two screws each, no washers.

### B3  Drive unit in

<p align="center"><img src="img/b3.png" width="640"></p>

Lower the drive unit into the tub. Squeeze each pair of couplers towards its motor so they pass between the bearings.

### B4  Motor clamps

**You need:** 2 x motor clamp, 4 x M3 x 12 (green)

<p align="center"><img src="img/b4.png" width="640"></p>

One clamp over each gearbox.

### B5  Cranks  (both sides)

**You need:** 4 x crank, 4 x M3 x 20 (red)

<p align="center"><img src="img/b5.png" width="640"></p>

Sleeve through the bearing, key into the coupler, screw through the crank. No washer.

### B6  Check the timing

<p align="center"><img src="img/b6.png" width="640"></p>

Seen from above: left cranks point back, right cranks point forward. If a crank is wrong, take it off and put it back half a turn round.

## C  Leg

Build four: two left-hand legs from the `_L` parts and two right-hand legs from the `_R` parts. The pictures show a left-hand leg. A right-hand leg is its mirror image.

### C1  Bearings

**You need:** 1 x bar k, 1 x bar j, 2 x 623ZZ

<p align="center"><img src="img/c1.png" width="640"></p>

Press a 623ZZ into the big eye of bar k and of bar j.

### C2  Bar c on bar k

**You need:** 1 x bar c

<p align="center"><img src="img/c2.png" width="640"></p>

Bar k with its pin up. Bar c goes on the pin, recess down.

### C3  Lower triangle

**You need:** 1 x bar f, 1 x lower triangle, 2 x M3 washer, 1 x M3 x 12 (green), 1 x M3 x 8 (blue)

<p align="center"><img src="img/c3.png" width="640"></p>

Lay bar f beside, pins up. The triangle goes on pin E and on one pin of bar f, recesses down. Long screw at E, short screw at F.

### C4  Upper triangle

**You need:** 1 x upper triangle, 2 x M3 washer, 2 x M3 x 8 (blue)

<p align="center"><img src="img/c4.png" width="640"></p>

Bar j beside, pin up. The triangle goes on the free pin of bar f and on the pin of bar j.

### C5  Foot pad

**You need:** 1 x foot pad

<p align="center"><img src="img/c5.png" width="640"></p>

Slide the pad onto the foot rail.

| <img src="img/c6-L.png" width="390"> | <img src="img/c6-R.png" width="390"> |
| :---: | :---: |
| **left-hand leg: make 2** | **right-hand leg: make 2** |

> **Check:** tighten every screw fully, then fold the leg by hand. Every joint must turn freely. The screw clamps the pin, not the moving part.

## D  Legs on the chassis

### D1  Leg on the post

<p align="center"><img src="img/d1.png" width="640"></p>

Slide the free ends of bar c and the upper triangle onto the post.

### D2  Post screw

**You need:** 1 x M3 washer, 1 x M3 x 20 (red)

<p align="center"><img src="img/d2.png" width="640"></p>

Washer, then the screw into the end of the post.

### D3  Crank pin

**You need:** 3 x pin spacer, 1 x M3 washer, 1 x M3 x 16 (yellow)

<p align="center"><img src="img/d3.png" width="640"></p>

Stack in this order, then screw into the crank. Do not leave out the washer.

### D4  All four legs  (x 4)

<p align="center"><img src="img/d4.png" width="640"></p>

Left-hand legs (L) go front-left and rear-right. Right-hand legs (R) go front-right and rear-left.

> **Check:** turn one crank slowly by hand through a full turn. All four legs move together and nothing rubs. Diagonal legs move as a pair.

## E  Deck

### E1  Boards

**You need:** 1 x deck, 1 x L298N, 4 x M3 x 6 (pink), 1 x ESP32, 1 x 5 V buck, 1 x switch

<p align="center"><img src="img/e1.png" width="640"></p>

L298N on its four standoffs. ESP32 and buck click into their clips, ESP32 pins up. Switch into its cut-out.

> The deck's buck clip is drawn for a 43 x 21 mm LM2596 board. The MP1584EN buck from the parts box is 22 x 17 mm and does not click in: hold it in the clip with double-sided foam tape.

Wire it before the deck goes on. The figure shows every wire with the boards laid out on a bench; the 1000 uF capacitor is left out of it.

<p align="center"><img src="img/fig-wiring.png" width="86%"></p>

Power:

| From | To |
| --- | --- |
| Battery + | switch, then L298N `12V` and buck `IN+` |
| Battery - | L298N `GND`, buck `IN-`, ESP32 `GND` (all grounds together) |
| Buck `OUT+` (measure 5.0 V first) | ESP32 `VIN` and L298N `5V`. Remove the L298N 5V-EN jumper |
| 1000 uF capacitor | across L298N `12V` and `GND`, stripe to `GND` |
| Front motor | L298N `OUT1`, `OUT2` |
| Rear motor | L298N `OUT3`, `OUT4` |

Signals:

| ESP32 | L298N | ESP32 | L298N |
| --- | --- | --- | --- |
| GPIO 22 | `ENA` | GPIO 23 | `ENB` |
| GPIO 16 | `IN1` | GPIO 18 | `IN3` |
| GPIO 17 | `IN2` | GPIO 19 | `IN4` |

> Take the two jumpers off `ENA` and `ENB`. Battery voltage sensing on GPIO 34 (100 k and 22 k divider) is optional and is the same as on the Olivaw car.

### E2  Deck on

**You need:** 4 x M3 x 8 (blue)

<p align="center"><img src="img/e2.png" width="640"></p>

Motor wires up to the L298N, then four screws in the corners.

## F  Battery

### F1  Battery tray

**You need:** 1 x battery tray, 4 x M3 x 8 (blue)

<p align="center"><img src="img/f1.png" width="640"></p>

Robot on its back. Four screws.

### F2  Battery

**You need:** 1 x 3S battery

<p align="center"><img src="img/f2.png" width="640"></p>

Thread the strap through the two slots in the tray floor. Slide the pack in from the rear and close the strap.

## First run

Firmware: [olivaw-fw](https://github.com/Project-Olivaw/olivaw-fw), unchanged. App: [olivaw-pilot](https://github.com/Project-Olivaw/olivaw-pilot).

| Step | Do | Expect |
| --- | --- | --- |
| 1 | Put the robot on a box so the feet hang free. Switch on | ESP32 LED on, nothing moves |
| 2 | Connect with the app. Both sticks forward, gently, the same amount | the legs walk forward |
| 3 | Put it on the floor. Both sticks forward | it trots: diagonal legs together |

| If | Fix |
| --- | --- |
| the motors hum and the legs do not move | the motors fight each other: swap the two wires of **one** motor at the L298N |
| it walks backward | swap the wires of **both** motors |
| one leg is out of step | that crank is half a turn off: see B6 |
| a chain clicks or jumps | chain too loose or dots not aligned: see A3 |
| it stalls on carpet | too heavy for the motors: try a lighter battery |

> **Warning.** Always move both sticks together. Unequal commands make the two motors pull against each other through the chains. Keep the 55 percent power limit of the firmware on a 3S pack, and keep a cell alarm on the battery.

## About this manual

The pictures are drawn from `hardware/cad/model/walker-assembly.step` by the scripts in [`tools/`](tools/); the text lives in `tools/content_a.py` and `tools/content_b.py`. To rebuild everything after a CAD change, run `./build.sh` in this folder.
