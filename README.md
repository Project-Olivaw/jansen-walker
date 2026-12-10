# Jansen walker

A 3D printed four-leg walker with Jansen-linkage legs, two TT gearmotors and two printed chains,
reverse engineered from the clips in `../inspo/linkage.mp4` and `../inspo/linkage-2.mp4` and
adapted to parts already on the bench.

**Status: modelled, not printed.** The Fusion model, print-ready STL and STEP files and the CAD
report are in [`hardware/cad/`](hardware/cad/). Nothing has been printed or run. The linkage
geometry is checked by the script in `sim/` and again in the CAD; every dimension of a bought part
is still a typical value marked `[measure]`.

## Building one

Follow the **assembly manual**: [read it on GitHub](docs/manual/README.md) or download the
[PDF](docs/manual/jansen-walker-assembly-manual.pdf) (23 pages). It covers the three fit-test
prints, where the 52 inserts go, six step-by-step builds with pictures, the wiring and the first run.

<p align="center"><a href="docs/manual/README.md"><img src="docs/manual/img/map.png" width="520" alt="The six builds of the assembly manual"></a></p>

| File | What it is |
| --- | --- |
| [`docs/manual/`](docs/manual/README.md) | Assembly manual with step pictures, fit tests and wiring ([PDF](docs/manual/jansen-walker-assembly-manual.pdf)) |
| [`video/`](video/README.md) | The YouTube build tutorial as a Remotion project: storyboard, shot list, overlays, thumbnail. Current render: [`video/dist/jansen-walker-tutorial.mp4`](video/dist/jansen-walker-tutorial.mp4) (placeholders until the footage is in) |
| [`docs/reverse-engineering.md`](docs/reverse-engineering.md) | How the reference robot works and what this version changes |
| [`hardware/params.toml`](hardware/params.toml) | Single source of truth for dimensions, parts and masses |
| [`hardware/bom.md`](hardware/bom.md) | Parts, driver choice, fastener counts |
| [`hardware/cad/FUSION_PROMPT.md`](hardware/cad/FUSION_PROMPT.md) | The prompt for Claude Desktop with the Fusion connector |
| [`hardware/cad/README.md`](hardware/cad/README.md) | The CAD package: model, STL and STEP folders, what to print and how |
| [`hardware/cad/CAD_REPORT.md`](hardware/cad/CAD_REPORT.md) | Checks, masses, and what the CAD changed from the prompt |
| [`sim/`](sim/) | Leg kinematics, clearances, torque estimate |
| [`docs/papers/`](docs/papers/README.md) | Reading list of related papers and projects |

## Order of work

1. Measure the TT motors, inserts, bearings and boards; put the numbers in `hardware/params.toml`
   and in the parameter list of the Fusion prompt.
2. `python3 sim/test_linkage.py` and `python3 sim/report.py` (Python 3.11 or newer, no packages).
3. Rebuild the CAD with the measured numbers (`hardware/cad/README.md`). Print the three `fit_*`
   test pieces first.
4. Print, press the bearings and inserts, assemble one leg and turn it by hand before the rest.
5. Wire and flash as below.

## Assembly notes

- Timing: every sprocket has a dot and every crank an arrow. Fit both chains with all four dots
  pointing the same way. On each axle the left and right crank arrows point in opposite
  directions; on each side the front and rear arrows point the same way.
- The CAD changed some pivot details and screw lengths from the prompt: follow the assembly notes
  in `hardware/cad/README.md`.
- Leg parts come in two hands. `_L` parts build the front-left and rear-right legs, `_R` parts
  the front-right and rear-left legs.
- Pivot screws clamp the boss, not the moving part. If a joint binds, the boss is too short:
  check `pivot_play`.

## Electronics and firmware

No new firmware is needed for version 1. The pins in `hardware/params.toml` match
`../olivaw-fw/olivaw-board-esp32/src/pins.rs`, so `olivaw-fw` runs unchanged on an ESP32 DevKit V1
and `olivaw-pilot` drives it over BLE.

- Front motor on the L298N channel the firmware calls "right" (EN 22, IN 16/17), rear motor on
  "left" (EN 23, IN 18/19).
- The two motors face opposite ways, so one of them must have its two wires swapped at the
  L298N. Check with the chains off: at a small forward command both axles must turn the same way,
  top moving forward.
- Drive with both sticks equal. Unequal commands make the motors fight each other through the
  chains.
- Keep the firmware's 55 percent duty cap on a 3S pack; the TT motors are 3 to 6 V parts.
- Power wiring, the buck, the bulk capacitor and the battery divider are the same as the car:
  see `../P-Olivaw-Second-Brain/Hardware/Power and the 3S pack.md`.

## Not done yet

- The prints. The model exists but no part has been printed or test-fitted.
- Measured motor torque. With the mass from the CAD (about 400 g of printed parts) the margin is
  1.52, and it rests on a quoted stall figure. See `hardware/cad/CAD_REPORT.md`.
- Steering (version 2): see the last section of `docs/reverse-engineering.md`.
