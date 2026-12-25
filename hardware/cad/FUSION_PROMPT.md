# CAD prompt: Claude Desktop + Autodesk Fusion connector

Copy everything inside the box below into Claude Desktop with the Fusion connector attached. It is
written to produce a **parametric** design (User Parameters), so a number can be changed and the
parts re-exported instead of redrawn. The numbers come from [`../params.toml`](../params.toml) and
from `python3 sim/report.py`. If a dimension changes in Fusion, change it there too and re-run
`python3 sim/test_linkage.py`.

Before you start, **measure with calipers** and overwrite every parameter marked `[measure]`:

- the TT motor: shaft diameter and width across the flats, stub length each side, gearbox
  thickness and width, distance from the shaft to the gear end;
- one heat-set insert of each size you will use (outer diameter and length);
- the 627ZZ and 623ZZ bearings (outer diameter, to tune the press fit);
- the L298N hole pitch, the ESP32 DevKit board, the buck module and the battery.

Print the three test pieces in the last section before printing anything else.

**Changed since the prompt was written:** `press` is gone. One press fit for both bearings did not work in a
print, so each seat has its own diameter: `brg_seat` and `pin_brg_seat`, read from `../params.toml` (`[bearings]`).
Wherever the prompt says `brg_od - press` or `pin_brg_od - press`, read those. `fit_bearing` is now cut out of the
keel by [`seats.py`](seats.py).

---

```text
You are helping me design the 3D printed parts of a four-leg walking robot that uses Theo
Jansen's leg linkage. Please build it in Autodesk Fusion as a parametric design. Use Fusion User
Parameters for every dimension listed below (exact names given), create one component per part,
add joints so I can turn the cranks and watch the legs move, check for interference through a
full crank turn, then export each printed part as STEP and STL. Work in millimetres. Build it in
the order given, and stop to tell me if a dimension cannot work instead of silently changing it.

## What the robot is

A long, narrow, open-top tub (the chassis) holds two small yellow "TT" gear motors, one at the
front axle and one at the rear axle. Each motor has an output shaft that sticks out of BOTH sides
of its gearbox. On each shaft end sits a printed coupler with a chain sprocket. The coupler turns
a crank arm on the outside of the chassis wall, through a 627ZZ ball bearing (7 x 22 x 7 mm)
pressed into the wall. So there are four cranks, one at each corner. Two printed chains, one along
each side inside the tub, tie the front sprockets to the rear sprockets, so all four cranks turn
together and the two motors share the load.

Each crank drives one Jansen leg: eleven fixed lengths, made of two rigid triangles and four
bars, with one fixed pivot on a post that stands off the chassis wall. The front legs reach
FORWARD of the front axle. The rear legs are their mirror image and reach BACKWARD of the rear
axle, so the robot looks the same from the front and from the back. The two cranks on one side
are parallel; the left and right cranks on one axle are 180 degrees apart. Because the rear legs
are mirrored, this makes diagonal legs step together (a trot).

A flat deck screws on top of the tub and carries the electronics. A tray under the tub carries
the battery.

## Coordinate frame

Origin on the chassis centre line, midway between the two axles, at axle height.
+X forward, +Y to the robot's left, +Z up.
- Front axle: the line X = +axle_spacing/2, Z = 0, along Y. Rear axle: X = -axle_spacing/2.
- The fixed pivot of each FRONT leg is forward of and below the front axle: X = axle X + ja,
  Z = -jl. The fixed pivot of each REAR leg is behind and below the rear axle: X = axle X - ja,
  Z = -jl.
- The robot walks forward when the top of each crank moves forward (like a wheel rolling
  forward). All four cranks turn the same way.

## User parameters (mm unless noted)

Linkage (Jansen's proportions, scale 1.0 mm per unit; these are pivot-centre to pivot-centre):
- ja = 38      (axle to fixed pivot B, horizontal)
- jl = 7.8     (fixed pivot B below the axle)
- jm = 15      (crank radius, axle O to crank pin A)
- jj = 50      (bar j: A to C)
- jk = 61.9    (bar k: A to E)
- jb = 41.5    (upper triangle side B to C)
- jd = 40.1    (upper triangle side B to D)
- je = 55.8    (upper triangle side C to D)
- jc = 39.3    (bar c: B to E)
- jf = 39.4    (bar f: D to F)
- jg = 36.7    (lower triangle side E to F)
- ji = 49      (lower triangle side E to G, G is the foot)
- jh = 65.7    (lower triangle side F to G)
- crank_angle = 0 deg   (front-left crank; the skeleton is driven by this)

Layer stack (distances along Y, outward from the outer face of the chassis side wall):
- crank_gap = 0.5        (wall to crank arm)
- crank_thk = 6          (crank arm thickness)
- layer_thk = 4          (thickness of every bar and triangle)
- layer_gap = 0.5        (one M3 washer between layers)
- bar_wid = 10           (width of bars j, c, f and of the triangle rails)
- k_wid = 8              (width of bar k)
- k_bow = 4              (bar k is an arc; this is its sagitta)
- eye_dia = 12           (round end of every bar and triangle corner)
- boss_dia = 6           (pivot boss that a neighbouring member turns on)
- pivot_bore = 6.3       (bore that turns on a boss)
- pivot_play = 0.2       (extra boss length so the screw clamps the boss, not the member)
- insert_eye_thk = 6     (an eye that holds a heat-set insert is thickened to this)
- post_body_dia = 10
- post_neck_dia = 8

Chassis:
- axle_spacing = 64
- inner_wid = 64
- wall = 3
- floor = 3
- axle_above_floor = 18  (axle centre above the inside floor)
- inner_depth = 36
- end_overhang = 62      (each axle to the inside of the nearer end wall)
- corner_rad = 14
- brg_boss = 5           (inward boss at each bearing seat; wall + boss = 8)

Bearings:
- brg_od = 22            [measure] (627ZZ)
- brg_id = 7
- brg_wid = 7
- pin_brg_od = 10        [measure] (623ZZ)
- pin_brg_id = 3
- pin_brg_wid = 4
- press = 0.05           (bearing seat diameter = outer diameter - press)

TT motor (yellow, 1:48, dual shaft):
- tt_thk = 18.8          [measure] (gearbox thickness, along the shaft)
- tt_wid = 22.5          [measure] (gearbox width; vertical once mounted)
- tt_gear_len = 37       [measure] (yellow gearbox length)
- tt_total_len = 70      [measure] (gearbox plus motor can)
- tt_shaft_from_end = 11.5  [measure] (shaft centre from the gear end of the gearbox)
- tt_shaft_dia = 5.4     [measure]
- tt_shaft_flats = 3.7   [measure] (across the two flats)
- tt_stub = 9            [measure] (shaft length beyond each gearbox face)
- fit = 0.15             (added to printed sockets that take a shaft or a key)

Drive:
- chain_pitch = 8
- sprocket_teeth = 10
- roller_dia = 4
- chain_inner_wid = 6
- chain_links = 26       (per chain)
- sprocket_y = 21        (sprocket centre plane, distance from the centre line)
- coupler_len = 17.3

Fasteners:
- m3_clear = 3.4
- insert_hole = 4.0      [measure] (for an M3 insert of outer diameter 4.6)
- insert_depth = 6.5
- insert_boss = 9.2      (minimum material diameter around an insert)
- The longest screw I own is M3 x 20. Do not design anything that needs a longer one.

Electronics:
- l298n_pcb = 43, l298n_hole_pitch = 37 [measure], l298n_height = 27
- esp32_len = 52, esp32_wid = 28.5      [measure] (ESP32 DevKit V1, 30 pin)
- buck_len = 43, buck_wid = 21          [measure]
- batt_len = 106, batt_wid = 34, batt_hgt = 24   [measure] (3S LiPo 2200 mAh)

## Step 1: skeleton (component "skeleton", no bodies)

Make one sketch on the XZ plane for the FRONT-LEFT leg and constrain it with the linkage
parameters so that changing crank_angle moves every point. Points:
- O: the front axle centre.
- B: fixed, ja forward of O and jl below it.
- A: on a circle of radius jm about O. crank_angle is measured from the rearward horizontal,
  positive when the top of the crank moves forward.
- C: jj from A and jb from B, the solution ABOVE the line A-B.
- E: jk from A and jc from B, the solution BELOW the line A-B.
- D: jd from B and je from C, the solution on the far side of B from the axle (further forward).
- F: jf from D and jg from E, the solution further from B (lower and further forward).
- G: ji from E and jh from F, the lower solution. G is the foot.

Check values. Offsets from the axle O, written as (forward, up):

  crank_angle = 0:    A (-15.00, 0.00)   B (38.00, -7.80)   C (24.01, 31.27)
                      D (74.79, 8.14)    E (26.95, -45.52)  F (59.23, -28.05)
                      G (43.16, -91.76)
  crank_angle = 180:  A (15.00, 0.00)    B (38.00, -7.80)   C (54.93, 30.09)
                      D (75.60, -21.75)  E (65.32, -36.06)  F (96.76, -54.98)
                      G (33.73, -73.52)

If your sketch does not reproduce both rows to within 0.05 mm, a wrong solution branch was
picked: fix it before modelling anything. The lowest the foot ever gets is 91.8 below the axle,
and the foot path is about 63 long on its flat part and 22.5 high.

The other three legs:
- Front-right: the mirror image of front-left about the XZ plane, with its crank at
  crank_angle + 180.
- Rear-left: the mirror image of front-left about the YZ plane (X becomes -X), drawn as its own
  constrained sketch. Its crank is PARALLEL to the front-left crank (same direction, not
  mirrored): constrain rear O-A parallel and equal to front O-A. Its points C, D, E, F, G use the
  mirror-image solution branches.
- Rear-right: the mirror image of rear-left about the XZ plane, crank at crank_angle + 180
  (parallel to the front-right crank).

Check values for the REAR-LEFT leg at crank_angle = 0, offsets from the rear axle (forward, up):
  A (-15.00, 0.00)   B (-38.00, -7.80)  C (-54.93, 30.09)  D (-75.60, -21.75)
  E (-65.32, -36.06) F (-96.76, -54.98) G (-33.73, -73.52)
So at crank_angle = 0 the front-left foot is on the ground and the rear-left foot is lifted
about 18; the rear-right foot is on the ground with the front-left one.

Because of the mirroring, the front-left and rear-right legs use identical parts (the "_L"
set), and the front-right and rear-left legs use identical parts (the "_R" set, mirror images
of the "_L" set).

## Step 2: leg layers

Every leg member is a flat plate parallel to the XZ plane. Outward from the wall's outer face:

  crank arm   Y offset 0.5 to 6.5
  layer X     7.0 to 11.0     bar k
  layer Y     11.5 to 15.5    bars j, c, f
  layer Z     16.0 to 20.0    upper triangle, lower triangle

Which members meet at each pivot, from the wall outward:
- A (crank pin): crank arm, k, j
- B (fixed post): post, c, upper triangle
- C: j, upper triangle
- D: f, upper triangle
- E: k, c, lower triangle
- F: f, lower triangle

Pivot rule (used at C, D, E, F): the INNER member of the pivot carries a round boss of boss_dia
that points outward and passes through the other member or members, which have a pivot_bore hole
and turn on the boss. The boss is longer than the stack it passes through by pivot_play. An M3
button-head screw with a washer goes in from the OUTSIDE, through the boss (m3_clear hole), into
a heat-set insert in the inner member. The screw clamps the washer on the end of the boss, so the
outer members are trapped but free to turn. The eye that holds the insert is thickened to
insert_eye_thk on its INNER face (towards the wall). All screw heads end up on the outside face
of layer Z, where nothing sweeps past them.
- C, D, F: boss on the bar (layer Y), length layer_gap + layer_thk + pivot_play = 4.7. M3 x 12.
- E: boss on bar k (layer X), length 2 * (layer_gap + layer_thk) + pivot_play = 9.2. It passes
  through bar c and the lower triangle. M3 x 16.

## Step 3: parts

### chassis (component "chassis")
1. Open-top tub. Inside: inner_wid wide, axle_spacing + 2 * end_overhang long, inner_depth deep.
   Wall and floor thicknesses as given. The inside floor is axle_above_floor below the axles.
   Round the four vertical corners with corner_rad (outside). Fillet the floor-to-wall inside
   edge 2 mm.
2. Four bearing seats, one where each axle crosses each side wall. Each is a round boss
   30 mm in diameter that thickens the wall INWARD by brg_boss, with a through bore of 12 and a
   pocket of brg_od - press, brg_wid deep, opened from the INSIDE, so the bearing is pressed in
   from inside the tub and stops against a 1 mm lip at the outer face. The outer face of the wall
   stays flat.
3. Four post pads, one per leg, centred on each fixed pivot B: on the INSIDE of the wall, a pad
   12 x 30 x 6 (long side vertical) that thickens the wall to 9 for two heat-set inserts
   (insert_hole, from the outside) at 10 above and 10 below B. On the OUTSIDE, a 2 mm deep
   pocket 10.3 wide x 30.3 high centred on B that the post flange drops into.
4. Motor cradles. Each motor stands on its narrow edge with its shaft along Y on the axle line,
   gearbox centred on the centre line, motor can pointing AWAY from the middle of the robot
   (front motor can points forward, rear motor can points rearward), so each can lies in the
   end_overhang space. Build a cradle from the floor that
   supports the gearbox underside (the gearbox bottom is at Z = -tt_wid/2) and locates it in X
   with a wall at the gear end and a wall behind the gearbox, each tt_thk + 0.4 apart in Y by
   side cheeks 3 mm thick. Leave the shaft stubs and the can free. Two posts beside the gearbox
   (in X, clear of the chain corridor) rise to the gearbox top and take one heat-set insert each
   for the motor clamp.
5. Keep a clear corridor for each chain: from 15 to 27 from the centre line in Y, on both sides,
   over the full length between the axles and 16 beyond each axle, from the floor to the rim.
   The post pads are further out than that and do not enter it.
   Nothing may enter it except the couplers and sprockets.
6. Four deck bosses in the corners with heat-set inserts opening upward, top flush with the rim.
7. Four heat-set insert bosses on the inside floor (opening downward through the floor) on a
   116 x 40 rectangle centred on the origin (116 along X), for the battery tray. They sit
   under the motor cans, outside the chain corridors.
8. For a later version with steering: on the inside of each side wall, 14 mm from the REAR axle
   towards the middle and at axle height, a pocket 4.5 x 4.5 x 2 for a hall sensor, with a 2 mm
   wire slot up to the rim. Not used now.
9. Drain and wire holes: one 8 mm hole in the floor at the origin.

### motor_clamp (2 off)
A bridge that sits on the two cradle posts and presses on the top of the gearbox, 3 mm thick
over the gearbox, with two m3_clear holes. M3 x 12 into the post inserts.

### coupler (4 off, identical)
A turned shape along Y, coupler_len long, body 14 in diameter.
1. Motor end: a socket for the TT shaft, tt_stub - 1 deep: a circle of tt_shaft_dia + fit cut
   by two flats tt_shaft_flats + fit apart.
2. Wall end: a 10 mm diameter face that bears on the bearing's inner ring. In that face, a
   key socket 3 deep: a circle of 7 + fit cut by two flats 5.5 + fit apart. Behind the key
   socket, an insert_hole bore for a heat-set insert, running through to the shaft socket.
   The key flats are parallel to the shaft flats.
3. A sprocket, integral, centred sprocket_y from the centre line once installed: sprocket_teeth
   teeth for chain_pitch and roller_dia (pitch diameter 25.89), tooth thickness
   chain_inner_wid - 0.6, tips rounded. Put a raised dot on the sprocket face in line with the
   key flats, for timing.
4. For the later steering version: a 3.1 x 2.2 deep magnet pocket in the sprocket's wall-side
   face, 9 from the axis, under the timing dot.

### crank (4 off, identical)
1. A flat arm crank_thk thick with two round ends of 16 diameter, centres jm apart.
2. Axle end, inner face: a 10 mm diameter ring raised crank_gap high (it bears on the bearing's
   inner ring through the wall bore), and from it a sleeve of brg_id diameter and brg_wid + 1
   long that fits the bearing bore, ending in a key 3 long with two flats 5.5 apart that enters
   the coupler's key socket. An m3_clear hole runs through the axis. On the outer face, a
   counterbore 6.2 diameter x 2 deep so the screw head sits below the surface. This matters: bar
   k sweeps directly over the axle. M3 x 20 from outside into the coupler insert.
3. Pin end: a heat-set insert opening on the OUTER face. The crank pin is an M3 x 16 screw.
4. Mark an arrow on the outer face pointing from the axle to the pin. The key flats are
   perpendicular to the arrow.

### pin_spacer (12 off)
A ring 5 outer diameter, 3.2 bore, 0.5 thick. Three go on each crank pin: crank arm, spacer, bar
k bearing, spacer, bar j bearing, spacer, washer, screw head. They touch only the inner rings.

### bar_k (4 off: 2 as drawn, 2 mirrored)
Layer X. Pivot centres A and E are jk apart. The bar is an ARC, not straight: its centre line
bows k_bow to one side at mid-length. The bow is on the side AWAY from the fixed pivot B (with the
front-left leg at crank_angle = 0 that is the rear-lower side). Reason: the post at B passes through this
layer and a straight bar would come within 5.9 of its centre. Width k_wid, thickness layer_thk.
- End A: eye 16 diameter with a pocket pin_brg_od - press, pin_brg_wid deep, for a 623ZZ.
- End E: eye of insert_boss + 3 diameter thickened to insert_eye_thk on the inner face, with a
  heat-set insert, and the 9.2 long pivot boss on the outer face.

### bar_j (4 off: 2 + 2 mirrored)
Layer Y, straight, pivot centres jj apart, bar_wid wide.
- End A: 16 eye with a 623ZZ pocket, as bar k.
- End C: insert eye with the 4.7 pivot boss on the outer face.

### bar_c (4 off: 2 + 2 mirrored)
Layer Y, straight, pivot centres jc apart. Both ends are plain eyes of eye_dia with pivot_bore
holes: end B turns on the post, end E turns on bar k's boss.

### bar_f (4 off: 2 + 2 mirrored)
Layer Y, straight, pivot centres jf apart. Both ends are insert eyes with a 4.7 pivot boss on
the outer face (ends D and F).

### upper_triangle (4 off: 2 + 2 mirrored)
Layer Z. An open triangular frame with corners B, C, D (sides jb, jd, je), rails bar_wid wide,
corners rounded to eye_dia, inside corners filleted 3. All three corners have pivot_bore holes.

### lower_triangle (4 off: 2 + 2 mirrored)
Layer Z. An open triangular frame with corners E, F, G (sides jg, ji, jh), same construction.
Corners E and F have pivot_bore holes. Corner G is the foot: replace the eye with a foot blade
30 wide along Y (extending 10 inward and 20 outward from the layer), 12 long along the walking
direction and 4 thick, whose underside is 4 below point G and horizontal when the leg is at
crank_angle = 0. Add a T-shaped rail under the blade for the foot pad to slide onto.

### foot_pad (4 off, TPU)
A sole 32 x 14 x 5 that slides onto the foot rail, with a ribbed underside.

### pivot_post (4 off, identical)
Axis along Y, printed standing up.
1. Flange 10 x 30 x 2 that drops into the wall pocket, with two m3_clear holes 20 apart. Fixed
   with two M3 x 8 into the wall inserts.
2. Body post_body_dia in diameter from the wall face to 7.0 from the wall (the inner face of
   layer X).
3. Neck post_neck_dia in diameter from 7.0 to 11.5 (through layer X).
4. Journal boss_dia in diameter from 11.5 to 20.2 (through bar c and the upper triangle, plus
   pivot_play).
5. An m3_clear hole along the whole axis. At the FLANGE end, an insert_hole bore 8 deep with a
   heat-set insert pressed in from that end and sunk 1.5 below the flange face. An M3 x 20 with
   a washer goes in from the outside end of the journal and engages the insert by about 4.5.

### chain_link (52 off, identical) and chain_pin
One link type that chains with itself, chain_pitch between hinge axes:
- one end is a barrel roller_dia in diameter and chain_inner_wid - 0.4 long, bore 2.1;
- the other end is a fork of two plates 1.6 thick, chain_inner_wid apart, bore 1.9, that
  straddles the next link's barrel;
- plates 6.5 high, ends rounded.
The pin is a 10 mm length of 1.75 mm filament pushed through and flared with a hot tool at both
ends; model it as a reference cylinder only.

### deck (component "deck")
A plate 3 thick that covers the tub, same outline, four m3_clear holes over the deck bosses
(M3 x 8). On top:
- four standoffs 4 high with heat-set inserts on the l298n_hole_pitch square, at the middle;
- a tray with two clip rails for the ESP32 board in front of it, USB socket facing forward;
- a tray with two clips for the buck module behind it;
- a 20 x 13 rectangular cut-out for a rocker switch near the rear edge;
- two 12 x 6 slots, one above the end of each motor can, for the motor wires;
- one 10 x 6 slot at the rear for the battery lead.

### battery_tray (component "battery_tray")
An open cradle under the floor for a pack batt_len x batt_wid x batt_hgt lying along X, with
1 mm clearance, 2.4 walls, open at the rear for the lead, two slots for a 20 mm hook-and-loop
strap, and four lugs with m3_clear holes on the 116 x 40 pattern. M3 x 8 into the floor
inserts.

## Step 4: assembly and checks

1. Insert two TT motors, four 627ZZ and eight 623ZZ bearings as simple reference components.
2. Assemble all four legs on the skeleton, as laid out in Step 1. Add a revolute joint at
   every pivot. Link the four crank joints so one input turns all of them the same way, with
   the right cranks 180 degrees from the left ones.
3. Turn crank_angle through 360 degrees in 10 degree steps and run an interference check at
   each step. The only contact allowed is between parts that share a pivot. Report the smallest
   gap found between: bar k and the post neck (expect about 1.6), the two triangles of one leg
   (expect about 2), bars c and f (expect about 3), the front and rear legs on one side, any
   leg member and the chassis.
4. Check that with the robot standing on its lowest feet, the underside of the battery tray is
   at least 35 above the ground.
5. Report the volume and printed mass of every part (PETG 1.27 g/cm3, PLA 1.24 g/cm3, TPU
   1.21 g/cm3; structural parts at 4 walls and 40 percent infill), the total, and the centre of
   mass of the whole robot including two 30 g motors, a 175 g battery in the tray and 55 g of
   electronics on the deck. The centre of mass should be within 10 of X = 0 and Y = 0.

## Step 5: printing rules to design by

Printer: Creality Ender-3 V3 KE, 220 x 220 x 240 bed, 0.4 nozzle.
- No part larger than 200 x 200 x 220.
- Structural parts: walls at least 2.4, inside corners that carry load filleted at least 2.
- Overhangs no steeper than 45 degrees, bridges no longer than 30, no supports on visible faces.
  Chamfer the underside of any feature that sticks out of a vertical wall.
- Clearances: 0.2 for sliding fits, 0.4 between shells.
- Heat-set inserts only in solid structure, with at least insert_boss of material around them.
- Layers are the weak direction: flat leg members print flat on the bed.
- Materials: PETG for chassis, deck, battery tray, motor clamps, couplers, cranks, posts and
  chain; PLA for the triangles and bars; TPU for the foot pads.

## Step 6: exports

Export each printed part as STEP and STL (mm, high refinement), one file per distinct part, with
mirrored parts as separate files ending in _L (front-left and rear-right legs) and _R
(front-right and rear-left legs):
chassis, deck, battery_tray, motor_clamp, coupler, crank, pin_spacer, pivot_post, chain_link,
bar_k_L/_R, bar_j_L/_R, bar_c_L/_R, bar_f_L/_R, upper_triangle_L/_R, lower_triangle_L/_R,
foot_pad. Also export the whole assembly as walker-assembly.step. Print orientation: chassis
floor down; deck top face down; coupler with the motor socket up; crank with the outer face
down; post flange down; every leg member with its flat face down and bosses up; chain link on its
side. Save everything into the repository folder hardware/cad/stl/.

Also give me three test pieces as separate STLs, to print first:
- fit_bearing: a 30 mm ring with the 627ZZ pocket and a 16 mm ring with the 623ZZ pocket;
- fit_shaft: a 14 mm cylinder with the TT shaft socket;
- fit_pivot: one boss_dia boss with an insert eye, and one eye with a pivot_bore hole.

Finally, list anything you had to change from this description and why, and any parameter you
added.
```

---

## After Fusion

1. Put the exports in `stl/`.
2. Print the three `fit_*` pieces and adjust the bearing seats, `fit` and `pivot_bore` until the bearing
   presses in by hand with firm pressure, the TT shaft pushes in without play, and the pivot turns
   freely with no wobble. Put the final values in `params.toml` and in Fusion.
3. Copy the reported masses into `[mass]` in `params.toml` and re-run `python3 sim/report.py`.
   If the torque margin falls below 1.5, swap the 3S pack for a lighter 2S one before anything
   else.
4. If Fusion's check values in Step 1 did not match, the fault is in the sketch, not in the
   numbers: `sim/test_linkage.py` verifies them.
