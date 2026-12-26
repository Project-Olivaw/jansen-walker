<a href="https://github.com/Project-Olivaw"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/olivaw-lockup-project-dark.png">
  <img src="docs/brand/olivaw-lockup-project-light.png" alt="Project Olivaw" width="300">
</picture></a>

# P.O.T.R.O.

> **Phase-locked Open-linkage Tetrapod Robot by Olivaw**, model PTR-4. *Potro* is Spanish for a
> young horse, which is how it steps: the diagonal legs move in pairs.

POTRO (formerly `jansen-walker`) is a 3D printed four-leg walker with Jansen-linkage legs, two TT
gearmotors and two printed chains, reverse engineered from the clips in `../inspo/linkage.mp4` and
`../inspo/linkage-2.mp4` and adapted to parts already on the bench.

![POTRO with its Vanguard hull, as it will be printed: white armour, black spine and keel, orange legs](docs/design/img/hull-hero.png)

Part of [Project Olivaw](https://github.com/Project-Olivaw) ([brand](https://github.com/Project-Olivaw/.github/blob/main/brand/README.md)).
**Status: being printed, not assembled.** The Fusion model, print-ready STL and STEP files and the CAD
report are in [`hardware/cad/`](hardware/cad/). The body is the **Vanguard hull** (stage B of the
redesign: E Vanguard's armour with D Hauler's open spine), modelled in CadQuery in
[`hardware/cad/hull/`](hardware/cad/hull/) and checked against the legs, the chains and the motor
torque ([`docs/design/2026-12-stage-b-vanguard.md`](docs/design/2026-12-stage-b-vanguard.md)).
The fit tests and the first leg are printed (25 December 2026); nothing has walked. The linkage geometry is checked by the script in `sim/` and again
in the CAD; every dimension of a bought part is still a typical value marked `[measure]`.

## Building one

Follow the **assembly manual**: [read it on GitHub](docs/manual/README.md) or download the
[PDF](docs/manual/potro-assembly-manual.pdf). It covers the three fit-test prints, where
the 58 inserts go, seven step-by-step builds with pictures (the last one is the hull), the wiring
and the first run.
## Print it

The beds are ready: open a file from [`hardware/print/PRINT.md`](hardware/print/PRINT.md) in OrcaSlicer, slice,
upload, print. The settings are inside and the numbers are the order. What to check between the
steps is in [`PRINT_ORDER.md`](hardware/cad/PRINT_ORDER.md). What has been printed so far is at the top of `PRINT.md`.

<p align="center"><a href="docs/manual/README.md"><img src="docs/manual/img/map.png" width="520" alt="The seven builds of the assembly manual"></a></p>

| File | What it is |
| --- | --- |
| [`docs/manual/`](docs/manual/README.md) | Assembly manual with step pictures, fit tests and wiring ([PDF](docs/manual/potro-assembly-manual.pdf)) |
| [`video/`](video/README.md) | The YouTube build tutorial as a Remotion project: storyboard, shot list, overlays, thumbnail. Current render: [`video/dist/potro-tutorial.mp4`](video/dist/potro-tutorial.mp4) (placeholders until the footage is in) |
| [`docs/figures/`](docs/figures/) | The explanatory figures (one leg and its foot path, the drive unit, the wiring): sources, live pages and the stills in the manual |
| [`docs/reverse-engineering.md`](docs/reverse-engineering.md) | How the reference robot works and what this version changes |
| [`hardware/params.toml`](hardware/params.toml) | Single source of truth for dimensions, parts and masses |
| [`hardware/bom.md`](hardware/bom.md) | Parts, driver choice, fastener counts |
| [`hardware/print/`](hardware/print/PRINT.md) | Ready OrcaSlicer beds in printing order, with grams and times, made from `print.toml` |
| [`hardware/cad/hull/`](hardware/cad/hull/) | The Vanguard hull in CadQuery: source, checks, slicer check |
| [`docs/design/`](docs/design/2026-12-stage-b-vanguard.md) | The body redesign: concepts (stage A) and the hull as built (stage B) |
| [`hardware/cad/FUSION_PROMPT.md`](hardware/cad/FUSION_PROMPT.md) | The prompt for Claude Desktop with the Fusion connector; [`FUSION_PROMPT_HULL.md`](hardware/cad/FUSION_PROMPT_HULL.md) brings the hull into Fusion |
| [`hardware/cad/README.md`](hardware/cad/README.md) | The CAD package: model, STL and STEP folders, what to print and how |
| [`hardware/cad/CAD_REPORT.md`](hardware/cad/CAD_REPORT.md) | Checks, masses, and what the CAD changed from the prompt |
| [`sim/`](sim/) | Leg kinematics, clearances, torque estimate |
| [`docs/papers/`](docs/papers/README.md) | Reading list of related papers and projects |

## How it walks

| | |
| --- | --- |
| ![One leg on a bench with its foot path](docs/manual/img/fig-linkage.png) | ![The drive unit: two motors, two chains, four cranks](docs/manual/img/fig-drivetrain.png) |
| One crank turn is one 63 mm step; the foot lifts 22.5 mm on the way back | The chains tie both axles together: diagonal legs step as a pair |

The wiring under the deck is drawn the same way in the manual, step E1.

## Parts

Almost everything is already on the bench (see [`hardware/bom.md`](hardware/bom.md)): the TT
motors and the L298N from the Olivaw car, an ELEGOO ESP32 DevKit, an MP1584EN 5 V buck, the bearing,
insert and screw kits, and the black PETG, orange PLA+ and black TPU spools, with white, black,
ice-blue and yellow PLA+ for the hull. The OVONIC 3S packs are in transit. Still to buy: a rocker switch, a 1000 uF capacitor, the
100 k and 22 k divider resistors, an XT60 pigtail, a 20 mm hook-and-loop strap and a 3S cell alarm.

## Order of work

1. Measure the TT motors, inserts, bearings and boards; put the numbers in `hardware/params.toml`
   and in the parameter list of the Fusion prompt.
2. `python3 -m unittest discover sim`, `python3 sim/report.py` and `python3 sim/scrub.py` (Python 3.11 or newer, no packages).
3. Rebuild the CAD with the measured numbers (`hardware/cad/README.md`). Print the three `fit_*`
   test pieces first.
4. Print, press the bearings and inserts, assemble one leg and turn it by hand before the rest.
5. Wire and flash as below.

## Assembly notes

- Timing: every sprocket has a dot and every crank an arrow. One motor's dots up, the other motor's
  dots one tooth outwards, then the chains (manual, A3). On each axle the left and right crank arrows
  point in opposite directions; on each side the rear crank is one tooth, 36 degrees, behind the front one.
- The CAD changed some pivot details and screw lengths from the prompt: follow the assembly notes
  in `hardware/cad/README.md`.
- Leg parts come in two hands. `_L` parts build the front-left and rear-right legs, `_R` parts
  the front-right and rear-left legs.
- Pivot screws clamp the boss, not the moving part. If a joint binds, the boss is too short:
  check `pivot_play`.

## Electronics and firmware

`olivaw-fw` has a build for POTRO: `./scripts/flash.sh potro`, or `potro,twin,uplink` to also send
telemetry to [olivaw-twin](https://github.com/Project-Olivaw/olivaw-twin). The four wires of
the IMU are in olivaw-fw's `docs/twin.md`. Compiled, never flashed. The pins in `hardware/params.toml` match
`../olivaw-fw/olivaw-board-esp32/src/pins.rs`, so it runs on an ESP32 DevKit V1
and `olivaw-pilot` drives it over BLE.

- Front motor on the L298N channel the firmware calls "right" (EN 22, IN 16/17), rear motor on
  "left" (EN 23, IN 18/19).
- The two motors face opposite ways, so one of them must have its two wires swapped at the
  L298N. Check with the chains off: at a small forward command both axles must turn the same way,
  top moving forward.
- The `potro` build gives both motors the mean of the two sticks. With the plain car build, keep both
  sticks equal: unequal commands make the motors fight each other through the chains.
- Keep the firmware's 55 percent duty cap on a 3S pack; the TT motors are 3 to 6 V parts.
- Power wiring, the buck, the bulk capacitor and the battery divider are the same as the car:
  see `../P-Olivaw-Second-Brain/Hardware/Power and the 3S pack.md`.
- Optional droid voice and eye: build `olivaw-fw` with `--features potro,voice,eyes`
  (`./scripts/flash.sh potro,voice,eyes`). A passive buzzer through a transistor stage on GPIO 4 and a
  0.96 inch SSD1306 on GPIO 32 (SDA) and 33 (SCL). All options, with parts, wiring and steps: the
  [manual](docs/manual/README.md#choose-your-options), page "Choose your options" and its yellow squares. Events, console mutes and timing:
  [olivaw-fw `docs/voice-and-eyes.md`](https://github.com/Project-Olivaw/olivaw-fw/blob/master/docs/voice-and-eyes.md).
  Compiled, never flashed.

## Not done yet

- The prints. The fit tests and the orange parts of all four legs are printed (25 December 2026): a real 627ZZ fits the 22.25 mm seat in black
  PETG, on the gauge and in the piece cut from the keel, a real 623ZZ is tight at 10.25 and loose at 10.40 in orange PLA+, so its seat is 10.30, and the motor's
  shaft fits its socket. The first pivot turns; its play is judged once the screw is all the way down.
- Measured motor torque. With the hull the walker is about 902 g and the torque margin 1.385
  (1.52 without it); both rest on a quoted stall figure. See `hardware/cad/CAD_REPORT.md` and the
  stage B note.
- The proof that the chain setting is right. Both chains go on one tooth back, because feet that slide
  cost torque that the margin above leaves out: calculated, the motors have 2.1 times what the hardest
  moment of a turn needs, and only 0.6 times with the chains in step
  ([why](docs/design/2026-12-foot-scrub.md)). The test with real numbers: [`docs/bench`](docs/bench/README.md).
- The hull in Fusion: run `hardware/cad/FUSION_PROMPT_HULL.md` so the Fusion model imports it.
- The optional eye display and buzzer voice: the firmware is in `olivaw-fw` (features `voice` and
  `eyes`) but has not been flashed, heard or seen. The PAM8403 amplifier and the speaker are not
  driven yet: their back end is not ported to the car firmware's esp-hal 1.1.
- Steering (version 2): see the last section of `docs/reverse-engineering.md`.

## Licence and credit

You may build POTRO, change it, share it and sell it, under the [CERN Open Hardware Licence v2, permissive](LICENSE). In short, the licence itself decides:

- **Keep the credit.** The [`NOTICE`](NOTICE) stays with copies and with changed versions, and you add a line that says what you changed and when.
- **Products too.** Whoever gets a robot or a kit made from this must be able to find that notice: on the product's page, in its manual or on the box.

The line to copy:

> Based on P.O.T.R.O. by Juan Manuel Young Hoyos, Project Olivaw: https://github.com/Project-Olivaw/potro

If you post a video or a remix, please put the line where people see it. I would love to see what you build.

The leg is Theo Jansen's linkage. The idea of this walker comes from two short clips of another maker's robot ([what we saw in them](docs/reverse-engineering.md)); their stills, the fonts, the vendored
figure kit and the Olivaw logo are not covered by this licence, see [`NOTICE`](NOTICE).
