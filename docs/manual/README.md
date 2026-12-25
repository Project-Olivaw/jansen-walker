# P.O.T.R.O.: assembly manual

**Juan Manuel Young Hoyos** · [@Youngermaster](https://github.com/Youngermaster) · Project Olivaw

[This robot](https://github.com/Project-Olivaw/potro) · [Firmware](https://github.com/Project-Olivaw/olivaw-fw) · [App](https://github.com/Project-Olivaw/olivaw-pilot) · [Project Olivaw](https://github.com/Project-Olivaw)

PDF version: [potro-assembly-manual.pdf](potro-assembly-manual.pdf)

<p align="center"><img src="img/hero.png" width="640"></p>

POTRO is a four-leg walker with Jansen-linkage legs, two TT gearmotors, two printed chains and the Vanguard hull. 128 printed pieces, 12 bearings, 58 screws.

## How this manual works

Seven small builds, then they go together. Do them in this order.

<p align="center"><img src="img/map.png" width="74%"></p>

|  | Build | What you make |
| --- | --- | --- |
| **A** | Drive unit | 2 motors, 4 couplers, 2 chains |
| **B** | Keel | bearings, posts, drive unit, cranks |
| **C** | Leg, 4 times | 2 left-hand legs, 2 right-hand legs |
| **D** | Legs on the chassis | the robot can walk by hand |
| **E** | Deck | boards, switch, wiring |
| **F** | Battery | tray, spacer, pack, strap |
| **G** | Hull | chin, head, two masses, spine, livery (after the first run) |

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

The two motors are tied together. Each one turns an axle, and a printed chain on each side links the front axle to the rear one, so all four cranks turn as one. On each axle the left and right cranks point opposite ways; the rear cranks run one tooth of the sprocket behind the front ones. Diagonal legs step almost together: the robot trots, and its feet slide less than with the axles exactly in step.

<p align="center"><img src="img/fig-drivetrain.png" width="70%"></p>

## Parts

Printed parts. The number is how many you need. Ready beds for OrcaSlicer, in printing order: [`hardware/print/`](../../hardware/print/PRINT.md). Only the coupler needs supports. The keel and the deck replace the Fusion chassis and deck: do not print `chassis.stl` or `deck.stl`.

| Spool | Parts |
| --- | --- |
| black PETG | keel, deck, battery tray, battery spacer, chin, couplers, cranks, pivot posts, pin spacers, chain links, motor clamps |
| white PLA+ | front and rear mass, head, name and model plates (letters in orange) |
| black PLA+ | spine, mast, eye bezel, caps, small inlays |
| orange PLA+ | bars k, j, c, f, both triangles, chevron and pinstripe inlays |
| ice blue and yellow PLA | eye lens, status window, hazard inlay |
| black TPU 95A | foot pads |

| <img src="img/part-hull_keel.png" width="150"> | <img src="img/part-hull_deck.png" width="150"> | <img src="img/part-battery_tray.png" width="150"> | <img src="img/part-hull_battery_spacer.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** keel | **1 x** deck | **1 x** battery tray | **1 x** battery spacer |

| <img src="img/part-motor_clamp.png" width="150"> | <img src="img/part-coupler.png" width="150"> | <img src="img/part-crank.png" width="150"> | <img src="img/part-pivot_post.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **2 x** motor clamp | **4 x** coupler | **4 x** crank | **4 x** pivot post |

| <img src="img/part-pin_spacer.png" width="150"> | <img src="img/part-chain_link.png" width="150"> | <img src="img/part-bar_k_L.png" width="150"> | <img src="img/part-bar_j.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **12 x** pin spacer | **52 x** chain link | **4 x** bar k | **4 x** bar j |

| <img src="img/part-bar_c.png" width="150"> | <img src="img/part-bar_f.png" width="150"> | <img src="img/part-upper_triangle_L.png" width="150"> | <img src="img/part-lower_triangle_L.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **4 x** bar c | **4 x** bar f | **4 x** upper triangle | **4 x** lower triangle |

| <img src="img/part-foot_pad.png" width="150"> |
| :---: |
| **4 x** foot pad |


| <img src="img/part-hull_front.png" width="150"> | <img src="img/part-hull_rear.png" width="150"> | <img src="img/part-hull_spine.png" width="150"> | <img src="img/part-hull_head.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** front mass | **1 x** rear mass | **1 x** spine | **1 x** head |

| <img src="img/part-hull_chin.png" width="150"> | <img src="img/part-hull_mast.png" width="150"> |
| :---: | :---: |
| **1 x** chin | **1 x** mast |


> The hull also has small pieces: four caps (one print), the eye bezel, the eye lens, the status window, the name and model plates and six thin inlays. They are in the print list; steps G2, G5 and G6 show where they go.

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
| M3 x 12 | 12 | 4 pivots E, 4 motor clamp screws, 4 deck screws through the masses |
| M3 x 8 | 34 | 12 pivots C, D, F; 8 post flanges; 4 deck (until G); 4 battery tray; 2 chin, 2 head, 2 spine |
| M3 x 6 | 4 | L298N |
| M3 washer | 24 | 6 per leg |
| M3 heat-set insert | 58 | see Inserts |
| 1.75 mm filament | 52 x 10 mm | chain pins |
| 20 mm hook-and-loop strap | 1 | battery |

| Optional: voice and eye | Qty | Where |
| --- | --- | --- |
| Passive buzzer (KY-006 module or a bare 12085) | 1 | tail, under the rear roof; wiring in E1 |
| NPN transistor (2N2222, S8050 or BC337), 1N4148 diode | 1 each | the buzzer's driver stage |
| Resistors 1 kOhm, 10 kOhm, 33 Ohm; capacitor 10 uF | 1 each | the buzzer's driver stage |
| 0.96 inch OLED, SSD1306, I2C | 1 | the eye, behind the head's window (G2) |
| M2 x 5 self-tapping | 4 | the eye display |

Tools: 2 mm hex key, soldering iron for the inserts and the wiring, multimeter (to set the buck to 5.0 V), wire stripper, calipers, flush cutters, a small vice or clamp.

## Fit tests

Three small prints and one bar j tell you if your printer makes holes the right size, before you print the pieces that depend on them. The test pieces are not built into the robot: test, write down the result, keep them. The bar j is a real part.

### T1  Bearing seats  (`fit_bearing`, PETG, and the first bar j, PLA)

**You need:** 1 x 627ZZ, 1 x 623ZZ, 1 x bar j

<p align="center"><img src="img/fit-bearing.png" width="640"></p>

Push the 627ZZ into the upright piece, a corner of the keel, and the 623ZZ into the big eye of the bar. Use your thumb, square to the hole. If it needs more, squeeze it in a vice with something flat on the **outer** ring. Never hammer.

> **Good:** it goes in with a firm push. The big one stops at the lip, the small one is flush on both sides. It does not fall out when you shake the piece. The inner ring still spins freely with a finger. No cracks or white marks in the plastic. A tight bearing that stays put is the result you want.

| If | Then | Change in `hardware/params.toml` |
| --- | --- | --- |
| it drops in, falls out, or the outer ring turns in the seat | too loose: a drop of glue on the outer ring only saves this piece | 0.05 off `axle_seat_mm` (627ZZ) or `crank_pin_seat_mm` (623ZZ) |
| it will not go in by vice, the plastic cracks, or the bearing feels rough afterwards | too tight | add 0.05 to the same number |

Then run `hardware/cad/seats.sh`: it renews the keel, the bars and the print files.

> The big seat, 22.25 mm in the model, was measured on a print: 22.10 did not go in. A hole that prints on its side is cut into steps by the layers and loses about one layer height, so it needs that much more. The small seat, 10.30 mm, prints flat. On a print 10.10 did not go in, 10.25 was tight and 10.40 loose; 10.30 lies between them. To get the big bearing back out, push it from behind through the small hole.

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

<p align="center"><img src="img/fit-pivot.png" width="640"></p>

**1.** Melt the insert into the piece with the pin, from its flat face, until it is flush. **2.** Turn the piece over. Put the ring piece on the pin with its wide recess down. Add the washer, then the screw from this side, and tighten until its head sits on the washer and the washer on the pin.

> The two pieces do not snap together: the pin is 6.0 mm and the hole 6.3 mm, so that the leg turns with little friction. Without the insert the screw has nothing to hold and falls out. Without the washer the ring slips off over the screw's head, which is smaller than the hole.

> **Good:** with the screw tight the ring still turns freely. A little play is normal: the far end of the ring piece moves up and down by up to half a millimetre.

> **Is the screw really down?** Look from the side: no light between the head and the washer, and a slit of about 0.5 mm between the two pieces. If it stops early, the insert has pushed melted plastic into the hole. Take the screw out, turn an M3 x 20 through the insert from the flat face to push the plastic out, and try again.

| If | Then | Change |
| --- | --- | --- |
| the ring locks when you tighten the screw | pin too short | `pivot_play` from 0.2 to 0.3 |
| the ring is stiff even without the screw | hole too small | `pivot_bore` from 6.3 to 6.4 |
| the ring rocks more than that, with the screw tight | hole too big | `pivot_bore` from 6.3 to 6.2 |

> After changing `fit`, `pivot_play` or `pivot_bore`: rebuild and re-export ([`hardware/cad/README.md`](../../hardware/cad/README.md)). Reprint only the test piece that failed.

## Inserts

58 M3 heat-set inserts. Set them all before you build. Soldering iron at about 220 C for PLA and 240 C for PETG, push straight and slowly, stop when the insert is flush.

| <img src="img/ins-bar-j.png" width="260"> | <img src="img/ins-bar-f.png" width="260"> | <img src="img/ins-bar-k.png" width="260"> |
| :---: | :---: | :---: |
| **bar j: 1, flat face, x 4** | **bar f: 2, flat face, x 4** | **bar k: 1, flat face, x 4** |

| <img src="img/ins-crank.png" width="260"> | <img src="img/ins-coupler.png" width="260"> | <img src="img/ins-post.png" width="260"> |
| :---: | :---: | :---: |
| **crank: 1, arrow face, x 4** | **coupler: 1, inside the key socket, x 4** | **post: 1, flange end, 1.5 mm below flush, x 4** |

| <img src="img/ins-chassis-top.png" width="390"> | <img src="img/ins-chassis-under.png" width="390"> |
| :---: | :---: |
| **keel: 4 deck, 4 motor clamp, 4 post holes on each side wall** | **keel, underside: 4 battery tray** |

| <img src="img/ins-keel-chin.png" width="390"> | <img src="img/ins-deck.png" width="390"> |
| :---: | :---: |
| **keel, front face: 2 for the chin** | **deck: 4 for the L298N** |

| <img src="img/ins-head.png" width="390"> | <img src="img/ins-spine.png" width="390"> |
| :---: | :---: |
| **head: 2 in the rail, from below** | **spine: 2 in the beam top** |

| Part | Each | Parts | Inserts |
| --- | --- | --- | --- |
| bar j | 1 | 4 | 4 |
| bar f | 2 | 4 | 8 |
| bar k | 1 | 4 | 4 |
| crank | 1 | 4 | 4 |
| coupler | 1 | 4 | 4 |
| pivot post | 1 | 4 | 4 |
| keel | 22 | 1 | 22 |
| deck | 4 | 1 | 4 |
| head | 2 | 1 | 2 |
| spine | 2 | 1 | 2 |
| **Total** |  |  | **58** |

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

Lay the motors 64 mm apart, shaft to shaft, cans pointing out. Turn one motor until the dots of both its sprockets are up. Turn the other motor until both its dots are **one tooth outwards**, away from the first motor. Wrap each chain round two sprockets and push in the last pin.

<p align="center"><img src="img/a3-dots.png" width="62%"></p>

> Why one tooth: feet that are on the floor together move at different speeds, so some slide, and sliding costs torque. With the rear axle one tooth (36 degrees) behind, they slide about four times less. It does not matter which motor becomes the front one. One tooth **inwards** is worse than none. Calculated and simulated, not measured yet: [`docs/bench`](../bench/README.md).

## B  Keel

The keel is the chassis of the Vanguard hull: the same tub, bearing seats, post pockets and inserts, with faceted corners and two bosses in the front face for the chin.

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

Turn a crank until the front ones are level. Seen from above, left cranks point back and right cranks point forward. If a crank is wrong, take it off and put it back half a turn round.

<p align="center"><img src="img/b6-side.png" width="62%"></p>

> **Check from the left side:** the front crank is level and points back. The rear crank points back and **down**, one tooth behind. If it points back and up, both chains are one tooth the wrong way: open them and go back to A3.

## C  Leg

Build four: two left-hand legs from the `_L` parts and two right-hand legs from the `_R` parts. The pictures show a left-hand leg. A right-hand leg is its mirror image.

### C1  Bearings

**You need:** 1 x bar k, 1 x bar j, 2 x 623ZZ

<p align="center"><img src="img/c1.png" width="640"></p>

Press a 623ZZ into the big eye of bar k and of bar j. The first bar j has its bearing already, from test T1.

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

> **Check:** turn one crank slowly by hand through a full turn. All four legs move together and nothing rubs. Diagonal legs move almost as a pair, the rear one a little later.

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

Optional voice and eye. Wire them now if you will fit them: the hull covers the deck. The firmware needs its `voice` and `eyes` features (see First run).

| Part | Wire |
| --- | --- |
| NPN transistor | base to GPIO 4 through 1 kOhm, 10 kOhm from base to `GND`, emitter to `GND` |
| Buzzer | plus to buck `OUT+` (5 V) through 33 Ohm, minus to the transistor's collector |
| 1N4148 diode | across the buzzer: stripe (cathode) to the 5 V side, the other end to the collector |
| 10 uF capacitor | across 5 V and `GND`, next to the stage |
| Eye display, four wires | `SDA` to GPIO 32, `SCL` to GPIO 33, `VCC` to ESP32 `3V3`, `GND` to ESP32 `GND` |

> Measure the buzzer before wiring it: 10 to 50 Ohm between its pins is a magnetic element and needs the transistor and the diode; open is a piezo: leave the diode out and put 1 kOhm across it. Never wire a buzzer straight to a GPIO. Its ground goes back to the ESP32's `GND` pin, not through the motor wiring. On the KY-006 use `S` and `-`; check its pinout with the meter `[measure]`.

### E2  Deck on

**You need:** 4 x M3 x 8 (blue)

<p align="center"><img src="img/e2.png" width="640"></p>

Motor wires up to the L298N, then four screws in the corners.

## F  Battery

### F1  Battery tray

**You need:** 1 x battery tray, 4 x M3 x 8 (blue)

<p align="center"><img src="img/f1.png" width="640"></p>

Robot on its back. Four screws.

### F2  Spacer and battery

**You need:** 1 x battery spacer, 1 x 3S battery

<p align="center"><img src="img/f2.png" width="640"></p>

Thread the strap through the two slots in the tray floor. Push the 2 mm spacer in from the rear against the tray's front wall, then slide the pack in behind it and close the strap.

> The spacer moves the pack 1 mm back, which balances the hull over the feet. With the speaker box of the optional voice fitted and no eye display, leave the spacer out: the box's grams do the same job from the tail.

## First run

Firmware: [olivaw-fw](https://github.com/Project-Olivaw/olivaw-fw) (`./scripts/flash.sh`; with the voice and the eye, `./scripts/flash.sh voice,eyes`). App: [olivaw-pilot](https://github.com/Project-Olivaw/olivaw-pilot).

| Step | Do | Expect |
| --- | --- | --- |
| 1 | Put the robot on a box so the feet hang free. Switch on | ESP32 LED on, nothing moves |
| 2 | Connect with the app. Both sticks forward, gently, the same amount | the legs walk forward |
| 3 | Put it on the floor. Both sticks forward | it trots: diagonal legs almost together |

| If | Fix |
| --- | --- |
| the motors hum and the legs do not move | the motors fight each other: swap the two wires of **one** motor at the L298N |
| it walks backward | swap the wires of **both** motors |
| one leg is out of step | that crank is half a turn off: see B6 |
| it stops at the same point of every turn | look at B6 from the side: both chains one tooth back? Then the motors: [`docs/bench`](../bench/README.md) says how to measure them |
| a chain clicks or jumps | chain too loose or dots not aligned: see A3 |
| it stalls on carpet | too heavy for the motors: try a lighter battery |

With the voice and the eye (none of this has been tried on a walker yet):

| Do | Expect |
| --- | --- |
| Switch on | a boot arpeggio; the eye opens |
| Connect with the app, then walk and stop | a greeting; two beeps when the legs start; the eye narrows as they speed up |
| Leave it alone | chatter now and then, blinks; the eye gets sleepy after 45 s |
| Serial monitor (`./scripts/monitor.sh` in olivaw-fw), type `stats` | whether the display answers, and the timings |
| Type `voice off` or `eyes off` | silence, or a dark display (`on` brings them back; every boot starts on) |

| If | Fix |
| --- | --- |
| no sound | check the stage against E1; a buzzer is loudest at 1.5 to 2.5 kHz and the motors may drown it |
| the eye stays dark and `stats` says the display does not answer | SDA and SCL swapped, no 3.3 V, or an address other than 0x3C |
| the picture is shifted two columns with a stripe at one edge | the module is an SH1106, not an SSD1306: see olivaw-eyes `docs/04-firmware.md` |

> **Warning.** Always move both sticks together. Unequal commands make the two motors pull against each other through the chains. Keep the 55 percent power limit of the firmware on a 3S pack, and keep a cell alarm on the battery.

## G  Hull

Do the first run before this: the hull covers the wiring. It comes off again with ten screws.

### G1  Chin

**You need:** 1 x chin, 2 x M3 x 8 (blue)

<p align="center"><img src="img/g1.png" width="640"></p>

Chin plate against the keel's front face, platform forward. Two screws into the chin inserts.

### G2  Head

**You need:** 1 x head, 2 x M3 x 8 (blue)

<p align="center"><img src="img/g2.png" width="640"></p>

Glue the bezel round the eye window, the ice-blue lens into the window from inside and the yellow status window into its hole. Head on the platform, two screws up from below into the rail.

> Optional eye display: a 0.96 inch SSD1306 module goes on the four standoffs behind the window instead of the lens (four M2 x 5 self-tapping screws). Its four wires run along the ceiling, out of the open back and down to the deck: SDA to GPIO 32, SCL to GPIO 33, VCC to 3.3 V, GND. With the display fitted the walker is nose heavy: put 6 g of steel (washers) in the speaker box at the tail, or fit the speaker.

### G3  Front mass

**You need:** 1 x front mass, 2 x M3 x 12 (green)

<p align="center"><img src="img/g3.png" width="640"></p>

Take out the two front deck screws. Lower the front mass on; two M3 x 12 down through the holes in its roof and its tubes, through the deck into the same inserts.

### G4  Spine and rear mass

**You need:** 1 x spine, 1 x rear mass, 2 x M3 x 12 (green)

<p align="center"><img src="img/g4.png" width="640"></p>

Push the spine's front end into the slot in the front mass. Take out the two rear deck screws. Set the rear mass down just behind its place and slide it forward over the spine's rear end, then two M3 x 12 as in G3.

### G5  Spine screws, caps, mast

**You need:** 2 x M3 x 8 (blue), 1 x mast

<p align="center"><img src="img/g5.png" width="640"></p>

One screw through each roof into the spine. Press the four caps into the screwdriver holes and the mast into its socket on the rear mass.

### G6  Livery

<p align="center"><img src="img/g6.png" width="640"></p>

Glue the inlays into their pockets (0.1 mm clearance: a drop of CA glue each): chevrons on the nose, a pinstripe along each side, the 01 and the hazard mark on the rear. The P.O.T.R.O. plate goes on the tail, the model plate on the rear roof.

> **Check:** turn one crank slowly through a full turn. No leg touches the hull: the design leaves at least 4 mm. Then the first run again, on the floor.

## About this manual

The pictures are drawn from `hardware/cad/model/walker-assembly-hull.step` by the scripts in [`tools/`](tools/); the text lives in `tools/content_a.py` and `tools/content_b.py`. To rebuild everything after a CAD change, run `./build.sh` in this folder.
