# POTRO: stage B, the Vanguard hull

The production hull of POTRO (formerly the Jansen walker), detailed so it can be printed and built. Stage A (round one and
round two) is in [`2026-12-redesign.md`](2026-12-redesign.md). Nothing here has been printed, built
or weighed: every gram below is an estimate from the CAD, every bought-part size is a catalogue
value marked `[measure]`.

![The walker with the Vanguard hull: white armour, black spine and keel, orange legs](img/hull-hero.png)

## The decision

The owner chose concept E, the Vanguard, with one change: "literally the E Vanguard but with the
spine in the middle [D Hauler's], so we save a little material and it doesn't get too heavy for the
robot with those motors". He also asked whether the full Vanguard top could be carried at all.

It could, but only just: round two's full Vanguard added 97.8 g and left a torque margin of 1.356,
under the 1.38 this stage was asked to keep. The hybrid opens E's long top cover between the two
masses into D's black spine (a beam, a grille hatch over the L298N, six ribs, two rams, the flanks),
and the hull detailed here adds 78.5 g with a margin of 1.385. The spine saves about 19 g against
the full top, and it shows the driver and the wiring as mechanical detail, which is what the Hauler
language wanted.

| Build | Hull net | Margin | Stance | Spacer |
| --- | --- | --- | --- | --- |
| Today (Fusion chassis and deck) | 0 | 1.517 | | |
| Full Vanguard, round two | +97.8 g | 1.356 | | |
| Full Vanguard + buzzer | +101.8 g | 1.350 | | |
| Full Vanguard + full voice | +118.8 g | 1.326 | | |
| Full Vanguard + eye display | +106.8 g | 1.343 | | |
| **Spine hybrid, no voice** | **+78.5 g** | **1.385** | 0.2 mm | 2 mm |
| Spine hybrid + buzzer | +81.5 g | 1.380 | 0.3 mm | 2 mm |
| Spine hybrid + full voice (buzzer, speaker box, speaker, amplifier) | +94.2 g | 1.361 | 0.1 mm | 0 |
| Spine hybrid + speaker only | +91.2 g | 1.365 | 0.3 mm | 0 |
| Spine hybrid + eye display | +86.6 g | 1.372 | -0.3 mm | 2 mm |
| Spine hybrid + eye display + 6 g ballast in the speaker box | +99.9 g | 1.353 | 0.2 mm | 2 mm |
| Spine hybrid + eye display + buzzer + 2 g ballast | +98.9 g | 1.354 | 0.2 mm | 2 mm |
| Spine hybrid + eye display + full voice | +103.9 g | 1.347 | 0.3 mm | 2 mm |

Net is the hull and its options minus the Fusion chassis and deck it replaces, with 6 g of screws
and inserts and an estimate for each option's leads. Margin is `sim/report.py` `torque_report()`
with that mass (stall torque still the quoted 0.8 kgf cm, not measured). Stance is round two's
check: the smallest distance, over a full crank turn, from the centre of mass to the edge of the
feet's support; above 0 it stands at every phase. The full Vanguard rows with options are round
two's margin scaled by mass, not re-measured. Source: `hardware/cad/hull/check.json`.

## What was built

CadQuery source in [`hardware/cad/hull/`](../../hardware/cad/hull/), to the contract in
[`FUSION_PROMPT_HULL.md`](../../hardware/cad/FUSION_PROMPT_HULL.md):

| File | What it makes |
| --- | --- |
| `keel.py` | the keel and the deck: the Fusion chassis and deck with every one of their 25 keep zones copied (bearing seats, post pockets, cradles, inserts, board mounts, chain reliefs, switch), faceted corners, two chin inserts |
| `masses.py` | E's two armoured masses on the deck screws, roof down without supports |
| `spine.py` | D's spine between them |
| `head.py` | the droid head, its chin, the eye window and bezel, the mast |
| `livery.py`, `glyphs.py` | inlays, raised lettering (`NAME = "P.O.T.R.O."` and `PROJECT / OLIVAW / PTR-4` in `config.py`) |
| `voice.py` | the voice provision (below) |
| `pieces.py` | every piece: spool, print orientation, colour swaps |
| `build.py` | `step/1-body/hull_<piece>.step`, `stl/1-body/hull_<piece>.stl` (print orientation), `hull_assembly.step` (robot frame), `replaces.txt`, `pieces.json`; `--manual`, `--render` |
| `check.py`, `balance.py` | the proof (below) |
| `slicecheck.py` | every STL through the OrcaSlicer command line |
| `printlist.py` | the print list per colour, [`hardware/print/`](../../hardware/print/README.md) |

21 printed pieces are always fitted: keel, deck, front mass, rear mass, spine, head, chin, bezel,
eye lens, status window, mast, name plate, model plate, six inlays, four caps (one print), battery
spacer. Two more are optional (speaker box and lid).

| | |
| --- | --- |
| ![Side](img/hull-side.png) | ![Top](img/hull-top.png) |
| ![Back](img/hull-back.png) | ![Mid-stride, crank at 90 degrees](img/hull-stride.png) |

## The eye

The head frames a 0.96 inch SSD1306 module (128 x 64) for the
olivaw-eyes kit's (`../olivaw-eyes`) `Layout::CYCLOPS` lens eye. Round two's visor opening
(26 x 9 mm) was shorter than the panel's active area, so the head grew 9 mm taller and the window
is now the active area plus 1 mm all round (23.7 x 12.9 mm), under a black bezel hood that widens
at 45 degrees. Four standoffs on a 24 mm square behind the front take the module with M2 x 5
self-tapping screws; its four wires run along the ceiling and out of the open back to the deck
(I2C0: SDA GPIO 32, SCL GPIO 33, per the eyes kit's `docs/integration/potro.md`).

The display is optional. Without it an ice-blue blank lens, with a ring and a pupil on its face,
fills the window and the head looks finished; that is how the hero picture shows it.

![The eye display fitted, the lens eye lit](img/hull-eye.png)

The module's 8 g `[measure]` sit at the very nose, and the battery spacer cannot take the centre of
mass back far enough (the pack has only 1 mm of play each way). With the display, fit the speaker
box at the tail: with the speaker in it, it balances; empty, it needs 6 g of steel (washers or
nuts, weighed on the kitchen scale), or 2 g with the buzzer. `check.py` finds that ballast in 2 g steps and reports it.

## The voice provision

Nothing depends on it; the hull is complete without it.

- Buzzer (KY-006 `[measure]`): two card guides under the tail roof, the board slides up and is held
  with hot glue, the can faces three slots in the tail's back wall. It moved from round two's
  head cheek to the tail: its 2 g at the nose cost stance, at the tail they help.
- Speaker box: sealed, 12.1 cm3 inside (the voice kit suggests about 15: the room under the rear
  roof, beside the switch and behind the spine's beam, does not allow more), with a port in the
  lid. It hangs from two bosses that are always printed under the rear roof, with two M3 x 6
  self-tapping screws. Optional print, black PLA+.
- PAM8403 amplifier: on the box's outer wall.

## Balance

The hull is heavier at the front than the chassis and deck it replaces, and the walker's stance
leaves the centre of mass about a millimetre each way. Round two assumed the battery could move
3 to 10 mm in its tray; in the Fusion model it has 1 mm of play at each end. So the balance came
from the hull itself: 1.2 mm skins instead of 1.6, a smaller head and chin, the buzzer and the
name plate moved to the tail, the front mass's inner end moved forward, and a 2 mm printed spacer
at the tray's front wall that sets the pack 1 mm back. `check.py` picks the spacer per build (0, 1
or 2 mm) and the table above lists it.

## Printing

Every piece fits a 200 x 200 bed and prints without supports: the masses roof down (every face
looking up at least 45 degrees steep, which is why they are boxier than the round-two concept), the
spine top down with 50 degree lips and 45 degree ribs, the head face down. Two checks:

- `check.py` looks at every downward face shallower than 45 degrees and asks whether there is
  material in the 45 degree cone below it; a flat bridge up to 20 mm wide passes only if its held
  edges enclose it. It was tried on known bad cases (a mass roof up, a 20 degree rib, a cantilever)
  and flags them.
- `slicecheck.py` slices every STL with the OrcaSlicer 2.5.4 command line (0.2 mm layers, four
  walls, 40 % infill, supports off) and reads the slicer's warnings. Every piece slices without
  one. It too was tried on a bad orientation (the front mass roof up), which Orca flags as
  "floating regions".

The print list, by colour and packed on plates, is [`hardware/print/`](../../hardware/print/README.md):
about 404 g in all (49 g white, 85 g orange, 263 g black, under 1 g ice blue and yellow, 5.6 g
TPU). The name and model plates are one print each: pause at 1.6 mm and swap to orange for the
letters. P.O.T.R.O. is longer than the first name, JANSEN, so its letters are 7 mm high instead of 8:
at 8 mm the plate would run into the mast.

## The checks

`uv run --python 3.12 --with cadquery --with fonttools --with shapely --with pyvista --with scipy python hardware/cad/hull/check.py`

| Check | Result |
| --- | --- |
| Keep zones (24 of the chassis, 1 of the deck) against the Fusion STEP | 25, identical in volume and area |
| Legs, exact sweep at 120 crank angles | 4.65 mm (at least 4) |
| Chains | 15.4 mm (at least 6) |
| Fixed parts (boards, switch, battery, motors, posts, tray) | nearest 1.6 mm, the keel's corner facet to a TT motor |
| Bed, 200 x 200 x 220 | every piece fits |
| Supports | none needed |
| Pieces overlapping | none |
| Thinnest lettering stroke | 1.07 mm (at least 0.8) |
| Name and model plates | 100 % and 98 % of the back on the rear mass's flat faces (at least 95 %: panel lines run under the model plate's edge); name plate 2.2 mm from the mast (at least 1) |
| Battery spacer | 2.0 mm, pack 1 mm back, within the tray's play |
| Margin without voice | 1.385 (at least 1.38) |
| Stance without voice | 0.2 mm |

Warnings (builds that are optional, not failures): the full voice stands by only 0.1 mm, and the
eye display stands only with its ballast.

## For Fusion

The owner's Fusion prompt ([`FUSION_PROMPT_HULL.md`](../../hardware/cad/FUSION_PROMPT_HULL.md))
imports `hardware/cad/step/1-body/hull_assembly.step` (21 bodies in the robot frame, no transform,
coloured per spool) and removes the bodies listed in `hardware/cad/hull/replaces.txt` (`chassis`,
`deck`). The per-piece files are `hardware/cad/step/1-body/hull_<piece>.step` and
`hardware/cad/stl/1-body/hull_<piece>.stl`. Until Fusion has run, the manual and the pictures use
`hardware/cad/model/walker-assembly-hull.step`, the Fusion assembly with the two bodies swapped by
`build.py --manual`. Fusion's own `chassis` and `deck` exports are left as they are; the print
list says not to print them.

## Pictures

`docs/design/work/stage-b/render.sh` renders the colour pictures with Blender (Cycles), adapted
from ESTEL's renderer: `build.py --render` writes the walker and the hull as meshes in the robot
frame, `pose_meshes.py` moves the legs to the mid-stride crank angle with the repository's linkage
solver, and the materials are the brand tokens. The manual's cover takes the hero.

## Honest notes

- The masses are boxier than round two's concept E: printing roof down without supports means a
  single top plane and 45 degree bevels everywhere else.
- Skins are 1.2 mm (three walls of a 0.4 mm nozzle), down from 1.6, to save mass. Whether they are
  stiff enough on two screws per mass is a bench question.
- The battery has 1 mm of play each way, not the 3 to 10 mm round two assumed; round two's spacer
  figures were wrong.
- The full voice stands by 0.1 mm; check it on the bench before trusting it on a slope.
- The speaker box is 12.1 cm3, below the voice kit's suggested 15.
- The spine goes in between the masses through slots in their end walls: the rear mass has to be
  set down just behind its place and slid forward. Not test-fitted.
- Inlay fit (0.1 mm clearance, glued), the 1.07 mm letter strokes and the bezel were not
  test-printed.

## What was not verified

- Nothing was printed, built or weighed.
- The checks are static and kinematic: no walking, shake or drop test.
- Fusion was not run, so the import into the Fusion design is untested.
- The display module's sizes (board, glass, active area, hole pitch, mass) are catalogue values
  `[measure]`; so are the buzzer, speaker and amplifier.
