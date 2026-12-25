# CAD report: Jansen walker

Built in Autodesk Fusion from [`FUSION_PROMPT.md`](FUSION_PROMPT.md) with the scripts in
[`fusion/`](fusion/). All numbers below come from the model; masses are estimates until the prints
are weighed, and every bought-part dimension is still the typical value marked `[measure]`.

## Summary

| | |
| --- | --- |
| Skeleton against the prompt's check values | all three rows reproduced, error 0.00 mm |
| Interference through a full crank turn | none, at 80 crank angles |
| Lowest foot to battery tray underside | 51.4 mm (35 required) |
| Printed mass, estimated | 399 g (the budget in `params.toml` was 280 g) |
| Centre of mass (printed + motors + battery + electronics) | X 0.2, Y 0.0, Z -12.8 mm (within 10 required) |
| Torque margin from `sim/report.py` with the new mass | 1.52 (was 1.77; the repo's limit is 1.5) |
| Assembly size at crank angle 0 | 270 x 110 x 138 mm, axle 100.8 mm above the ground |

The torque margin is the one result that moved in the wrong direction: the chassis alone is about
150 g at 3 mm walls. See "Mass" below for the options.

## Step 1: skeleton

Four sketches in the `skeleton` component, one per leg, each constrained only by the thirteen
linkage parameters and `crank_angle`. Offsets from each leg's axle, (forward, up):

| | A | B | C | D | E | F | G |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Front-left, 0 deg | -15.00, 0.00 | 38.00, -7.80 | 24.01, 31.27 | 74.79, 8.14 | 26.95, -45.52 | 59.23, -28.05 | 43.16, -91.76 |
| Front-left, 180 deg | 15.00, 0.00 | 38.00, -7.80 | 54.93, 30.09 | 75.60, -21.75 | 65.32, -36.06 | 96.76, -54.98 | 33.73, -73.52 |
| Rear-left, 0 deg | -15.00, 0.00 | -38.00, -7.80 | -54.93, 30.09 | -75.60, -21.75 | -65.32, -36.06 | -96.76, -54.98 | -33.73, -73.52 |

These match the prompt to 0.01 mm. Stepping `crank_angle` through a full turn in 30 degree steps,
and jumping 0 to 180 and back, the sketches stayed on the right solution branch each time.

## Step 4: assembly and checks

**Joints.** 38 revolute joints (every pivot of every leg, plus one per axle), 15 rigid groups, one
motion link. Each axle (two cranks, two couplers, the motor shaft, six spacers) is one rigid group
with the right crank half a turn from the left one, so it needs a single revolute joint; the motion
link ties the front axle to the rear axle the way the chains do. Driving "Crank front" through 360
degrees in 3 degree steps, every moving part stayed within 0.0001 mm of the solved linkage.

**Interference.** Checked at every 10 degrees and at every degree from 0 to 24 and from 180 to
204, where the legs move fastest. All bodies were tested pair by pair, together with a screw, head
and washer at every leg fastener. Nothing overlapped except the twelve bearings in their press-fit
seats, which were 0.05 mm smaller than the bearings in that run (they are larger now, see "Bearing
seats"). The chains were checked at crank angle 0 only: they
are not jointed and stay still when the cranks are turned.

**Smallest gaps over the turn.** The tight ones all occur about 192 degrees after a leg's crank points rearward, when pivots D and E pass each other.

| Between | Found | Prompt expected |
| --- | --- | --- |
| Bar k and the post neck, in the same layer | 1.63 mm | about 1.6 |
| Bar k and the post, closest approach in 3D | 1.44 mm | |
| Upper and lower triangle of one leg | 2.23 mm | about 2 |
| Bars c and f | 2.13 mm | about 3 |
| Bars j and c | 8.63 mm | |
| Front and rear legs on one side | 33.0 mm (crank to crank) | |
| Any leg member and chassis, deck or tray | 7.0 mm (bar k to the wall) | |
| Chain and sprocket teeth | 0.15 mm | |
| Chain and chassis, chain and deck | 1.4 mm, 1.6 mm | |

Bars c and f come out at 2.1 rather than 3 because the eyes that hold inserts are 12.2 mm
(`insert_boss + 3`), as the prompt asks for bar k.

**Ground clearance.** The lowest foot pivot is 91.83 mm below the axle and the sole adds 9 mm, so
the ground is 100.8 mm below the axle. The tray underside is 49.4 mm below the axle: 51.4 mm of
clearance.

## Mass

PETG 1.27, PLA 1.24, TPU 1.21 g/cm3. "Printed" assumes 4 walls and 40 % infill, estimated from
each part's volume and surface area; thin parts come out solid.

| Part | Material | Qty | Volume, mm3 | Solid, g | Printed, g | Set, g |
| --- | --- | --- | --- | --- | --- | --- |
| chassis | PETG | 1 | 134 439 | 170.7 | 151.2 | 151.2 |
| deck | PETG | 1 | 39 615 | 50.3 | 50.3 | 50.3 |
| battery_tray | PETG | 1 | 20 430 | 25.9 | 25.9 | 25.9 |
| motor_clamp | PETG | 2 | 1 974 | 2.5 | 2.5 | 5.0 |
| coupler | PETG | 4 | 3 998 | 5.1 | 4.4 | 17.7 |
| crank | PETG | 4 | 2 822 | 3.6 | 3.3 | 13.0 |
| pivot_post | PETG | 4 | 1 330 | 1.7 | 1.7 | 6.8 |
| pin_spacer | PETG | 12 | 6 | 0.0 | 0.0 | 0.1 |
| chain_link | PETG | 52 | 241 | 0.3 | 0.3 | 15.9 |
| bar_k (L and R) | PLA | 4 | 2 730 | 3.4 | 3.4 | 13.5 |
| bar_j | PLA | 4 | 2 555 | 3.2 | 3.2 | 12.7 |
| bar_c | PLA | 4 | 1 747 | 2.2 | 2.2 | 8.7 |
| bar_f | PLA | 4 | 2 300 | 2.9 | 2.9 | 11.4 |
| upper_triangle (L and R) | PLA | 4 | 5 043 | 6.3 | 6.2 | 24.8 |
| lower_triangle (L and R) | PLA | 4 | 7 629 | 9.5 | 9.1 | 36.2 |
| foot_pad | TPU | 4 | 1 163 | 1.4 | 1.4 | 5.6 |
| **Printed total** | | | | | | **399** |

| Basis | Mass | Centre of mass, mm |
| --- | --- | --- |
| Printed parts | 399 g | 0.7, 0.0, -11.0 |
| Printed + two 30 g motors + 175 g battery + 55 g electronics (the prompt's basis) | 689 g | 0.2, 0.0, -12.8 |
| The same plus twelve bearings (61 g) | 750 g | 0.1, 0.0, -11.7 |

Over a full crank turn the centre of mass stays within 0.6 mm of X = 0 and on Y = 0.

`../params.toml` now has `printed_g = 399`. With the repo's allowances for bearings, fasteners and
wiring the all-up mass is 824 g, and `sim/report.py` gives a torque margin of 1.52 against the
1.5 limit in the "After Fusion" notes. That is too close to rely on, given that the stall torque
is a quoted figure. In order of effort:

- Weigh the first prints. A slicer estimate for the chassis will already say whether 150 g is right.
- Set `wall` and `floor_thk` to 2.4 mm: about 13 g less (the model rebuilds cleanly at that value).
- Use a 2S 1000 mAh pack: about 110 g less, margin near 1.75.

## Printing

Each exported STL is closed (no open edges) and sits on the build plate in its print orientation.
Downward faces that are not on the plate, by part:

| Part | What overhangs | Needs supports |
| --- | --- | --- |
| coupler | the sprocket ring, 3.3 mm above the plate | yes, under the ring only |
| chassis | tops of the horizontal bearing seats and holes | no |
| deck | roof of the two chain reliefs (11 mm bridges), clip hooks (0.7 mm) | no |
| battery_tray | side window roofs (26 mm bridges), screw seats in the lugs | no |
| crank | screw head counterbore, built as two bridging layers | no |
| all leg parts, posts, links, pads, clamps, spacers | nothing | no |

The 627ZZ seats print with their axis horizontal, so their fit depends on the printer more than
any other feature. That is why `fit_bearing` prints its 627ZZ seat upright.

### Bearing seats (25 December 2026)

| Seat | In | Hole in the model | Bearing | Basis |
| --- | --- | --- | --- | --- |
| 627ZZ, four | keel, black PETG, hole on its side, 0.28 mm layers | **22.25 mm** (was 21.95) | 22.00 | **Measured** on a print |
| 623ZZ, eight | bars j and k, orange PLA+, hole flat on the bed, 0.20 mm layers | **10.30 mm** (was 9.95) | 10.00 | **Between two measured sizes**, not printed itself. The first bar j shows it |

Lead-in chamfers: 0.5 mm at the mouth of a 627ZZ seat, 0.3 mm on both faces of a bar. The bar is as thick as the
bearing (4 mm), and 0.3 leaves 3.4 mm of seat to hold it. At 22.25 mm the wall round a 627ZZ seat is 3.9 mm
(1.6 mm beside the hall sensor pocket at the rear), and round a 623ZZ seat 2.9 mm.

**How the 627ZZ was measured.** [`bearing-gauge/gauge.py`](bearing-gauge/gauge.py) has three seats, each standing as
in the keel, printed with the keel's plastic and settings (black PETG, Olivaw Fast 0.28 mm, Ender-3 V3 KE). The owner
pushed a real 627ZZ into each:

| Hole in the model | What the layer steps leave open | Result |
| --- | --- | --- |
| 22.10 mm (1 dot) | 21.82 mm | does not go in |
| 22.25 mm (2 dots) | 21.98 mm | fits properly |
| 22.40 mm (3 dots) | 22.12 mm | very hard to start, then goes in like the 2-dot seat |

**Why a hole on its side needs more.** The slicer cuts it into steps. At the top and the bottom each step reaches up to
half a layer into the hole, on both sides, so the hole loses about one layer height of diameter: 0.28 mm here. The
middle column is worked out from the layers of the sliced gauge; the keel's seats, 21 mm above the bed, come out the
same (21.97 mm). A hole that prints flat has no such steps. From that we
reasoned that the 623ZZ needs less than +0.25 and gave it +0.15, 10.15 mm. **The gauge says that was too little.**

**How the 623ZZ was measured.** The same gauge with three flat seats, printed with the plastic and settings of the leg
bars (orange PLA+, Olivaw Fit 0.20 mm, which adds 0.05 mm to a hole when it slices). The owner pushed a real 623ZZ into
each:

| Hole in the model | Result |
| --- | --- |
| 10.10 mm (1 dot) | does not go in |
| 10.25 mm (2 dots) | goes in, but tight |
| 10.40 mm (3 dots) | good, but loose |

So a small flat hole also loses about 0.2 mm, not to layer steps but to the bead on its tight curve. 10.30 mm is chosen
between the last two, nearer the tight one: a loose bearing is held by a drop of glue, a tight one costs a new part.

**The 3-dot seat.** The step loss makes a defect at the rim the more likely reason for its hard start, because that hole
has 0.12 mm of room even with the steps. In the sliced file the seam of that ring runs up its back rim for 60 layers;
on the 2-dot ring it lies inside the lead-in chamfer, and the back has no chamfer. So a seam scar fits, if the
bearing went in from the side without dots. Where the seam is, we know; that it was the cause, we do not.

**To change a seat** edit `axle_seat_mm` or `crank_pin_seat_mm` in [`../params.toml`](../params.toml) and run
[`./seats.sh`](seats.sh). [`seats.py`](seats.py) fills the old seat, cuts the new one and stops if anything outside the
seat changed. The files that still have the old seats are in "Not checked".

## Changes from the prompt

### Things that could not work as written

1. **Parameter `floor`** is called `floor_thk`. Fusion reserves `floor` for its `floor()` function.
2. **Post flange** lies along the body, not vertically. A 30 mm flange centred on B reaches
   22.8 mm below the axle; the tub's underside is at 21 mm, and the lower insert would have had
   3 mm of material under it. Size, hole spacing and screws are unchanged. The wall pad behind it
   is 32 x 6 mm and runs down to the floor.
3. **Crank ring** is 1.5 mm high (`crank_gap + brg_lip`) and the sleeve 6.85 mm. At 0.5 mm the ring
   stopped at the wall face, 1 mm short of the bearing, so nothing located the axle axially. The
   sleeve is 0.15 mm shorter than the bearing so the screw clamps the inner ring.
4. **Coupler** has a 9.0 mm shaft socket (the stub enters 8.7 mm, not 8), which leaves 2.6 mm for
   the key socket in front of a 5.7 mm insert. The crank key is 2.2 mm long instead of 3. All of
   this is derived from `tt_stub`, `coupler_len` and the new `insert_len`, so a shorter insert
   gives a longer key.
5. **Chain link** has a spine. As described, a link's barrel (5.6 mm) sits between the next link's
   fork plates (6 mm apart), so nothing could connect a barrel to its own fork without filling the
   gap the 5.4 mm tooth needs. A 1.2 mm spine along the outer side of the link joins barrel and
   fork; the sprocket tooth tip is lowered to 14.21 mm radius to pass under it, and the plates are
   3.5 mm high outside the pitch line and 3.0 mm inside (6.5 in total, as asked).
6. **Insert eyes are not thickened on the inner face.** A bar with a 2 mm step on one face and a
   boss on the other has no flat face to print on. The extra 2 mm sits on the outer face as a
   9.2 mm collar under the boss, and the next member has a 9.5 x 1.6 mm counterbore that runs on
   it. Nothing reaches into the layer below any more. Screws change with it: M3 x 8 at C, D and F
   (was 12), M3 x 12 at E (was 16); the total number of screws and inserts is the same.
7. **No M3 washers between layers.** A washer with a 3.2 mm hole cannot go over a 6 mm boss. The
   0.5 mm gaps are held by the collars and by 0.4 mm thrust rings printed on the inner face of
   the triangles.
8. **Foot blade is one-sided.** A blade that sticks out of both faces of a flat plate cannot be
   printed flat. It is still 30 mm wide but runs inward from the outer face of layer Z, so the
   foot centre is 18 mm closer to the body than specified (40 mm from the centre line). It passes
   under the battery tray with 20 mm to spare. A gusset ties it to the plate.

### Changes made so the parts print

9. Print orientation: the deck prints underside down (its top carries the standoffs and clips);
   triangles and bar c print outer face down; chain links print spine down, not on their side.
10. The coupler needs supports under its sprocket. The chain plates pass 0.3 mm from both sprocket
    faces, which leaves no room for a 45 degree cone.
11. Bearing bosses stand on a 45 degree tail down to the floor; deck bosses sit on corbels in the
    corners; the flange pockets have a 45 degree roof; tray lugs sit on corbels.
12. Lead-in chamfers on all bearing seats and on the crank key.

### Other decisions

13. **Motor clamp posts are the battery tray bosses.** Both want to be at (58, 20). Each post has
    an insert on top for the clamp and one underneath for the tray. The clamp is T-shaped and
    holds the can end of the gearbox down; the cradle floor stops it turning the other way.
14. **Hall pocket** is 15 mm from the rear axle, not 14, on a small pad: at 14 it left 0.8 mm of
    wall next to the bearing seat. Note for version 2: the magnet pocket in the sprocket is 9 mm
    from the axis, so sensor and magnet do not face each other. Not used now.
15. **Post body** stops 0.5 mm before layer X and its shoulder is chamfered: bar k passes 0.6 mm
    beside it.
16. **Foot sole is an arc** of radius 9 mm about the foot pivot G. The lower triangle turns through
    about 40 degrees while the foot is on the ground; with an arc the contact point stays under G
    and the foot follows the designed path. The pad is still 32 x 14 x 5 and ribbed.
17. **Timing dot** is recessed, not raised, for the same 0.3 mm chain clearance as item 10.
18. **Battery tray** is 2 mm taller inside than the pack, not 1, so the strap can pass over the
    pack. The strap goes through two slots in the tray floor, round the pack and closes under the
    tray. A 1.2 mm lip at the open rear end keeps the pack from sliding out.
19. **Chain relief**: 0.8 mm channels in the tub floor and in the deck underside over each chain.
    The L298N insert holes break through into the deck relief.
20. **Bars j, c and f** are exported once each. A straight bar is its own mirror image.
21. **Board mounts** are four corner seats with fences and two snap clips per board, since the
    edges of an ESP32 DevKit are taken up by its pin rows.
22. **Skeleton sketches** lie on planes parallel to XZ at each side's leg position rather than all
    on the XZ plane itself.
23. **Screws, washers and inserts are not components.** They were generated for the interference
    check only.
24. **Chain fit.** 26 links at 8 mm equal the pitch polygon exactly, so the chain has no slack by
    design and all of it will come from the pin bores (2.1 and 1.9 mm on a 1.75 mm pin, as
    specified). If the chain rides up the teeth, reduce `link_barrel_bore`.

## Parameters

All 74 parameters of the prompt exist under their names, except `floor` (item 1) and `press`, which became
`brg_seat` and `pin_brg_seat` ("Bearing seats"). The build added
136 more, all listed with a comment each in [`fusion/walker_params.py`](fusion/walker_params.py)
and visible in Fusion's Change Parameters dialog. The ones worth knowing:

| Parameter | Value | Purpose |
| --- | --- | --- |
| `insert_len` | 5.7 mm | [measure] length of your M3 inserts; sets the crank key length |
| `collar_h`, `cb_dia`, `cb_depth` | 2, 9.5, 1.6 mm | pivot collar and its counterbore (derived) |
| `thrust_h`, `thrust_dia` | 0.4, 10 mm | printed thrust rings |
| `axle_clamp_gap`, `sleeve_fit` | 0.15, 0.05 mm | axle stack |
| `coupler_gap`, `shaft_end_clear` | 0.3, 0.3 mm | coupler to gearbox, stub to socket bottom |
| `roller_clear` | 0.15 mm | sprocket clearance around a barrel |
| `link_out`, `link_in`, `link_spine_thk` | 3.5, 3.0, 1.2 mm | chain link section |
| `link_barrel_bore`, `link_fork_bore` | 2.1, 1.9 mm | chain pin fits (from the prompt) |
| `foot_wid`, `foot_len`, `foot_thk` | 30, 12, 4 mm | foot blade |
| `foot_ref_angle` | 28.41 deg | set by the build from the linkage at crank angle 0 |
| `pad_fit` | 0.2 mm | foot pad on its rail |
| `post_fit` | 0.15 mm | post flange in its pocket |
| `tt_can_dia`, `tt_tab_len` | 20.5, 5.5 mm | [measure] motor can and mounting tab |
| `tt_clear`, `clamp_preload` | 0.4, 0.2 mm | motor cradle |
| `hall_from_axle` | 15 mm | hall pocket position |
| `chain_relief` | 0.8 mm | floor and deck relief |
| `tray_top_clear` | 2 mm | battery to tub floor |
| `esp32_lift`, `buck_lift` | 6, 3 mm | board height above the deck |
| `l298n_x`, `esp32_x`, `buck_x`, `switch_x`, `switch_y` | 2, 53.5, -45.5, -76, 19 mm | deck layout |

## Not checked

- No part of the robot has been printed. The motors, bearings, inserts and boards have not been measured.
- The 627ZZ seat is measured on a thin gauge (3.5 mm deep). The keel's seat is 7 mm deep in a thicker wall, so
  the bearing will need more push. `fit_bearing` is a real corner of the keel and shows how much.
- The 623ZZ seat is an estimate.
- These files are Fusion's and still have the old seats (21.95 and 9.95 mm): `model/jansen-walker.f3d`,
  `model/walker-assembly.step`, `model/fit-tests.f3d`, and `model/walker-assembly-hull.step`, which is made from the
  second. They serve pictures and checks; nothing is printed from them. The next Fusion rebuild
  ([`README.md`](README.md), "Using the Fusion design") reads the new sizes and renews the first three. The scripts
  were changed for that but have not been run in Fusion since.
- Strength was not analysed beyond hand estimates for the foot blade and the crank key.
- The joint solver in Fusion follows the linkage only in small steps (see the README).

## Hull in Fusion (2026-12-22)

The scripts now build the walker with the Vanguard hull: `chassis` and `deck` are no longer
modelled but imported from `step/1-body/hull_assembly.step`. `USE_HULL = False` in
`fusion/walker_params.py` still builds the Fusion tub.

### What changed

| File | Change |
| --- | --- |
| `walker_params.py` | `USE_HULL`, `HULL_STEP`, which piece replaces which component (`HULL_REPLACES`), pack 1 mm back (`HULL_PACK_X`, from `hull/check.json`) |
| `walker_parts_body.py` | `chassis` holds `hull_keel`, `deck` holds `hull_deck`, the other 19 pieces go in the new component `hull`. Bodies are named after their piece, with `_1`, `_2` ... where a piece has several solids |
| `walker_assembly.py` | Component `hull`, rigid with the chassis; hull colours read from the STEP file; bars orange. Also the Y-up option (`set_up`) written earlier for the video |
| `walker_checks.py`, `build_walker.py` | The checks and the mass table assumed one body per component: they now take every body of `hull`, and list the hull's clearances |
| `walker_export.py` | No STEP or STL for `chassis` and `deck` while the hull is on |

Fusion nests an imported STEP one component per piece, which would leave `chassis` without a body
of its own. The script opens the file in a temporary document and copies the bodies across as they
are. It stops if a piece is not in the robot frame, or if the keel or deck is more than 0.01 mm
from the outline of the part it replaces.

### Results

| Check | Result |
| --- | --- |
| Import | 21 pieces, 42 solids, no offset, no rotation, colours as in the STEP file |
| Joint origins against the previous design | 38 of 38 unchanged (largest difference below 0.000001 mm) |
| Interference, 80 crank angles, leg screws included | none between the hull and the walker |
| Interference at crank 0 with the chains | none |
| Leg gaps from the earlier checks | all unchanged (1.44, 2.23, 2.13, 8.63, 33.0 and 7.00 mm) |
| Joints driven from 0 to 45 degrees and back | legs and hull stay on the solved positions |
| `USE_HULL = False` | same bodies, instances and check results as before |
| Fit-test pieces | same shapes as before |

Smallest clearances of the **new** material (every 5 degrees; chains and motors at crank 0):

| From | To | Gap |
| --- | --- | --- |
| `hull_front` | moving leg (screw at pivot C, crank 0) | 5.75 mm |
| material added to the keel | moving leg (bar k, crank 20) | 7.0 mm |
| `hull_battery_spacer` | chain | 15.4 mm |
| `hull_chin` | motor | 6.5 mm |
| material added to the keel | motor | 1.6 mm (both fixed) |
| material added to the keel | pivot post | 2.5 mm (both fixed) |

The keel and deck also keep the tub's close interfaces, which are not new: posts and axle bearings
seated (0 mm), crank 0.5 mm, chain 1.0 mm (keel) and 1.59 mm (deck), coupler 1.5 mm. The limits of
4 mm to the legs and 6 mm to the chains therefore hold for the new material, not for these.

One overlap inside the hull: `hull_status` cuts 0.06 mm3 into `hull_head`. It is a glued window and
harmless; `hull/check.py` ignores overlaps under 0.5 mm3.

### Mass

Same method as "Mass" above (Fusion volumes and areas, 4 walls, 40 % infill).

| | Before | With the hull |
| --- | --- | --- |
| Printed parts | 399 g | 469 g |
| Prompt basis | 689 g, (0.2, 0.0, -12.8) | 759 g, (0.2, 0.1, -6.6) |
| With bearings | 750 g, (0.1, 0.0, -11.7) | 820 g, (0.2, 0.0, -6.1) |

The hull adds 70 g here and 78 g in `hull/check.json`, which estimates the print differently. The
centre of mass rises 5.6 mm and stays centred. The torque margin with the hull is 1.385
(`hull/check.json`), down from 1.52 and below the 1.5 of `sim/report.py`; the hull's own limit is
lower.

### Exports

`model/jansen-walker.f3d` and `model/walker-assembly.step` now contain the hull. The other STL and
STEP files were exported again to a temporary folder and compared: same solids, only the time stamps
and the mesh density differ, so the files in `stl/` and `step/` were left as they are.

**To fix in `hull/` before running it again.** `hull/build.py` (`--manual`, `--render`) and
`hull/check.py` read `model/walker-assembly.step` and drop only the parts whose names start with
`chassis` or `deck`. The file now also has `hull_1`, so the hull would be counted twice. The two
filters need `hull` as well (not `REPLACES` itself, which writes `replaces.txt`).

The manual's pictures come from `model/walker-assembly-hull.step`. Its 175 common parts sit where
they do in the new Fusion file, to 0.01 mm, and the hull has the same outline, so they do not need
rendering again. Keep that file as the manual's source: in Fusion's STEP all 19 hull pieces are one
part, `hull_1`, and the manual could not colour them one by one.
