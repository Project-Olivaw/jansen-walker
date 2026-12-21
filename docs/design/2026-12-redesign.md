# Jansen walker: three body concepts (stage A)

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
