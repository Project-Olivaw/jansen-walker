# Print it

**Sliced. Printed on 25 December 2026: the motor shaft test (fits), the bearing seat of the keel and the pin spacers of bed 01 (all fit), both bearing gauges, the pivot test (the insert goes in, the ring turns; its screw still has to go all the way down), the first bar j and beds 06, 10 and 11: all orange parts of the four legs. Not reported yet: a 623ZZ in a bar j or bar k. Everything else has not been printed.**

Open a file in [OrcaSlicer](https://github.com/SoftFever/OrcaSlicer), slice, upload, print. The settings are inside, for a Creality Ender-3 V3 KE with a 0.4 mm nozzle; with another printer, pick yours after opening. Print in the order of the numbers, and never scale a part. Grams and times are the slicer's, supports included.

| Spool | Grams | Beds |
| --- | --- | --- |
| black PETG | 246 | 7 |
| black PLA+ | 27 | 3 |
| black TPU 95A | 5 | 2 |
| ice blue Matte PLA | 1 | 1 |
| orange PLA+ | 92 | 5 |
| white PLA+ | 47 | 3 |
| yellow Matte PLA | 0 | 1 |
| **All** | **418** | **22, 24h 37m** |

## 1 fit tests

Try these on the real parts before you print anything else. Print one more file with them: [orange-pla/first-bar-j.3mf](orange-pla/first-bar-j.3mf), one bar j alone, 11 minutes, 3 g. It is a part of the robot and the test of the small bearing's seat.

**627ZZ, in `fit_bearing` (black PETG, a corner of the keel).** The seat is 22.25 mm in the model. Measured on 25 December 2026 on the gauge: 22.10 does not go in, 22.25 fits. Push the bearing in from the open side, thumb on the outer ring.

**623ZZ, in the first bar j (orange PLA+).** The seat is 10.30 mm in the model. Measured on 25 December 2026 on the gauge: 10.10 does not go in, 10.25 goes in but tight, 10.40 is good but loose. 10.30 lies between them and has not been printed itself, so push a bearing into this bar, from either side, thumb on the outer ring, before you print the other bars.

| The bearing | Then |
| --- | --- |
| goes in with a firm push, stays when you shake the part, its inner ring spins freely | Right. Print the rest |
| does not go in by hand, or feels rough once it is in | Too tight. Add 0.05 mm (0.10 if it does not even start), renew the files, print this one part again |
| drops in, falls out, or its outer ring turns in the seat | Loose. Keep the part: a small drop of glue on the outer ring only, none near the balls. For the parts still to print take 0.05 mm off and renew the files |

The numbers are `axle_seat_mm` (627ZZ) and `crank_pin_seat_mm` (623ZZ) in [`../params.toml`](../params.toml), and only there. `../cad/seats.sh` then renews the parts and all files here in about five minutes.

With another printer or another plastic, print the gauge first: [orange-pla/bearing-gauge-623.3mf](orange-pla/bearing-gauge-623.3mf) has the seats 10.10, 10.25 and 10.40 in one piece, 10 minutes, 2.5 g.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/01-fit-tests.3mf](black-petg/01-fit-tests.3mf) | fit_bearing, 12 x pin_spacer | Olivaw Fast 0.28mm | black PETG, 4 g | 0h 24m |
| [black-petg/02-fit-tests.3mf](black-petg/02-fit-tests.3mf) | fit_shaft | Olivaw Fit 0.20mm | black PETG, 3 g | 0h 19m |
| [orange-pla/03-fit-tests.3mf](orange-pla/03-fit-tests.3mf) | fit_pivot | Olivaw Fit 0.20mm | orange PLA+, 2 g | 0h 09m |

## 2 first corner and leg

This leg takes the first bar j from step 1. Build it on the bench and fold it by hand: every pivot must turn freely. The crank's sleeve must slide through a 627ZZ and its key into the coupler.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/04-first-corner-and-leg.3mf](black-petg/04-first-corner-and-leg.3mf) | coupler, crank, pivot_post | Olivaw Fit 0.20mm | black PETG, 10 g | 0h 48m |
| [black-tpu-95a/05-first-corner-and-leg.3mf](black-tpu-95a/05-first-corner-and-leg.3mf) | foot_pad | Olivaw Flex 0.20mm TPU | black TPU 95A, 1 g | 0h 27m |
| [orange-pla/06-first-corner-and-leg.3mf](orange-pla/06-first-corner-and-leg.3mf) | lower_triangle_L, upper_triangle_L, bar_k_L, bar_f, bar_c | Olivaw Fit 0.20mm | orange PLA+, 20 g | 1h 20m |

## 3 keel

Press in the bearings, mount the first corner and leg at the front left, and turn the crank a full turn by hand. Do not print the other three legs until it turns without rubbing.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/07-keel.3mf](black-petg/07-keel.3mf) | hull_keel | Olivaw Fast 0.28mm | black PETG, 120 g | 4h 40m |

## 4 rest of the drive and legs

The other three corners and legs, the motor clamps and the first chain.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/08-rest-of-the-drive-and-legs.3mf](black-petg/08-rest-of-the-drive-and-legs.3mf) | chain_link_plate_x26, 3 x coupler, 2 x motor_clamp, 3 x crank, 3 x pivot_post | Olivaw Fit 0.20mm | black PETG, 40 g | 3h 25m |
| [black-tpu-95a/09-rest-of-the-drive-and-legs.3mf](black-tpu-95a/09-rest-of-the-drive-and-legs.3mf) | 3 x foot_pad | Olivaw Flex 0.20mm TPU | black TPU 95A, 4 g | 0h 47m |
| [orange-pla/10-rest-of-the-drive-and-legs-1.3mf](orange-pla/10-rest-of-the-drive-and-legs-1.3mf) | lower_triangle_L, 2 x lower_triangle_R, upper_triangle_L, 2 x upper_triangle_R, 3 x bar_j, bar_k_L, 2 x bar_k_R | Olivaw Fit 0.20mm | orange PLA+, 56 g | 3h 23m |
| [orange-pla/11-rest-of-the-drive-and-legs-2.3mf](orange-pla/11-rest-of-the-drive-and-legs-2.3mf) | 3 x bar_f, 3 x bar_c | Olivaw Fit 0.20mm | orange PLA+, 13 g | 0h 48m |

## 5 deck and second chain

Measure the boards and the battery first: the deck and the tray are drawn from typical sizes.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/12-deck-and-second-chain.3mf](black-petg/12-deck-and-second-chain.3mf) | hull_deck, battery_tray, hull_battery_spacer | Olivaw Fast 0.28mm | black PETG, 59 g | 2h 20m |
| [black-petg/13-deck-and-second-chain.3mf](black-petg/13-deck-and-second-chain.3mf) | chain_link_plate_x26, hull_chin | Olivaw Fit 0.20mm | black PETG, 12 g | 1h 23m |

## 6 hull

White armour, black spine and details, orange, yellow and ice blue inlays.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-pla/14-hull.3mf](black-pla/14-hull.3mf) | hull_spine | Olivaw Fast 0.28mm | black PLA+, 17 g | 0h 56m |
| [black-pla/15-hull.3mf](black-pla/15-hull.3mf) | hull_bezel, hull_mast, hull_caps, hull_inlay_number, hull_inlay_hazard_bars | Olivaw Fine 0.12mm | black PLA+, 3 g | 0h 16m |
| [ice-blue-matte-pla/16-hull.3mf](ice-blue-matte-pla/16-hull.3mf) | hull_eye_blank | Olivaw Fine 0.12mm | ice blue Matte PLA, 1 g | 0h 04m |
| [orange-pla/17-hull.3mf](orange-pla/17-hull.3mf) | hull_inlay_chevrons, hull_inlay_pin_L, hull_inlay_pin_R | Olivaw Fine 0.12mm | orange PLA+, 1 g | 0h 03m |
| [white-pla/18-hull.3mf](white-pla/18-hull.3mf) | hull_rear, hull_front | Olivaw Fast 0.28mm | white PLA+, 35 g | 1h 42m |
| [white-pla/19-hull.3mf](white-pla/19-hull.3mf) | hull_head | Olivaw Fine 0.12mm | white PLA+, 7 g | 0h 49m |
| [white-pla/20-hull-pause-for-orange-pla.3mf](white-pla/20-hull-pause-for-orange-pla.3mf) | hull_model_plate, hull_name_plate **The printer pauses at 1.6 mm: change to orange PLA+, then resume.** | Olivaw Fit 0.20mm | white PLA+, 5 g | 0h 13m |
| [yellow-matte-pla/21-hull.3mf](yellow-matte-pla/21-hull.3mf) | hull_inlay_hazard, hull_status | Olivaw Fine 0.12mm | yellow Matte PLA, 0 g | 0h 01m |

## 7 optional voice

Print this bed if you fit the speaker **or the eye display**: without the speaker, the box carries the steel that balances the display. Neither of them? Skip it. Measure the speaker first: the box is drawn for one of 30 x 20 x 4.5 mm, and a smaller one falls through the opening in its floor.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-pla/22-optional-voice.3mf](black-pla/22-optional-voice.3mf) | hull_voice_lid (optional), hull_voice_box (optional) | Olivaw Strong 0.20mm | black PLA+, 7 g | 0h 22m |

## Notes

- `fit_bearing`: the front left bearing corner cut out of the keel, with the keel's plastic, settings and layers. Only the 627ZZ goes in here; the 623ZZ is tried on the first bar j, in the plastic of the legs.
- `pin_spacer`: all twelve rings for the crank pins, not a test. They print here because this layer height comes closest to their 0.5 mm. Keep them: the first leg needs three.
- `fit_shaft`: the TT motor's shaft must push into the top socket without play; otherwise change `fit` in the CAD.
- `fit_pivot`: two coupons, in the plastic of the legs. With an insert, an M3 x 8 and a washer the eye must turn freely, without wobble; otherwise change `pivot_bore` or `pivot_play` in the CAD. The screw is down when no light shows between its head and the washer; the slit between the two pieces is then about 0.5 mm.
- `coupler`: the only part with supports. Take all of it off under the sprocket ring, or the chain rubs, and pick it out of the key socket in the end that lay on the bed before you press the insert.
- `bar_k_L`: `_L` parts build the front left and rear right legs, `_R` parts the front right and rear left.
- `foot_pad`: tall and narrow, so it has a brim: trim it off.
- `hull_keel`: replaces the older `chassis.stl`: do not print that one. Its four 627ZZ seats have the measured size.
- `chain_link_plate_x26`: 26 links, one chain. Join them with 10 mm lengths of 1.75 mm filament and try this chain on two couplers before you print the second.
- `bar_j`: three here and `first-bar-j.3mf` make the four that the robot needs. Print that one first, it is the test of the 623ZZ seat.
- `hull_deck`: replaces the older `deck.stl`: do not print that one.
- `hull_name_plate`: the raised letters are the orange layers above 1.6 mm.
- `hull_caps`: one file with all four caps.
- `hull_inlay_number`: the inlays are 0.6 mm thin pieces, glued into pockets in the hull with the side that lay on the bed facing out. They are several loose pieces per file: collect them all.
- `hull_eye_blank`: leave it out if you fit the eye display.
- `hull_voice_box`: for the speaker, or for the steel that balances the eye display. With a speaker it has to be airtight, so it has thick walls.

Made by `olivaw_print/make.py` from [print.toml](print.toml): edit that, then run `./print.sh`. To have the presets in your own OrcaSlicer: close it, then `python3 olivaw_print/orca.py install` (Python 3.11 or newer).
