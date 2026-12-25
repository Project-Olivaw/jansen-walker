# Jansen walker: three body concepts (stage A)

> **Name.** The robot is now P.O.T.R.O. (POTRO, model PTR-4; see the [README](../../README.md)). This
> page was written when it was the Jansen walker and is kept as written: its plates read JANSEN and JW-1.
>
> **Round two** ([below](#round-two-a-hull-not-a-box-with-things-on-it)) replaces these three
> concepts: the owner asked for a body designed as one machine, without a cage.
>
> **Decided (stage B):** E Vanguard with D Hauler's spine in the middle, detailed for printing in
> [`2026-12-stage-b-vanguard.md`](2026-12-stage-b-vanguard.md).

**Status: concepts for the owner to choose from. Nothing on the robot changes yet.** The tub, the
deck, the legs, the drive and every file under `hardware/` are exactly as they were; these are
massing models (main volumes, silhouette, chamfers, panel lines and the name plate), not printable
parts. They were built, checked and drawn by the scripts in [`work/`](work/).

The brief, from the owner: the chassis "looks like a curved box", make it more science fiction and
more interesting, keep the mechanism working, keep the legs. The three concepts below take three
different routes and all of them bolt on: the structural tub stays.

![The three concepts, same view, same scale](img/concepts.png)

## What does not move

Everything a shell must respect, read from `hardware/params.toml`, the Fusion assembly
(`hardware/cad/model/walker-assembly.step`) and `sim/linkage.py`:

| | |
| --- | --- |
| Tub | 194 x 70 mm outside, z -21 to 18 (axle at z 0); deck plate on top, z 18 to 21 |
| Legs, swept through a full crank turn | x within +-145.3, y within +-57.4 (screw heads included), z from -100.8 (ground) to 39.8 |
| Above the deck | the legs stay below z 39.8 everywhere and below z 23 for x within +-40 (between the leg pairs) |
| In front of and behind the tub | above z -40 no leg comes closer than 42 mm to the centre line ahead of x 90 (behind x -90) |
| Under the tub | the feet reach up to about z -60 at y +-23 to 25; nothing moves inside y +-20 |
| Chains | inside the tub (y +-16 to 26), so no outside part can touch them |
| Electronics on the deck | L298N heat sink to z 52, ESP32 headers to z 37, rocker switch at x -76, y 19 |
| Fixing points | the four deck screws at x +-88, y +-26 (M3 into inserts in the tub corners) and the four tray screws at x +-58, y +-20 under the tub |
| Torque | margin 1.517 at 824 g (`sim/report.py`); 1.3 is reached at 961 g, so **137 g** is the most any shell may add |

Every concept uses only the deck screws (and C the tray screws). The deck screws get longer:
M3 x 12 through a 4 mm foot (or M3 x 16 where two parts stack), instead of M3 x 8.

## The references, in words

The owner's pictures are not copied into this repository; they are described here.

- **Image 12** (stock art, artist unknown): a quadruped with a boxy armoured hull in white and
  grey with orange and yellow panels, a sensor head on the front of the hull with one large camera
  lens, a small periscope on top, and big round covers over the hips.
- **Image 13** (a fan model, artist unknown): an orange armoured body inside a black tubular roll
  cage that also wraps the head, red lamps, an antenna, cables left in view, cylindrical hubs.
- **Roadmap sketches** (`roadmap/sketches/`): `sk-walker-serie` (a machine, not a pet; the dome
  is the face; joints that read), `sk-caminante-bloques` (a block cut by chamfers, sharp outside
  and radiused inside, the vertical slab, prints without supports), `sk-cuadrupedo-zancudo` (two
  sensor pods give a face and a heading; a slung body; keep the mass together).

What is taken is the language: a head with a lens, layers of panels at different depths, a cage,
chamfer-cut blocks. None of the three is a copy of a picture. The brand rule "a cute robot, never
a weapon" shaped the sensors: one big eye or two short eye drums, never long barrels.

## How the concepts were made and checked

`work/run.sh` does everything below in about fifteen minutes and writes nothing outside
`docs/design/` and a temporary folder.

1. **Build** (`work/build.py`, CadQuery): each concept (`work/concept_a.py`, `_b`, `_c`, shared
   helpers in `work/geo.py`) is built in the robot frame. Shells are "three-view" solids: a side,
   a top and a front outline, each convex, intersected, so every chamfer is a flat face that prints
   cleanly. The L298N, the ESP32 DevKit, the MP1584EN buck, the rocker switch and the 3S pack come
   from the makerkit parts library (`olivaw-makerkit/kit/cad`), placed where
   `docs/manual/tools/hardware.py` puts the boards today.
2. **Pose** (`work/pose.py`): the Fusion assembly's meshes are posed at any crank angle by moving
   each leg member rigidly onto the joint positions `sim/linkage.py` solves, with the phasing of
   `params.toml` (left and right opposed, rear legs mirrored). At 180 degrees the front-left leg
   lands exactly on the front-right leg's Fusion pose, which checks the mapping.
3. **Check** (`work/check.py`):
   - swept clearance: 120 crank angles (every 3 degrees), all four legs with their bearings,
     spacers, screws and washers, both surfaces sampled at 0.8 mm and every pair closer than 8 mm
     measured again exactly. A result over 8 mm is the sampled distance (good to about 0.6 mm);
   - static parts: tray, motors, chains, posts, boards, switch and battery (the tub and deck are
     the faces the concepts stand on, so they are left out);
   - camera field of view: a 70 x 55 degree frustum from the concept's lens, looking forward,
     against the legs at 60 crank angles and the concept's own parts (a typical OV2640 camera
     module sees about 66 degrees diagonally, so this is generous);
   - mass and centre of mass, and the torque margin from `sim/report.py`'s own `torque_report()`
     on a copy of the parameters with the added mass (`params.toml` itself is not edited in
     stage A);
   - print size against 200 x 200 x 220 mm, in the stated print orientation.
4. **Draw** (`work/render.py`): the manual's renderer (`docs/manual/tools/scene.py`) with a
   stand-in `project.py` that adds one colour per concept part, so spool colours come from the
   brand tokens. The contact sheet uses the same lights with a fixed camera, so the three share one
   scale.

Masses: PLA+ 1.24, PETG 1.27 g/cm3 as `CAD_REPORT.md`; thin shells print solid, thicker parts as
four walls and 40 % infill (15 % for the cosmetic pods of C). The base is the repository's 824 g
with its centre of mass at (0.1, 0.0, -11.7) mm from the CAD report.

**Not verified:** nothing has been printed or weighed; the bought-part sizes are still the
`[measure]` values; the stall torque behind every margin is a quoted figure; the walker has no
camera yet, so the field of view is for a future one.

## A: Rig

**What it is.** An open black roll cage over the deck, a faceted sensor head with one big camera
eye between the front legs, and a power pack with the model plate between the rear legs. The tub
stays in view, the boards stay in view under the cage (the machinery is part of the look), and
everything is small and quick to print. It answers image 13 (the cage that wraps the head, the
antenna, the lamps, the exposed boards) and the head of image 12.

| Three-quarter front | Side |
| --- | --- |
| ![A, three-quarter front](img/a-front.png) | ![A, side](img/a-side.png) |
| **Top** | **Closest leg pose (three-quarter rear)** |
| ![A, top](img/a-top.png) | ![A, legs at the closest pose](img/a-stride.png) |

- **Head:** 46 x 44 x 40 mm shell, open at the back, on a black PETG neck that the two front deck
  screws clamp. The 29 mm bezel and 17 mm ice-blue lens mark where a camera can go later; the head
  has room for a small camera board behind the lens.
- **Cage:** two flat side hoops (186 mm, the longest part), four cross bars, two head guards that
  bolt to the front of the hoops and run over the head, an antenna with a yellow tip, two ice-blue
  lamp lenses on the front bar. The hoops stand on the head neck and the tail mount, so the two
  deck screws at each end are M3 x 16.
- **Name and plate:** "JW-1" debossed 0.6 mm on both sides of the head (8 mm letters); "PROJECT /
  OLIVAW / JW-1" debossed on the back of the power pack (6 mm letters, three lines).
- **Switch and USB:** both stay open to the fingers; nothing covers the deck.

| Part | Role | Spool | Print orientation | Print size, mm | Mass, g |
| --- | --- | --- | --- | --- | --- |
| `a_head_shell` | cosmetic shell | White PLA+ | open back face down, no supports | 40 x 44 x 45 | 14.4 |
| `a_eye_bezel` | cosmetic | Black PLA+ | flange down | 29 x 29 x 8 | 2.2 |
| `a_eye_lens` | cosmetic | Ice blue matte PLA | flat | 17 x 17 x 2 | 0.6 |
| `a_head_neck` | carries the head | Black PETG | plate down, no supports | 30 x 62 x 13 | 7.2 |
| `a_tail_pack` | cosmetic shell | White PLA+ | open front face down, no supports | 34 x 60 x 35 | 15.1 |
| `a_tail_mount` | carries the tail | Black PETG | plate down, no supports | 28 x 62 x 21 | 9.1 |
| `a_cage_side_L`, `_R` | light structure | Black PETG | flat, outer face down | 186 x 38 x 11.5 | 11.6 each |
| `a_guard_L`, `_R` | head guard | Black PETG | flat | 61 x 14 x 5 | 1.6 each |
| `a_cage_cross_F`, `_M`, `_R`, `_H` | light structure | Black PETG | top face down | 9 x 65 x 8 | 2.5 each |
| `a_lamps` | lamp lenses | Ice blue matte PLA | flat | 7 x 31 x 2.5 | 0.2 |
| `a_antenna`, `a_antenna_tip` | cosmetic | Black PETG, yellow matte PLA | lying down | 52 x 3.5 | 0.8 |

| Check | Result |
| --- | --- |
| Added mass | **+86 g** (910 g all up, +10.4 %) |
| Torque margin (`sim/report.py`) | **1.37** (was 1.52; limit 1.3) |
| Centre of mass | (1.1, 0.0, -7.5) mm: 1.0 mm forward, 4.2 mm higher; 93 mm above the ground |
| Closest leg, full turn | **18.8 mm** (front-right crank to the right hoop, crank 267 degrees) |
| Fixed parts | rocker switch bezel 0.5 mm from the tail mount and 2.2 mm from the left hoop foot (by design, see below); ESP32 2.9 mm from the head neck; nothing else within 8 mm |
| Camera field of view, 70 x 55 degrees | clear: no leg point and no cage bar inside it at any crank angle |
| Bed | every part fits 200 x 200 mm |


## B: Carapace

**What it is.** Two armoured humps, one over each pair of legs, reaching out over the legs like a
shell, a lower saddle between them with a window onto the drive board, a sensor prow between the
front legs with a black visor and one lens, and a tail with the plate. Seen from the side the
walker gets shoulders, hips and a head instead of a box; the box is hidden and the orange legs
come out from under the armour. It answers image 12 (the armoured hull, the head on its front,
layered panels at different depths) and the low, wide stance of `sk-caminante-bloques`.

| Three-quarter front | Side |
| --- | --- |
| ![B, three-quarter front](img/b-front.png) | ![B, side](img/b-side.png) |
| **Top** | **Closest leg pose (three-quarter rear)** |
| ![B, top](img/b-top.png) | ![B, legs at the closest pose](img/b-stride.png) |

- **Humps:** underside at z 43.5, 3.7 mm over the highest point any leg reaches; 117 mm wide,
  so they cover the legs' outer screw heads (y 57.4). Each hump stands on two tubes that take the
  deck screws (M3 x 12 through a 4 mm floor, driven through a 6.6 mm hole in the roof). The front
  hump carries the prow, the rear hump the tail.
- **Saddle:** 57.5 mm high, 3 mm under the humps, open at both ends (the ESP32's header pins pass
  under its front end), with a window over the L298N heat sink: the drive board stays in the air
  and in view. Four tabs screw it to the humps.
- **Name and plate:** "JANSEN" debossed on both 45 degree shoulders of the front hump (8 mm
  letters); "PROJECT / OLIVAW / JW-1" on the back of the tail (6.5 mm letters).
- **Switch and USB:** a 22 x 24 mm finger port in the rear hump over the rocker switch (the rocker
  is 35 mm below the roof); the USB port needs the front hump off (two screws).

| Part | Role | Spool | Print orientation | Print size, mm | Mass, g |
| --- | --- | --- | --- | --- | --- |
| `b_shell_front` | hump + prow, on two deck screws | White PLA+ | roof down, no supports (all chamfers 45 degrees or steeper) | 102 x 117 x 56 | 48.0 |
| `b_shell_rear` | hump + tail, on two deck screws | White PLA+ | roof down, no supports; the tail top bridges 12 mm | 86 x 117 x 56 | 40.5 |
| `b_saddle` | cosmetic, screwed to both humps | White PLA+ | roof down | 80 x 68 x 28 | 13.1 |
| `b_visor` | cosmetic | Black PLA+ | front face down | 10 x 48 x 2 | 1.2 |
| `b_lens` | cosmetic | Ice blue matte PLA | flat | 9 x 9 x 1.5 | 0.1 |

| Check | Result |
| --- | --- |
| Added mass | **+103 g** (927 g all up, +12.5 %) |
| Torque margin | **1.35** |
| Centre of mass | (1.3, 0.0, -5.5) mm: 1.2 mm forward, 6.2 mm higher; 95 mm above the ground |
| Closest leg, full turn | **4.2 mm** (front-left upper triangle to the front hump's underside, crank 60 degrees); between 4.2 and 6.5 mm at every angle |
| Fixed parts | rocker switch bezel 0.5 mm from the rear-left tube's flat (by design); ESP32 6.4 mm, L298N heat sink 7.6 mm |
| Camera field of view | clear at every crank angle |
| Bed | every part fits; the humps are the largest (117 mm wide) |

## C: Sentinel

**What it is.** A tall, narrow, chamfer-cut torso standing on the deck between the legs, in two
stepped blocks (a tall front block and a lower, narrower rear one), the name large down its side,
two short sensor drums on its brow as eyes, and a V-shaped keel under the tub that replaces the
battery tray and carries the pack 6.4 mm lower. It answers `sk-caminante-bloques` (the vertical
slab cut from a block), `sk-cuadrupedo-zancudo` (two pods give a face and a heading; the slung
body) and the faceted head of image 12.

| Three-quarter front | Side |
| --- | --- |
| ![C, three-quarter front](img/c-front.png) | ![C, side](img/c-side.png) |
| **Top** | **Closest leg pose (three-quarter rear)** |
| ![C, top](img/c-top.png) | ![C, legs at the closest pose](img/c-stride.png) |

- **Torso:** front block 76 mm high and 62 mm wide (the cranks pass 4.5 mm outside it), rear
  block 60 mm high and 58 mm wide; both are open where they meet and at the bottom, both stand on
  two deck screws (M3 x 12). The rear block stops at x -66.5, so the rocker switch stays outside
  it. Vents over the heat sink, two panel lines a side.
- **Eyes:** two octagonal drums 24 mm across, 34 mm long, set into sockets in the front block and
  held from inside by a black PETG yoke. Left: ice-blue lens (a camera later), right: yellow lens
  (a range sensor later). They are short on purpose: long tubes would read as barrels.
- **Keel:** white PETG, 2.4 mm walls, on the four tray screws (same inserts). Its floor is 44.8 mm
  above the ground, against the tray's 51.4 mm (`hardware/cad/CAD_REPORT.md`); no minimum is
  written down anywhere, so whether 6.6 mm less is fine on a rug is an open question. The feet
  come to z -60 at y 23 to 25, so the V bottom is 20 mm wide.
- **Name and plate:** "JANSEN" debossed down both sides of the front block (10 mm letters, the
  largest of the three); "PROJECT / OLIVAW / JW-1" on the rear block's back face (6 mm). Seen
  from low behind, the rocker switch hides part of "JW-1": detailing should move the plate up.
- **Switch and USB:** the switch is outside the torso; USB needs the front block off (two screws).

| Part | Role | Spool | Print orientation | Print size, mm | Mass, g |
| --- | --- | --- | --- | --- | --- |
| `c_torso_front` | cosmetic shell, two deck screws | White PLA+ | roof down, no supports | 103 x 68 x 55 | 30.4 |
| `c_torso_rear` | cosmetic shell, two deck screws | White PLA+ | roof down, no supports | 82 x 68 x 39 | 16.3 |
| `c_pod_L`, `_R` | cosmetic, 15 % infill | White PLA+ | on the back face | 24 x 24 x 34 | 5.9 each |
| `c_pod_yoke` | holds the pods | Black PETG | flat | 14 x 58 x 4 | 2.8 |
| `c_bezel_L`, `_R` | cosmetic | Black PLA+ | flat | 20 x 20 x 5.5 | 0.8 each |
| `c_lens_L`, `_R` | camera / range windows | Ice blue / yellow matte PLA | flat | 13 x 13 x 2 | 0.3 each |
| `c_keel` | structure: carries the battery | White Rapid PETG | open top up, no supports (V faces 61 degrees) | 156 x 60 x 35 | 47.5 |

| Check | Result |
| --- | --- |
| Added mass | **+111 g printed, -26 g tray = +85 g** (909 g all up, +10.3 %) |
| Torque margin | **1.38** |
| Centre of mass | (2.2, 0.0, -9.4) mm: 2.1 mm forward, 2.3 mm higher (the torso raises it, the lower pack takes back about 1.2 mm); 91 mm above the ground |
| Closest leg, full turn | **4.5 mm** (front-left crank to the front block's lower edge, crank 60 degrees); 4.5 to 7.7 mm over the turn |
| Fixed parts | ESP32 module 1.1 mm inside the front block's lower chamfer (to widen in detailing); switch bezel 0.5 mm from the rear-left foot (by design); the pack's lead runs through the keel's rear slot |
| Camera field of view | clear: the nearest leg is 65 degrees below the left eye's axis |
| Bed | every part fits |

## Side by side

| | A: Rig | B: Carapace | C: Sentinel |
| --- | --- | --- | --- |
| Look | open frame, boards in view, a head with one big eye | armour humps over the legs, the box hidden, a prow with a visor | a tall faceted torso, two eyes, a keel |
| Added mass | +86 g | +103 g | +85 g net |
| Torque margin (1.52 today, 1.3 limit) | 1.37 | 1.35 | 1.38 |
| Centre of mass rise | 4.2 mm | 6.2 mm | 2.3 mm |
| Closest leg over a full turn | 18.8 mm | 4.2 mm | 4.5 mm |
| Printed parts (new) | 17, the largest 186 mm | 5, the largest 117 x 102 mm | 10, the largest 156 mm |
| Structure touched | none (deck screws get longer) | none (deck screws get longer) | the battery tray is replaced |
| Switch, USB, battery | all open | finger port, front hump off, as today | open, front block off, battery in the keel |
| Camera-ready | yes, one eye | yes, one lens in the visor | yes, two eyes |

All three keep every leg, crank, axle, post, bearing, sprocket, chain and motor cradle where it
is, clear the legs by more than 3 mm through a full turn, leave the chains untouched (they run
inside the tub, more than 8 mm from any new part), keep the torque margin over 1.3 and fit the
bed. The deck screws go from M3 x 8 to M3 x 12 (B, C) or M3 x 16 (A, where two plates stack):
both lengths are already in the owned kit (`docs/manual/README.md`), four more of each.

## Recommendation: detail B, the Carapace

B is the one that answers the owner's complaint. A and C put something on top of the box; B hides
the box. From the side the walker gets shoulders and hips with the orange legs coming out from
under them, a head in front and a tail behind, which is what images 12 and 13 have and the
current robot lacks. It is also the simplest to make: five parts, three big ones, every one
printed roof down without supports, all bolted to the four deck screws that exist today.

What it costs, and what detailing would fix:

- **Mass.** +103 g is the most of the three; the margin is 1.35. Detailing would take 10 to 15 g
  out (a 1.6 mm skin with ribs only where the screws land, smaller tubes), and the 2S 1000 mAh
  pack already listed in `hardware/cad/CAD_REPORT.md` (about 110 g less, margin near 1.75) would
  give back all of it. Weigh the first hump before printing the
  second.
- **Clearance.** 4.2 mm over the upper triangles is enough for a printed part but not generous:
  keep the hump underside a parameter tied to the leg envelope, not a typed number.
- **Access.** Move the finger port's rim so a fingertip reaches the rocker, or put a small
  push-rod key in it; make the front hump the "lid" that comes off for USB.
- **Borrow from the others.** A's 29 mm bezel and larger lens would make the prow's eye read from
  across a room; C's idea of the name large on a vertical face could go on the tail.

If the owner prefers to keep the boards on show, A is the safe second: the lightest, the widest
clearance and nothing to remove for the switch or USB.

## How it would be built (stage B)

Nothing here needs a Fusion rebuild. The shells are new parts that bolt to the existing deck
screws, so the detailed version would be a CadQuery package of its own (for example
`hardware/cad/shell/`, with its own STL, STEP and report), generated from `params.toml` and the
leg envelope like these scripts. Only the BOM changes (longer deck screws, a few M3 inserts in the
shells). C would also need a CadQuery replacement for the Fusion battery tray, and the tray would
leave the print list. Detailing will add: 2.2 mm walls behind every lettering (the 0.6 mm deboss
leaves 1.0 mm in a 1.6 mm skin), insert bosses and screw seats, the 0.4 mm clearance between
removable shells, chamfers on bed edges, a `[measure]` re-check of the switch bezel against the
0.5 mm flats, and a full CAD report.

The name could also be raised 0.6 mm in orange on an up-facing face: none of the three shells
prints with its name face up (they print roof down), so that would be a small separate name plate
printed flat, with the colour swap at the last 0.6 mm.

## Open questions for the owner

1. Which concept, or which mix (for example B with A's big eye)?
2. Is a 1.35 to 1.38 torque margin acceptable until the TT motors are measured, or should the
   chosen body wait for the bench torque test or the 2S pack?
3. Will a camera really go in the head? The ESP32 DevKit on the deck has no camera connector, so
   it would be a second board (an ESP32-CAM, for example), and that sets the head's inside size
   in stage B.
4. Is reaching the rocker through a port acceptable (B), or should the switch move to the tail
   (a deck change, so a Fusion edit)?
5. Colours: all three keep white body, orange legs, black frame and drive, with ice blue and
   yellow only on lenses and the antenna tip. Should the name be orange (a separate plate)?
6. C only: is 44.8 mm of ground clearance under the keel enough for the floors it will walk on?

## Kit gaps found (not changed here)

- `scene.shot()` always fits and crops the camera to the parts, so two models cannot be drawn at
  one scale; `work/render.py` has a `fixed_shot()` for the contact sheet. A `fixed_scale` option
  in the kit would remove the copy.
- The manual tools have no way to pose a moving mechanism; `work/pose.py` does it for this walker
  from `sim/linkage.py`. A kit hook ("move these parts with these joints") would let any manual
  show a pose.

## Round two: a hull, not a box with things on it

**Status: three concepts for the owner to choose from. Nothing under `hardware/` changed.** The
owner's answer to round one: "those are ideas", but go with something that could come from Arc
Raiders, Star Wars or Halo; no cage (it is not needed, and it makes the robot harder to build and
more fragile); the base body should be great and interesting from the start.

![Round two, three concepts at one scale: three-quarter front and side](img/round2-concepts.png)

### Why round one did not work

All three round-one concepts left the rectangular tub as it was and bolted shapes onto it: a cage
(A), humps (B), a torso (C). From any angle the tub was still there, so the robot still read as a
box with things on it. Round two changes the body itself: the tub becomes a faceted **keel** that
is the structural chassis, and the armour above it is shaped as one machine with shoulders over the
front legs, a body, hips over the rear legs and a head forward.

### The design language, in my own words

Only the language is taken. None of the three concepts uses a recognisable shape from the three
sources: no walker head from the films, no vehicle from the games, no specific machine.

- **Arc Raiders (the machines).** Heavy industrial plating, cut with deep chamfers and laid in
  layers so one panel always sits on top of another. The mechanism is not hidden: dark joints,
  rams and spines show between the plates. The "face" is a cluster of sensors of different sizes
  rather than eyes. Everything looks made to do a job, and a little worn.
- **Star Wars (walkers and droids).** A silhouette you can read from twenty metres: one strong
  mass, a head or cockpit pushed forward on a chin or a neck. Long flat slab sides broken by
  recessed bands, vents and small greebles so the size reads. Asymmetry used once and on purpose
  (one antenna, one dish), never everywhere.
- **Halo (the UNSC side).** Hard, angular faceting with no rounded toy shapes. Thick bevelled
  edges, armour plates that overlap like scales so you see their edges and the shadow under them,
  and a visor slit rather than a face.

Common to all three, and what the round-one concepts lacked: a hierarchy (one big mass, a few
medium ones, many small details), plates at different depths, and a head that gives the machine
a heading.

### What every concept shares: the keel and the deck

`work/round2/hull.py` builds the new structural keel from today's tub. It is not drawn again from
scratch. Every functional interface is carved out of `hardware/cad/step/1-body/chassis.step` as a
"keep" zone and copied bit for bit; only the outside of the ends changes:

- the R14 corners become 45 degree facets (8 mm legs), so the keel is an octagon in plan;
- the lower end edges get a 9 mm 45 degree chamfer, closed inside by a new 3 mm skin that stays
  more than 4 mm from the motor can;
- two windows in the floor under the motor cans (21 x 18 mm), where the floor carries nothing.

The deck (`hull.deck()`) is the Fusion deck with the same corner facets and three windows where it
carries nothing (x -61 to -30, -11 to 15 and 34 to 73): about 4 g lighter, and the windows let air
past the L298N and the buck.

**The proof.** `hull.keep_proof()` compares, inside each keep zone, the new part with the old one
by volume and by surface area. They must be equal. The last run checked 25 zones (24 on the keel, 1 on the deck); all 25 are identical (`work/round2/build2.py proof`, result in `keep_proof.json`).

| Keep zone (each is a box or cylinder round the interface) | Count |
| --- | --- |
| 627ZZ bearing seat, its diameter in `hardware/params.toml`, front and rear, left and right | 4 |
| Post flange pocket and its two inserts | 4 |
| Deck screw insert | 4 |
| Side wall the crank runs against (31 to 35.6 mm off the centre line, x within 86) | 4 |
| Motor cradle with its cheeks, clamp posts and tray inserts | 2 |
| Chain relief | 2 |
| Hall sensor pad and wire slot | 2 |
| Drain and wire hole | 1 |
| Rim under the deck | 1 |
| Deck: the whole plate except its three windows | 1 |

So the bearing bores, post holes, cradle faces, chain paths, deck and tray screws, the battery
tray (unchanged, still the Fusion part), the switch cut-out and the wire paths are today's. The
ESP32's USB port keeps its place on the deck; every concept leaves it open from the side or
behind a lift-off piece.

**What this means for the Fusion scripts.** The final hull will be a CadQuery part that
supersedes the Fusion `chassis` and `deck`. Following `hardware/cad/FUSION_PROMPT_HULL.md`, it
would live in `hardware/cad/hull/`, export `hull_<piece>.step` and `.stl` plus
`hull_assembly.step` in the robot frame, and `hardware/cad/hull/replaces.txt` would read
`chassis` and `deck` for every concept here (the battery tray stays a Fusion part). The Fusion
scripts keep the legs, cranks, couplers, sprockets, chains, bearings, posts and motors; once the
owner runs that prompt, Fusion imports the hull instead of modelling the tub and deck, and stops
exporting their print files. Nothing in Fusion changes in this round.

**Balance.** The walker stands on two diagonal feet for most of the turn, and the line between
them passes within half a millimetre of the middle of the robot, so the centre of mass must stay
within about 0.5 mm of x = 0 (`work/round2/stance.py`). A head out front moves it forward by 1 to
3 mm. Every concept puts it back by sliding the battery a few millimetres rearwards in its tray
(the tray is open at the back; a printed spacer of that thickness sits against the front wall).
Today's walker has 0.4 mm of static margin; without the voice the concepts have 0.4 to 0.5 mm, so they balance as well as today. D's spacer is 4 mm, E's 4.5 mm and F's 7.5 mm.

### D: Hauler (Arc Raiders language)

![D, three-quarter front](img/r2-d-front.png)

| Side | Top | Back | Mid-stride |
| --- | --- | --- | --- |
| ![](img/r2-d-side.png) | ![](img/r2-d-top.png) | ![](img/r2-d-back.png) | ![](img/r2-d-stride.png) |

An industrial work machine. Two heavy armour masses ride over the leg pairs: the shoulders lean
forward and the hips lean back (each is sheared 0.22 and 0.12), which gives a hunched stance with
the weight over the front. Each mass is a core between the legs with a crest, two pauldron plates
standing 1.6 mm proud of it over the legs (the layered look), skirts that hang outside the upper
leg triangles and a chest plate. Between them the drive stays in view under a black spine: a box
beam with three fins and two dummy rams, the "exposed mechanism" of the language. The head is low
and forward on a ribbed black neck, with a sensor cluster for a face: one big ice-blue lens in a
bezel, two small sensors and a yellow status light. A power pack with vents sits behind the hips,
on a black bumper. JANSEN is on the hips, the PROJECT OLIVAW / JW-1 plate on the power pack.

| Piece | Spool | Prints | Size (mm) | Mass (g) |
| --- | --- | --- | --- | --- |
| `d_keel`, `d_deck` | black PETG | as the chassis and deck today | 194 x 70 x 39, 194 x 70 x 12 | 116.8, 35.2 |
| `d_shoulder` | white PLA+ | roof down, no supports | 68 x 135 x 47 | 32.7 |
| `d_hip` (switch well) | white PLA+ | roof down, no supports | 61 x 135 x 36 | 27.1 |
| `d_spine` | black PETG | on its side | 84 x 37 x 62 | 10.3 |
| `d_head`, `d_neck` | white PLA+, black PETG | open back down; on its side | 41 x 42 x 36, 20 x 20 x 26 | 11.5, 2.9 |
| `d_tail`, `d_tail_mount` | white PLA+, black PETG | open front down; flat | 30 x 56 x 36, 45 x 44 x 22 | 10.6, 2.9 |
| face, lens, sensors, status light | black, ice blue, yellow PLA | flat | up to 23 x 31 x 4 | 2.2 |
| name and model plates | white PLA+, letters orange after a swap at 2.0 mm | flat | 52 x 14, 47 x 28 | 5.1 |
| inlays (stripes, 01, hazard), caps, sleeve | orange, black, yellow PLA; bought sleeve | flat | small | 2.4 |

Every piece fits the 200 x 200 mm bed.

### E: Vanguard (Star Wars language)

![E, three-quarter front](img/r2-e-front.png)

| Side | Top | Back | Mid-stride |
| --- | --- | --- | --- |
| ![](img/r2-e-side.png) | ![](img/r2-e-top.png) | ![](img/r2-e-back.png) | ![](img/r2-e-stride.png) |

One long wedge hull: pointed in plan at the front, rising from z 58 at the nose to z 74 over the
rear half, with flat slab sides outside the legs. The sides are broken by two recessed bands and a
row of vents, the top by panel lines, a hatch and three small greebles. A black rail runs along the
nose crest. One sensor mast stands on the left rear corner, the only asymmetric thing on the robot.
The head is a wide, flat droid head with a black visor band and one big eye, carried forward of the
hull on a black chin mount that bolts to the keel's front end. JANSEN sits on the sloped nose (the
plate follows the slope), PROJECT OLIVAW / JW-1 on the flat rear deck. The hull splits at x -12
into a front and a rear piece for the bed; the front piece lifts off for the USB port.

| Piece | Spool | Prints | Size (mm) | Mass (g) |
| --- | --- | --- | --- | --- |
| `e_keel`, `e_deck` | black PETG | as the chassis and deck today | 194 x 70 x 39, 194 x 70 x 12 | 116.8, 35.2 |
| `e_hull_front` | white PLA+ | roof down, no supports | 116 x 129 x 40 | 37.9 |
| `e_hull_rear` (switch well) | white PLA+ | roof down, no supports | 98 x 129 x 41 | 41.1 |
| `e_head`, `e_chin` | white PLA+, black PETG | open back down; on its side | 33 x 50 x 34, 23 x 16 x 24 | 9.7, 3.6 |
| `e_mast`, `e_spine` (nose rail) | black PETG | lying down | 32 x 10 x 10, 20 x 5 x 8 | 1.3 |
| face, lens, status light | black, ice blue, yellow PLA | flat | 19 x 43 x 4 | 1.8 |
| name and model plates | white PLA+, letters orange after a swap at 2.0 mm | flat (JANSEN follows the nose slope) | 58 x 16, 47 x 28 | 5.5 |
| inlays (chevrons, pinstripes, 01, hazard), caps, sleeve | orange, black, yellow PLA; bought sleeve | flat | small | 3.4 |

Every piece fits the 200 x 200 mm bed.

### F: Bastion (Halo language)

![F, three-quarter front](img/r2-f-front.png)

| Side | Top | Back | Mid-stride |
| --- | --- | --- | --- |
| ![](img/r2-f-side.png) | ![](img/r2-f-top.png) | ![](img/r2-f-back.png) | ![](img/r2-f-stride.png) |

Armour in overlapping scales. A big shoulder scale over the front legs laps backwards over a
lower waist scale, and a big hip scale over the rear legs laps forwards over it, so the waist is
the lowest point and both lips throw a shadow line onto it. Every scale is hexagonal in section
(crest, 45 degree bevels, a flatter fall to the edge) with thick bevelled ends; the lips are
undercut at about 55 degrees and are V-shaped in plan. The waist scale is black and carries a
grille over the L298N heat sink. The head is a low helmet with a brow ridge and a visor slit, on a
black chin. JANSEN is on the shoulder crest, PROJECT OLIVAW / JW-1 on the hip crest.

| Piece | Spool | Prints | Size (mm) | Mass (g) |
| --- | --- | --- | --- | --- |
| `f_keel`, `f_deck` | black PETG | as the chassis and deck today | 194 x 70 x 39, 194 x 70 x 12 | 116.8, 35.2 |
| `f_shoulder` | white PLA+ | roof down, no supports (lip undercut at about 55 degrees) | 58 x 129 x 39 | 28.3 |
| `f_hip` (switch well) | white PLA+ | roof down, no supports | 76 x 129 x 38 | 36.5 |
| `f_waist` (hex grille) | black PETG | roof down | 104 x 88 x 14 | 21.5 |
| `f_head`, `f_chin` | white PLA+, black PETG | open back down; on its side | 34 x 44 x 32, 17 x 14 x 24 | 10.5, 2.7 |
| face, lens, status light | black, ice blue, yellow PLA | flat | 19 x 32 x 4 | 1.1 |
| name and model plates | white PLA+, letters orange after a swap at 2.0 mm | flat | 52 x 14, 47 x 28 | 5.1 |
| inlays (stripes, 01, hazard), caps, sleeve | orange, black, yellow PLA; bought sleeve | flat | small | 2.2 |

Every piece fits the 200 x 200 mm bed. The waist scale rests under both lips; in stage B it gets
two clips so it cannot rattle.

### The optional droid voice

The owner may add a droid voice (the `olivaw-voice` kit, built separately). Every concept shows
where it goes, and nothing depends on it: the walker is built, balanced and checked without it,
and the voice parts can be left out without changing any other part. `work/round2/voice.py` adds
them; all sizes are catalogue values to `[measure]`.

| | Where | Parts |
| --- | --- | --- |
| Buzzer (the minimum voice) | in the head's left cheek, behind three 1.2 mm grille slots cut through the cheek | a KY-006 board (18.5 x 15 mm, buzzer about 12 mm round) in a printed frame that becomes part of the head in stage B |
| Speaker (optional) | at the back of the body, firing down out of its box: D in the power pack, E and F under the rear armour beside the switch well | a 1 W 8 ohm micro speaker (taken as 30 x 20 x 4.5 mm) in a sealed back box of about 15 cm3 net, with a 5.5 mm port tube through its side wall |
| Amplifier | on the deck behind the buck, on the 5 V rail, clear of the buck's standoffs and the rear deck screw | a Mini PAM8403 board (22 x 18 mm) |

The speaker does not go in the head, although the head is where a voice "belongs". The box and
speaker weigh about 12 g; at the head that moves the centre of mass forward by about 1.5 mm, more
than the battery spacer can take back, and it would fill the space the sensor face and a camera
need. At the back the same mass helps the balance. The buzzer is light enough for the head and is
what makes the head "talk".

![D, the voice parts with the armour drawn as a ghost](img/r2-d-voice.png)

| E | F |
| --- | --- |
| ![](img/r2-e-voice.png) | ![](img/r2-f-voice.png) |

| Concept | Variant | Net mass | Torque margin | Centre of mass x | Stance margin | Pack position that centres it |
| --- | --- | --- | --- | --- | --- | --- |
| D | no voice | +101.2 g | 1.351 | 0.0 mm | 0.5 mm | x -4.0 |
| D | buzzer only | +105.2 g | 1.345 | 0.6 mm | 0.1 mm | x -7.2 |
| D | full voice | +119.4 g | 1.325 | -1.2 mm | -0.2 mm | x +2.5 |
| E | no voice | +97.8 g | 1.356 | 0.0 mm | 0.4 mm | x -4.5 |
| E | buzzer only | +101.8 g | 1.350 | 0.6 mm | 0.1 mm | x -7.7 |
| E | full voice | +115.5 g | 1.330 | -0.4 mm | 0.3 mm | x -2.4 |
| F | no voice | +101.4 g | 1.350 | 0.0 mm | 0.5 mm | x -7.5 |
| F | buzzer only | +105.4 g | 1.345 | 0.5 mm | 0.2 mm | x -10.2 |
| F | full voice | +119.0 g | 1.325 | -0.5 mm | 0.2 mm | x -4.8 |

(The stance and centre of mass in each row are with the pack where the concept puts it; the last
column is where it should go for that variant. D with the full voice would want the pack 2.5 mm
forward of today's place, but it already sits 1 mm from the tray's front wall, so in D the
speaker box would move about 15 mm forward inside the power pack instead.)

What it costs:

- **Mass.** The buzzer and its pocket add 4.0 g; the whole voice adds about 18 g
  (pocket 2.0, buzzer 2.0, back box 8.6 to 9.2, speaker 3.5, amplifier 1.5), plus about 3 g of
  leads that are not modelled. The buzzer alone takes the torque margin to 1.345 to 1.350, just
  under or on the 1.35 line; the whole voice takes it to 1.325 to 1.330. So the voice either waits
  for the bench torque test, or stage B finds the grams (the pocket printed into the head instead
  of a separate frame saves about 1 g; using the armour's own walls as part of the back box saves
  3 to 4 g), or the walker runs on a lighter pack (see the open questions).
- **Clearance.** The voice parts sit inside the armour and the head, so they change no clearance
  to the legs or chains (the sweep above includes them). Inside, the tightest gaps are 0.85 mm from the buzzer pocket to the neck or chin, 0.4 to 0.8 mm from
  the speaker box to the armour skin above it, and 0.5 mm from the amplifier to the deck (it
  stands on 3 mm standoffs beside the buck's).
  The speaker box takes the space at the back that was free; the buzzer takes the lower half of
  the head's left side, so a camera board would go on the right.
- **Balance.** The voice moves the centre of mass, and the battery spacer is what puts it back:
  the table gives, for each case, where the pack must sit. The tray holds the pack from x 0 (today)
  back to about x -10, so every case fits, F with the buzzer only at the very end of the range.

### Livery and working detail

The owner's note on another robot ("a bunch of squared boxes", wanting sharper, more science
fiction looks with more soul) applies here too, so every concept carries a livery and the
details of a working machine (`work/round2/livery.py`):

- **Inlays, not paint.** Orange stripes and chevrons, a stencilled "01" (black, with the stencil
  bridges) and small yellow-and-black hazard marks are the outer 0.8 mm of the armour, taken out
  and printed as separate flat pieces in orange, black or yellow, then pressed or glued in. They
  sit on flat faces only (a stripe that crosses a fold is one piece per face), and they cost no
  mass: the armour loses what the inlay weighs.
- **Hex grilles where air is needed.** E over the L298N in its roof, F in the black waist scale
  over the L298N, D in the power pack's back wall.
- **Caps over the screwdriver holes.** Black plugs with a hex-socket head close the four holes
  down to the deck screws, so the armour shows its fixings.
- **A sleeved lead to the head**, a 4 mm braided loop from the deck's front edge to the head. It
  is real: the buzzer, the status light and a camera later need it.
- D's rams and spine, F's exposed black waist and E's mast stay as the visible mechanism.

| Concept | Orange | Stencil and hazard | Hex grille |
| --- | --- | --- | --- |
| D | a double stripe on each shoulder skirt | "01" on the hip skirts, hazard marks on both sides of the power pack | the power pack's back wall |
| E | two chevrons on the nose, a pinstripe between the bands on both slab sides | "01" on the left rear flank, hazard mark on the right rear flank | the roof over the L298N |
| F | a double stripe on each shoulder skirt | "01" on the hip skirts, hazard mark on the helmet's right cheek | the waist scale over the L298N |

The renders here are the manual's renderer (flat shading with ambient occlusion and outlines).
Photo-real colour renders in Blender are possible headless, and worth doing for the one concept
the owner picks, in stage B.

### The checks

All by `work/round2/run.sh` (about 45 minutes), against the real walker assembly and the real
linkage, with every voice part fitted (the worst case for clearance and mass):

| | D Hauler | E Vanguard | F Bastion |
| --- | --- | --- | --- |
| Net mass, no voice (round one's B: +103 g) | +101.2 g | **+97.8 g** | +101.4 g |
| Torque margin, no voice (1.35 is the floor) | 1.351 | **1.356** | 1.350 |
| Closest leg, full crank turn (exact, 120 angles) | 4.65 mm | 4.65 mm | 4.65 mm |
| Closest armour to a leg (1 mm cells, pessimistic) | 6.9 mm | 4.6 mm | 4.6 mm |
| Closest new material to a chain | 13.9 mm | 28.2 mm | 26.7 mm |
| Closest new material to a fixed part (posts, boards, switch, battery) | 2.5 mm | 2.5 mm | 2.5 mm |
| Camera field of view (70 x 55 degrees) blocked by | nothing | nothing | nothing |
| Every piece on the 200 x 200 mm bed | yes | yes | yes |
| Keep-zone proof | identical | identical | identical |

- **Legs.** The closest point in all three is the same: a post screw head at the keel's new
  corner facet, 4.65 mm at crank 0, so the facets set the limit, not the armour. Round one's B
  was 4.25 mm.
- **Chains.** They still run inside the keel; the kept chain reliefs are today's (proven
  identical), and no new material comes within 13.9 mm.
- **Fixed parts.** 2.5 mm from the keel's new facet to the front pivot post; 3.4 mm from D's spine
  to the L298N's terminal block; 5.5 mm from the deck's new corner to the rocker switch; 6.4 mm
  from F's waist to the L298N heat sink.
- **Torque.** `sim/report.py` with the added mass. The base robot meets 1.35 in all three, E with
  the most room. The voice does not (see above).
- **Stance.** `work/round2/stance.py`, every 3 degrees of crank: the centre of mass stays inside
  the two-foot support line by 0.4 to 0.5 mm, as today's 0.4 mm.
- **Screw tubes.** Every armour piece sits on two deck screws through vertical tubes with a 6.6 mm
  screwdriver hole (M3 x 12 through a 4 mm foot, as in round one). D's shoulders and hips lean,
  but the tubes and the switch well are added after the lean so they stay vertical over the deck
  screws and the switch.
- **USB and switch.** The ESP32's USB port is under the front armour piece in all three: two deck
  screws and it lifts off. The rocker is reached through a 20 x 22 mm well in the rear piece, the
  same in all three.

![Each concept mid-stride, at the crank angle where a leg comes closest](img/r2-e-stride.png)

### Side by side, and against round one

![Round two's favourite next to round one's B, same camera and scale](img/round2-hero.png)

| | D Hauler | E Vanguard | F Bastion |
| --- | --- | --- | --- |
| Language | Arc Raiders: heavy plates, exposed spine and rams, sensor-cluster face | Star Wars: one wedge hull, slab sides, one mast, droid eye | Halo: overlapping bevelled scales, visor slit |
| Reads as | a hunched work machine with a neck and a tail | a single armoured vehicle-creature | an armoured beetle |
| Main printed pieces | shoulder, hip, spine, head, neck, tail | front hull, rear hull, head, chin | shoulder, hip, waist, head, chin |
| Boards in view | yes, between the masses | no | no (grille only) |
| Mass and margin (no voice) | +101.2 g, 1.351 | +97.8 g, 1.356 | +101.4 g, 1.350 |

### Recommendation: E, the Vanguard

E is the one that is a body rather than parts on a body. From every view it is one hull: a wedge
that rises towards the rear, with the slab sides, recessed bands, the mast and the forward droid
eye doing what the Star Wars language does, so the machine has a front, a back and a heading
without any piece looking bolted on. It is also the lightest of the three (+97.8 g against round
one's +103 g, margin 1.356), the only one that still meets 1.35 with the buzzer fitted, and it
needs the fewest big prints: two hull halves, each on two deck screws.

What detailing (stage B) should fix in E:

- The black keel still shows from the side under the hull. Pulling the slab sides lower between
  the leg pairs, where the legs leave room, would hide more of it; it costs a few grams and needs
  the exact sweep again.
- The head is small for the hull. A 10 to 15 % larger head with the eye kept where it is would
  balance the silhouette; the spacer takes up the 1 mm the centre of mass moves.
- Weigh the first hull half before printing the second.

D is the second choice if the owner wants more character than cleanness: the neck, the tail and
the visible spine make it the most "alive", at 3.4 g more. F is the strongest Halo look, but it
needs the thickest spacer (7.5 mm, and 10.2 mm with the buzzer, the end of the tray).

### How it would be built (stage B)

The hull becomes a CadQuery package that supersedes the Fusion `chassis` and `deck`, following
`hardware/cad/FUSION_PROMPT_HULL.md`:

- source in `hardware/cad/hull/`, generated from `params.toml`, the leg envelope and the keep
  zones of this round (`work/round2/hull.py` is the start of it);
- outputs `hardware/cad/step/1-body/hull_<piece>.step` and `hardware/cad/stl/1-body/hull_<piece>.stl`
  for the keel, the deck and every armour piece, plus `hull_assembly.step` in the robot frame;
- `hardware/cad/hull/replaces.txt` reading `chassis` and `deck` (the battery tray stays the Fusion
  part, recoloured black);
- `hardware/cad/hull/check.py` with this round's keep-zone proof, sweep, chain, static, torque
  and stance checks.

Fusion keeps the legs, cranks, couplers, sprockets, chains, bearings, posts and motors. After the
owner runs the prompt in `FUSION_PROMPT_HULL.md`, Fusion imports the hull for motion studies and
the video, and stops exporting `chassis` and `deck`. Stage B also adds what concepts leave out:
insert bosses and screw seats in the armour, 0.2 mm clearance for each inlay, the waist and voice
clips, and a full CAD report.

### Open questions for the owner

1. Which concept: E (recommended), D or F, or a mix (for example E with D's neck and tail)?
2. The base robot meets 1.35 by 0.000 to 0.006. Should stage B wait for the bench torque test of
   the TT motors before committing the mass?
3. The voice: buzzer only (4 g, margin about 1.35), or the speaker too (18 g, margin 1.33)? The
   owner has five 2S 1200 mAh packs; one would weigh about 100 g less than the 3S 2200 and give
   all the mass back, but it runs the TT motors at 7.4 V instead of 11.1 V, so speed and torque
   need the bench check first. This is an option, not a recommendation.
4. The battery spacer is how every concept balances. Is a printed spacer at the tray's front
   wall acceptable, with a different thickness if the voice is fitted?
5. A camera in the head: the buzzer takes the left cheek, so the camera board would sit on the
   right. Does the owner want a camera, so stage B sizes the head for it?
6. The livery: are the "01" stencil, the hazard marks and the chevrons the right amount, or
   should they be fewer?

### What was not verified

- Nothing was printed or weighed. Masses are the estimate of round one (solid walls, 40 % infill)
  and catalogue values for the bought voice parts; every size marked `[measure]` is unmeasured.
- The checks are static and kinematic: no dynamic walking test, no shake test of the armour on two
  screws per piece, no drop test of the head on its neck or chin.
- The stance margin (0.4 to 0.5 mm) is as small as today's; the real walker's balance depends on
  the real pack, leads and screws.
- The inlay fit (press or glue, 0.2 mm clearance), the stencil bridges at 0.7 mm and the hex
  grille webs at 1.2 mm were not test-printed.
- The speaker box was sized for volume only; its sound, and the buzzer through three slots, were
  not tested. The `olivaw-voice` kit's final parts may differ.
- Fusion was not run, so the import of the hull into the Fusion design is untested.

### Kit gaps found (not changed here)

- `scene.shot()` draws ghosts in one fixed grey at 25 % opacity; a colour and opacity per ghost
  pattern would make x-ray figures (like the voice pictures) clearer.
- The kit has no decal or inlay helper (text or a shape cut as a thin layer from a curved part
  and printed in another colour); `work/round2/livery.py` does it for this repo.
- The manual renderer has no material or photo-real mode; a headless Blender path in the kit
  would give colour renders for every robot.
