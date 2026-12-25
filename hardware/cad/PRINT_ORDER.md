# What to check between the prints

The ready beds are in [`../print/PRINT.md`](../print/PRINT.md), numbered in the order to print. The order
is chosen so that each cheap print proves a fit before an expensive print depends on it. This page
says what to check after each step. What has been printed is at the top of
[`PRINT.md`](../print/PRINT.md). Treat the checks as real.

## Before printing

1. Measure with calipers and compare with [`fusion/walker_params.py`](fusion/walker_params.py):
   TT shaft (diameter, across flats, stub length), one M3 insert (outer diameter, length), one
   627ZZ and one 623ZZ (outer diameter). If a number is off by more than 0.1 mm, change it and
   rebuild before printing ([`README.md`](README.md), "Using the Fusion design").
2. Count the bearings: 4 x 627ZZ and 8 x 623ZZ are needed.

## Step 1: fit tests

- `fit_bearing`: a 627ZZ goes into this corner of the keel by hand, firmly, and stays. Otherwise change
  `axle_seat_mm`.
- `first-bar-j.3mf`, one bar j alone: the same with a 623ZZ. Its seat, 10.30 mm, lies between two
  sizes that were tried on the gauge and has not been printed itself, so print no other bar j or bar k before this
  one is right. Otherwise change `crank_pin_seat_mm`.
- `fit_shaft`: the TT shaft pushes into the top socket without play. Otherwise change `fit`. Done on 25 December
  2026: it fits, and the coupler has the same socket.
- `fit_pivot`: press an insert into the boss coupon from its flat face. Put the eye coupon on with its
  counterbore over the collar, fit an M3 x 8 with a washer and tighten: the eye must still turn
  freely, without wobble. Otherwise change `pivot_bore` or `pivot_play`. Tried on 25 December 2026: the
  insert goes in flush and the eye turns, but a video shows light under the screw's head and a slit of
  about 0.85 mm (measured in the picture, 0.4 to 0.6 by design). So the wobble is judged only after the
  screw is all the way down.

Both seat sizes are in [`../params.toml`](../params.toml), `[bearings]`. After a change run `./seats.sh`: it
renews the keel, the bars and the print files in about five minutes, without Fusion. What to do when a
bearing is tight or loose is in [`../print/PRINT.md`](../print/PRINT.md), step 1.

For any other parameter, rebuild and re-export in Fusion and run `../print/print.sh` again. Then reprint
only the test piece it affects.

## Step 2: first corner and leg

- The crank sleeve slides through a 627ZZ, its key enters the coupler, and an M3 x 20 through the
  crank reaches the coupler's insert. The coupler goes onto the motor shaft.
- Press the inserts and the two 623ZZ, put the leg together on the bench with the post and the
  crank, and fold it through its range by hand. Every pivot should turn freely and the pad should
  slide onto the foot rail and stay.

## Step 3: keel

All four 627ZZ press in from inside, the motor drops into its cradle, and the post flange sits flush
in its pocket. Then mount the corner and the leg from step 2 on the front left and turn the crank a
full turn by hand. **Do not print the other three legs until this one turns without rubbing.**

## Step 4: rest of the drive and legs

Join 26 links with 10 mm lengths of 1.75 mm filament and try this chain on two couplers before you
print the second. If it rides up the teeth, reduce `link_barrel_bore`.

`_L` parts go on the front-left and rear-right legs, `_R` parts on the front-right and rear-left.

## Step 5: deck and second chain

Late, because the robot walks on the bench without the deck and the tray, and their fits depend on
boards and a battery that are still to be measured.

## Steps 6 and 7: hull and optional voice

The assembly manual shows how they go on: [`docs/manual`](../../docs/manual/README.md), part G.
