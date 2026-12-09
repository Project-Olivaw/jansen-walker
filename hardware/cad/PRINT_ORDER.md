# What to print, and in what order

109 pieces from 19 part files, plus 3 test pieces. All files are in [`stl/`](stl/), already turned the
way they print. The order below is chosen so that each cheap print proves a fit before an
expensive print depends on it. Nothing here has been printed yet, so treat the checks as real.

Settings for everything unless a step says otherwise: 0.4 mm nozzle, 0.2 mm layers, 4 walls,
40 % infill, no supports, no brim needed.

## Before printing

1. Measure with calipers and compare with [`fusion/walker_params.py`](fusion/walker_params.py):
   TT shaft (diameter, across flats, stub length), one M3 insert (outer diameter, length), one
   627ZZ and one 623ZZ (outer diameter). If a number is off by more than 0.1 mm, change it and
   rebuild before printing ([`README.md`](README.md), "Using the Fusion design").
2. Count the bearings: 4 x 627ZZ and 8 x 623ZZ are needed.

## Step 1: test pieces

| File | Qty | Material |
| --- | --- | --- |
| `0-test-fits/fit_bearing.stl` | 1 | PETG |
| `0-test-fits/fit_shaft.stl` | 1 | PETG |
| `0-test-fits/fit_pivot.stl` (two coupons) | 1 | PLA |

Check before going on:

- A 627ZZ presses into the upright wall slice by hand, firmly; a 623ZZ into the flat eye.
  Otherwise change `press`.
- The TT shaft pushes into the top socket of `fit_shaft` without play. Otherwise change `fit`.
- Press an insert into the boss coupon from its flat face. Put the eye coupon on with its
  counterbore over the collar, fit an M3 x 8 with a washer and tighten: the eye must still turn
  freely, without wobble. Otherwise change `pivot_bore` or `pivot_play`.

If you changed a parameter, rebuild and re-export, then reprint only the test piece it affects.

## Step 2: one drive corner (PETG)

| File | Qty now | Notes |
| --- | --- | --- |
| `2-drive/crank.stl` | 1 | arrow face down |
| `2-drive/coupler.stl` | 1 | the only part with supports: under the sprocket ring, from the build plate |
| `2-drive/pivot_post.stl` | 1 | flange down |
| `2-drive/pin_spacer.stl` | 3 | |

Check: the crank sleeve slides through a 627ZZ, its key enters the coupler, and an M3 x 20
through the crank reaches the coupler's insert. The coupler goes onto the motor shaft.

## Step 3: one leg (PLA) and one foot pad (TPU)

| File | Qty now |
| --- | --- |
| `4-legs/bar_k_L.stl` | 1 |
| `4-legs/bar_j.stl` | 1 |
| `4-legs/bar_c.stl` | 1 |
| `4-legs/bar_f.stl` | 1 |
| `4-legs/upper_triangle_L.stl` | 1 |
| `4-legs/lower_triangle_L.stl` | 1 |
| `5-feet/foot_pad.stl` (TPU 95A) | 1 |

Check: press the inserts and the two 623ZZ, put the leg together on the bench with the post and
the crank from step 2, and fold it through its range by hand. Every pivot should turn freely and
the pad should slide onto the foot rail and stay.

## Step 4: chassis (PETG)

| File | Qty |
| --- | --- |
| `1-body/chassis.stl` | 1 |

The largest and heaviest print (194 x 70 x 39 mm, about 150 g). Check: all four 627ZZ press in
from inside, the motor drops into its cradle, and the post flange sits flush in its pocket. Then
mount the corner from steps 2 and 3 on the front-left and turn the crank a full turn by hand.
**Do not print the other three legs until this one turns without rubbing.**

## Step 5: rest of the drive (PETG)

| File | Qty now | Total |
| --- | --- | --- |
| `2-drive/crank.stl` | 3 | 4 |
| `2-drive/coupler.stl` | 3 | 4 |
| `2-drive/pivot_post.stl` | 3 | 4 |
| `2-drive/pin_spacer.stl` | 9 | 12 |
| `1-body/motor_clamp.stl` | 2 | 2 |

## Step 6: chains (PETG)

| File | Qty |
| --- | --- |
| `3-chain/chain_link_plate_x26.stl` | 2 plates = 52 links |

(`chain_link.stl` is a single link, for spares.) Join 26 links with 10 mm lengths of 1.75 mm
filament and try one chain on two couplers before making the second. If it rides up the teeth,
reduce `link_barrel_bore`.

## Step 7: the other three legs (PLA) and pads (TPU)

| File | Qty now | Total |
| --- | --- | --- |
| `4-legs/bar_k_L.stl` | 1 | 2 |
| `4-legs/bar_k_R.stl` | 2 | 2 |
| `4-legs/bar_j.stl` | 3 | 4 |
| `4-legs/bar_c.stl` | 3 | 4 |
| `4-legs/bar_f.stl` | 3 | 4 |
| `4-legs/upper_triangle_L.stl` | 1 | 2 |
| `4-legs/upper_triangle_R.stl` | 2 | 2 |
| `4-legs/lower_triangle_L.stl` | 1 | 2 |
| `4-legs/lower_triangle_R.stl` | 2 | 2 |
| `5-feet/foot_pad.stl` (TPU 95A) | 3 | 4 |

`_L` parts go on the front-left and rear-right legs, `_R` parts on the front-right and rear-left.

## Step 8: deck and battery tray (PETG)

| File | Qty |
| --- | --- |
| `1-body/deck.stl` | 1 |
| `1-body/battery_tray.stl` | 1 |

Last, because the robot walks on the bench without them and their fits depend on boards and a
battery that are still to be measured.

## Filament

About 286 g PETG, 107 g PLA and 6 g TPU (CAD estimate), plus the test pieces and any reprints.
