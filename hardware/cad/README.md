# CAD package: POTRO

Everything here was generated in Autodesk Fusion by the scripts in [`fusion/`](fusion/) from
[`FUSION_PROMPT.md`](FUSION_PROMPT.md). Checks, masses and the list of changes from the prompt are
in [`CAD_REPORT.md`](CAD_REPORT.md); [`checks.txt`](checks.txt) is the raw output of the last check
run. Printed so far: an older fit test and the 627 bearing gauge; the robot's parts have not been.

**The body is now the Vanguard hull** (CadQuery, [`hull/`](hull/)): `hull_keel` and `hull_deck`
replace the Fusion `chassis` and `deck` (listed in [`hull/replaces.txt`](hull/replaces.txt)), and
the armour, spine and head go on top. Its print files are `stl/1-body/hull_*.stl` and
`step/1-body/hull_*.step`, its assembly `step/1-body/hull_assembly.step`; the ready
beds are in [`../print/`](../print/PRINT.md). The Fusion `chassis.stl` and `deck.stl` stay in
`stl/1-body/`: do not print them.

**The bearing seats are cut without Fusion.** Their two diameters are in [`../params.toml`](../params.toml),
`[bearings]`: `axle_seat_mm` (627ZZ, measured on a print) and `crank_pin_seat_mm` (623ZZ, chosen between two
sizes tried on a print).
`./seats.sh` cuts them in `chassis`, bar j and bar k, renews the keel and writes the print files.

![Walker, left side](renders/walker-side-left.png)

| Folder | What is in it |
| --- | --- |
| [`model/`](model/) | `jansen-walker.f3d` (the file keeps the robot's old name; full Fusion design: parameters, skeleton, 25 components, joints), `walker-assembly.step`, `fit-tests.f3d`; `walker-assembly-hull.step` (the Fusion assembly with the hull in place of the chassis and deck, from `hull/build.py --manual`) |
| [`hull/`](hull/) | The Vanguard hull: CadQuery source, `check.py`, `slicecheck.py` |
| [`seats.py`](seats.py), [`seats.sh`](seats.sh) | Both bearing seats, cut to the sizes in `../params.toml` in every part that has one |
| [`bearing-gauge/`](bearing-gauge/) | Three sizes of each seat in one small piece, to find the right one on your printer |
| [`stl/`](stl/) | Print-ready STL files, one folder per group, each part already in its print orientation. `print-list.csv` lists quantity, material and orientation |
| [`step/`](step/) | The same parts as STEP, same folders |
| [`fusion/`](fusion/) | The scripts that build the design, run the checks and export |
| [`renders/`](renders/) | Screenshots |

## What to print

The ready beds, in order, are in [`../print/PRINT.md`](../print/PRINT.md). What to check after each step is
in [`PRINT_ORDER.md`](PRINT_ORDER.md).

Print the three pieces in `stl/0-test-fits/` and one bar j first, and tune the two bearing seats, `fit` and
`pivot_bore` (see "After the test pieces" below).

| Folder | File | Qty | Material | Way up |
| --- | --- | --- | --- | --- |
| `0-test-fits` | `fit_bearing`, `fit_shaft`, `fit_pivot` | 1 each | as the real part | as exported |
| `1-body` | `chassis` | - | - | not printed: `hull_keel` replaces it |
| | `deck` | - | - | not printed: `hull_deck` replaces it |
| | `hull_*` | see [`../print/`](../print/PRINT.md) | | |
| | `battery_tray` | 1 | PETG | floor down |
| | `motor_clamp` | 2 | PETG | flat |
| `2-drive` | `coupler` | 4 | PETG | bearing end down, motor socket up |
| | `crank` | 4 | PETG | arrow face down |
| | `pivot_post` | 4 | PETG | flange down |
| | `pin_spacer` | 12 | PETG | flat |
| `3-chain` | `chain_link_plate_x26` | 2 | PETG | spine down (or `chain_link` x 52) |
| `4-legs` | `bar_k_L`, `bar_k_R` | 2 each | PLA | inner face down, boss up |
| | `bar_j`, `bar_f` | 4 each | PLA | inner face down, bosses up |
| | `bar_c` | 4 | PLA | counterbore up |
| | `upper_triangle_L`, `upper_triangle_R` | 2 each | PLA | outer face down |
| | `lower_triangle_L`, `lower_triangle_R` | 2 each | PLA | outer face down, foot blade up |
| `5-feet` | `foot_pad` | 4 | TPU 95A | standing on its closed end |

`_L` parts build the front-left and rear-right legs, `_R` parts the front-right and rear-left
legs. Bars j, c and f are straight, so their left and right versions are the same shape: there is
one file of each and four to print.

Settings the design assumes: 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40 % infill for PETG and PLA.
The ready beds print the keel, the deck and the hull faster and lighter than that.
The only part that needs supports is the coupler: 3.3 mm of support under its sprocket ring, from
the build plate. Everything else prints without. The largest part is the chassis, 194 x 70 x 39 mm.

## After the test pieces

- `fit_bearing`: a 627ZZ should go into this corner of the keel by hand with firm pressure, and a 623ZZ
  into the first bar j. Too tight or loose: change `axle_seat_mm` or `crank_pin_seat_mm` in `../params.toml` and
  run `./seats.sh`.
- `fit_shaft`: the TT shaft should push into the top socket without play; the key of a printed
  crank should enter the bottom socket. Change `fit`.
- `fit_pivot`: press an insert into the boss coupon from its flat face, put the eye coupon on
  (counterbore towards the collar) and fit an M3 x 8 with a washer. The eye must turn freely
  without wobble. Change `pivot_bore` or `pivot_play`.

Put the final values of `fit`, `pivot_bore` and `pivot_play` in `fusion/walker_params.py` (and in `../params.toml`),
rebuild, re-export. The bearing seats need no rebuild; Fusion reads them from `../params.toml` at the next one.

## Assembly notes that are specific to this model

- Heat-set inserts (52): bars j, f and k from their flat inner face; cranks from the arrow face;
  couplers from the bearing end, through the key socket; posts from the flange end, sunk 1.5 mm;
  chassis, deck standoffs as marked by the 4 mm holes.
- Each pivot screw carries one M3 washer under its head: M3 x 8 at C, D and F, M3 x 12 at E,
  M3 x 20 at the post. The washer clamps the end of the boss, not the triangle.
- Crank pin, from the crank outward: spacer, bar k, spacer, bar j, spacer, washer, M3 x 16. The
  washer is required: without it the screw tip reaches the chassis wall.
- Crank axle: M3 x 20 without a washer, head in the counterbore of the crank.
- Timing: every sprocket has a dot. The model has all four up. **The robot is built one tooth off that**: one
  motor's dots up, the other motor's dots one tooth outwards, then the chains
  ([why](../../docs/design/2026-12-foot-scrub.md)). The two crank arrows of one axle point opposite ways.
- Mount the ESP32 board in its clips with the header pins pointing up.
- The battery slides into the tray from the rear. Thread the strap through the two floor slots and
  over the pack before pushing the pack in; it closes under the tray.

## Using the Fusion design

Open `model/jansen-walker.f3d` (File > Open > Open from my computer). Drag a crank, or use
Drive Joints on "Crank front" in small steps: one joint turns all four legs. Large jumps (more
than about 5 degrees at once) can make Fusion's solver flip a leg into its mirrored solution; undo
if that happens. The `skeleton` component is hidden by default; switch it on in the browser and
change the `crank_angle` parameter to see the four constrained sketches move.

The parts and all exported files use the robot's frame, with Z up. Fusion's view cube defaults
to Y up, so a freshly built design lies on its side; `W.set_up(True)` stands the assembly up and
rebuilds the joints. For a screen recording, `import walker_video; walker_video.spin()` circles
the camera once while the legs walk (see `fusion/walker_video.py`).

Parameters are in Modify > Change Parameters. Fits, bores, thicknesses, widths and the bought-part
sizes update the parts live. Linkage lengths and layer positions also move parts in the assembly,
so after changing those, rebuild:

1. Edit `fusion/walker_params.py`.
2. In Fusion: Utilities > Add-Ins > Scripts and Add-Ins, press +, pick the folder
   `fusion/JansenWalker` and run it. It creates a new design; allow about five minutes.
3. For the checks and exports, in Fusion's Text Commands window (Python mode), or through the
   Fusion connector:

   ```python
   import walker_state, build_walker
   W = walker_state.W
   print("\n".join(build_walker.checks(W)))    # interference, gaps, masses: about two minutes
   print("\n".join(build_walker.export(W)))    # rewrites stl/, step/ and model/
   ```
