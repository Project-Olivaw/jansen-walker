"""User Parameters of the Jansen walker, one per line: name | expression | unit | comment.

PROMPT repeats hardware/cad/FUSION_PROMPT.md and hardware/params.toml with the exact names, except
`press`: one press fit for both bearings did not work in a print, so each seat has its own diameter.
ADDED holds the parameters the build added; [measure] marks typical values to check with
calipers. Lengths are mm. The two bearing seats (SEATS) are read from hardware/params.toml.
"""

import os
import re

# -- the hull (hardware/cad/hull, CadQuery). False rebuilds the Fusion tub and deck as before. ----------
USE_HULL = True
HULL_STEP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "step", "1-body", "hull_assembly.step"))
HULL_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hull"))
# Fusion component -> the hull piece that replaces it; must list what hull/replaces.txt lists. Every
# other piece goes into the component "hull".
HULL_REPLACES = {"chassis": "hull_keel", "deck": "hull_deck"}
HULL_PACK_X = -1.0      # mm, the 2 mm battery spacer sets the pack back (hull/check.json, spacer.pack_x_mm)

PROMPT = """
ja | 38 mm | mm | axle to fixed pivot B, horizontal
jl | 7.8 mm | mm | fixed pivot B below the axle
jm | 15 mm | mm | crank radius, axle O to crank pin A
jj | 50 mm | mm | bar j: A to C
jk | 61.9 mm | mm | bar k: A to E
jb | 41.5 mm | mm | upper triangle side B to C
jd | 40.1 mm | mm | upper triangle side B to D
je | 55.8 mm | mm | upper triangle side C to D
jc | 39.3 mm | mm | bar c: B to E
jf | 39.4 mm | mm | bar f: D to F
jg | 36.7 mm | mm | lower triangle side E to F
ji | 49 mm | mm | lower triangle side E to G (G is the foot)
jh | 65.7 mm | mm | lower triangle side F to G
crank_angle | 0 deg | deg | front-left crank angle; drives the skeleton sketches
crank_gap | 0.5 mm | mm | wall to crank arm
crank_thk | 6 mm | mm | crank arm thickness
layer_thk | 4 mm | mm | thickness of every bar and triangle
layer_gap | 0.5 mm | mm | gap between layers
bar_wid | 10 mm | mm | width of bars j, c, f and of the triangle rails
k_wid | 8 mm | mm | width of bar k
k_bow | 4 mm | mm | sagitta of bar k
eye_dia | 12 mm | mm | round end of every bar and triangle corner
boss_dia | 6 mm | mm | pivot boss
pivot_bore | 6.3 mm | mm | bore that turns on a boss
pivot_play | 0.2 mm | mm | axial play of a pivot
insert_eye_thk | 6 mm | mm | material depth where a pivot holds a heat-set insert
post_body_dia | 10 mm | mm | pivot post body
post_neck_dia | 8 mm | mm | pivot post neck (through layer X)
axle_spacing | 64 mm | mm | front axle to rear axle
inner_wid | 64 mm | mm | tub inside width
wall | 3 mm | mm | tub wall
floor_thk | 3 mm | mm | tub floor (the prompt calls it "floor", which Fusion reserves for its floor() function)
axle_above_floor | 18 mm | mm | axle centre above the inside floor
inner_depth | 36 mm | mm | tub inside depth
end_overhang | 62 mm | mm | each axle to the inside of the nearer end wall
corner_rad | 14 mm | mm | tub outside corner radius
brg_boss | 5 mm | mm | inward boss at each bearing seat
brg_od | 22 mm | mm | [measure] 627ZZ outer diameter
brg_id | 7 mm | mm | 627ZZ bore
brg_wid | 7 mm | mm | 627ZZ width
pin_brg_od | 10 mm | mm | [measure] 623ZZ outer diameter
pin_brg_id | 3 mm | mm | 623ZZ bore
pin_brg_wid | 4 mm | mm | 623ZZ width
tt_thk | 18.8 mm | mm | [measure] gearbox thickness, along the shaft
tt_wid | 22.5 mm | mm | [measure] gearbox width (vertical once mounted)
tt_gear_len | 37 mm | mm | [measure] gearbox length
tt_total_len | 70 mm | mm | [measure] gearbox plus motor can
tt_shaft_from_end | 11.5 mm | mm | [measure] shaft centre from the gear end
tt_shaft_dia | 5.4 mm | mm | [measure] shaft diameter
tt_shaft_flats | 3.7 mm | mm | [measure] shaft across the two flats
tt_stub | 9 mm | mm | [measure] shaft length beyond each gearbox face
fit | 0.15 mm | mm | added to printed sockets that take a shaft or a key
chain_pitch | 8 mm | mm | chain pitch
sprocket_teeth | 10 | | sprocket teeth
roller_dia | 4 mm | mm | chain barrel diameter
chain_inner_wid | 6 mm | mm | between the fork plates
chain_links | 26 | | links per chain
sprocket_y | 21 mm | mm | sprocket centre plane from the centre line
coupler_len | 17.3 mm | mm | coupler length
m3_clear | 3.4 mm | mm | M3 clearance hole
insert_hole | 4 mm | mm | [measure] hole for an M3 heat-set insert (OD 4.6)
insert_depth | 6.5 mm | mm | blind hole depth for an insert
insert_boss | 9.2 mm | mm | minimum material diameter around an insert
l298n_pcb | 43 mm | mm | L298N board, square
l298n_hole_pitch | 37 mm | mm | [measure] L298N hole pitch
l298n_height | 27 mm | mm | L298N height
esp32_len | 52 mm | mm | [measure] ESP32 DevKit V1 length
esp32_wid | 28.5 mm | mm | [measure] ESP32 DevKit V1 width
buck_len | 43 mm | mm | [measure] buck module length
buck_wid | 21 mm | mm | [measure] buck module width
batt_len | 106 mm | mm | [measure] battery length
batt_wid | 34 mm | mm | [measure] battery width
batt_hgt | 24 mm | mm | [measure] battery height
"""

ADDED = """
wall_y | inner_wid / 2 + wall | mm | derived: outer face of the side wall from the centre line
lay_x | crank_gap + crank_thk + layer_gap | mm | derived: inner face of layer X (bar k)
lay_y | lay_x + layer_thk + layer_gap | mm | derived: inner face of layer Y (bars j, c, f)
lay_z | lay_y + layer_thk + layer_gap | mm | derived: inner face of layer Z (triangles)
insert_len | 5.7 mm | mm | [measure] length of the M3 heat-set insert
collar_h | insert_eye_thk - layer_thk | mm | collar under a pivot boss; holds the end of the insert
cb_dia | insert_boss + pivot_bore - boss_dia | mm | counterbore that runs on a collar
cb_depth | collar_h - layer_gap + pivot_play / 2 | mm | depth of that counterbore
insert_eye_dia | insert_boss + 3 mm | mm | eye that holds an insert
crank_eye_dia | 16 mm | mm | eye around a 623ZZ and the crank arm ends
thrust_dia | 10 mm | mm | printed thrust ring that keeps the layer gap
thrust_h | layer_gap - 0.1 mm | mm | thrust ring height
tri_fillet | 3 mm | mm | inside corner fillet of the triangle frames
brg_lip | wall + brg_boss - brg_wid | mm | derived: wall lip outside the 627ZZ
brg_boss_dia | 30 mm | mm | bearing boss diameter
brg_bore_clear | 12 mm | mm | through bore in the wall lip
axle_ring_dia | 10 mm | mm | faces that clamp the 627ZZ inner ring
axle_clamp_gap | 0.15 mm | mm | sleeve is this much shorter than the bearing so the screw clamps the ring
sleeve_fit | 0.05 mm | mm | crank sleeve diameter = brg_id - sleeve_fit
axle_key_flats | 5.5 mm | mm | crank key across its two flats
coupler_gap | 0.3 mm | mm | gearbox face to coupler
shaft_end_clear | 0.3 mm | mm | end of the motor stub to the bottom of its socket
shaft_socket_depth | tt_stub - coupler_gap + shaft_end_clear | mm | derived
key_socket_depth | coupler_len - shaft_socket_depth - insert_len | mm | derived: what is left for the key
axle_key_len | key_socket_depth - 0.4 mm | mm | crank key length
coupler_body_dia | 14 mm | mm | coupler body
axle_cbore_dia | 6.2 mm | mm | counterbore for the axle screw head
axle_cbore_depth | 2 mm | mm | counterbore depth
spacer_od | 5 mm | mm | pin spacer outer diameter
spacer_id | 3.2 mm | mm | pin spacer bore
pitch_rad | chain_pitch / (2 * sin(180 deg / sprocket_teeth)) | mm | derived: sprocket pitch radius
roller_clear | 0.15 mm | mm | clearance around a seated barrel
root_rad | pitch_rad - roller_dia / 2 - roller_clear | mm | derived: sprocket root radius
flank_rad | chain_pitch - roller_dia / 2 - roller_clear | mm | derived: tooth flank arc, centred on the next barrel
link_out | 3.5 mm | mm | link plate height outside the pitch line
link_in | 3 mm | mm | link plate height inside the pitch line
link_spine_thk | 1.2 mm | mm | spine that joins barrel and fork plates
link_plate_thk | 1.6 mm | mm | fork plate thickness
link_barrel_len | chain_inner_wid - 0.4 mm | mm | barrel length
link_barrel_bore | 2.1 mm | mm | barrel bore (turns on the pin)
link_fork_bore | 1.9 mm | mm | fork bore (grips the pin)
link_rear_rad | 4.1 mm | mm | plates start this far from their own barrel axis
link_end_rad | 3.25 mm | mm | rounded end of the fork plates
link_neck | 2.6 mm | mm | neck between barrel and spine
tooth_thk | chain_inner_wid - 0.6 mm | mm | sprocket tooth thickness
tip_rad | pitch_rad * cos(180 deg / sprocket_teeth) + link_out - link_spine_thk - 0.4 mm | mm | derived: tooth tip, clears the spine
chain_pin_dia | 1.75 mm | mm | filament pin
chain_pin_len | 10 mm | mm | filament pin length
post_flange_len | 30 mm | mm | flange length (along the body)
post_flange_wid | 10 mm | mm | flange width
post_flange_thk | 2 mm | mm | flange thickness = wall pocket depth
post_hole_pitch | 20 mm | mm | flange screw spacing
post_pad_thk | 6 mm | mm | wall pad behind the flange
post_insert_bore | 8 mm | mm | insert bore depth at the flange end
foot_wid | 30 mm | mm | foot blade width, inward from the outer face of layer Z
foot_len | 12 mm | mm | foot blade length along the walking direction
foot_thk | 4 mm | mm | foot blade thickness; its underside is this far below G
foot_ref_angle | 28.4121 deg | deg | set by the build: direction E to F above horizontal at crank_angle = 0
rail_stem_w | 4 mm | mm | foot rail stem width
rail_cap_w | 7 mm | mm | foot rail cap width
rail_h | 1.3 mm | mm | height of the rail stem and of the rail cap
pad_len | 14 mm | mm | foot pad length along the walking direction
pad_wid | 32 mm | mm | foot pad width
pad_thk | 5 mm | mm | foot pad thickness under G
pad_fit | 0.2 mm | mm | pad slot clearance on the rail
hall_from_axle | 15 mm | mm | hall sensor pocket centre from the rear axle
chain_relief | 0.8 mm | mm | floor relief under each chain
tray_pitch_x | 116 mm | mm | battery tray screw pattern, along the body
tray_pitch_y | 40 mm | mm | battery tray screw pattern, across
cheek_thk | 3 mm | mm | motor cradle walls
tt_clear | 0.4 mm | mm | cradle width = tt_thk + tt_clear
tt_can_dia | 20.5 mm | mm | [measure] motor can diameter
tt_tab_len | 5.5 mm | mm | [measure] mounting tab beyond the gear end
tt_tab_slot | 6 mm | mm | slot for that tab in the cradle end wall
clamp_thk | 3 mm | mm | motor clamp thickness
clamp_preload | 0.2 mm | mm | clamp posts are this much lower than the gearbox top
post_col_dia | 10 mm | mm | clamp posts and deck columns
deck_thk | 3 mm | mm | deck plate
deck_boss_in | 6 mm | mm | deck screws from the inside faces of the corner
tray_wall | 2.4 mm | mm | battery tray wall and floor
tray_clear | 1 mm | mm | battery clearance
tray_lug_thk | 3 mm | mm | battery tray lug under the screw head
strap_wid | 21 mm | mm | strap slot length (20 mm strap)
strap_slot | 3 mm | mm | strap slot width
l298n_x | 2 mm | mm | L298N centre along the body
standoff_h | 4 mm | mm | L298N standoff height
esp32_x | 53.5 mm | mm | ESP32 centre along the body
buck_x | -45.5 mm | mm | buck module centre along the body
pcb_thk | 1.6 mm | mm | board thickness
esp32_lift | 6 mm | mm | ESP32 board underside above the deck
buck_lift | 3 mm | mm | buck board underside above the deck
clip_thk | 1.2 mm | mm | board clip wall
"""


def _rows(text):
    out = []
    for line in text.strip().splitlines():
        name, expr, unit, comment = [s.strip() for s in line.split("|", 3)]
        out.append((name, expr, unit, comment))
    return out


def table():
    return _rows(PROMPT) + _rows(ADDED)

# Derived values used by more than one sketch (kept as parameters so they update with the rest).
DERIVED = """
boss_top | 2 * layer_thk + layer_gap + pivot_play / 2 | mm | derived: top of a pivot boss that carries one member
boss_top_k | 3 * layer_thk + 2 * layer_gap + pivot_play / 2 | mm | derived: top of the bar k boss (carries two members)
k_rad | (jk ^ 2 / 4 + k_bow ^ 2) / (2 * k_bow) | mm | derived: centre-line radius of bar k
ut_dx | (jb ^ 2 + jd ^ 2 - je ^ 2) / (2 * jb) | mm | derived: upper triangle, D along B to C
ut_dy | sqrt(jd ^ 2 - ut_dx ^ 2) | mm | derived: upper triangle, D off the line B to C
lt_gx | (jg ^ 2 + ji ^ 2 - jh ^ 2) / (2 * jg) | mm | derived: lower triangle, G along E to F
lt_gy | sqrt(ji ^ 2 - lt_gx ^ 2) | mm | derived: lower triangle, G off the line E to F
ft_c | cos(foot_ref_angle) | | derived
ft_s | sin(foot_ref_angle) | | derived
sole_rad | foot_thk + pad_thk | mm | derived: the sole is an arc about G, so the contact point stays under G
"""


def table():
    return _rows(PROMPT) + _rows(ADDED) + _rows(DERIVED)

DERIVED2 = """
sprocket_z0 | wall_y - wall - brg_boss - sprocket_y - tooth_thk / 2 | mm | derived: wall end of the coupler to the near sprocket face
axle_stack | crank_thk + crank_gap + brg_lip | mm | derived: crank outer face to the bearing
link_spine_z | link_out - link_spine_thk | mm | derived: underside of the link spine above the pitch line
link_zc | (link_out - link_in) / 2 | mm | derived: centre height of the rounded plate end
link_r45 | link_end_rad * 0.70710678 | mm | derived
post_top | lay_z + layer_thk + pivot_play | mm | derived: end of the post journal from the wall face
"""


def table():
    return _rows(PROMPT) + _rows(ADDED) + _rows(DERIVED) + _rows(DERIVED2)

BODY = """
len_half | axle_spacing / 2 + end_overhang | mm | derived: tub inside half length
ax | axle_spacing / 2 | mm | derived: axle position along the body
z_floor | -axle_above_floor | mm | derived: inside floor height (axle = 0)
z_bot | -axle_above_floor - floor_thk | mm | derived: tub underside
z_rim | inner_depth - axle_above_floor | mm | derived: tub rim
brg_face | inner_wid / 2 - brg_boss | mm | derived: bearing boss face from the centre line
post_fit | 0.15 mm | mm | clearance of the post flange in its wall pocket
boss_r45 | brg_boss_dia / 2 * 0.70710678 | mm | derived: where the 45 degree tail leaves the bearing boss
boss_tail | max(brg_boss_dia / 2 * 1.41421356 - axle_above_floor; 1.5 mm) | mm | derived: half width of that tail at the floor
tt_half | (tt_thk + tt_clear) / 2 | mm | derived: half width of the motor cradle
gear_end | ax - tt_shaft_from_end | mm | derived: gear end of the gearbox from the middle of the robot
can_start | ax - tt_shaft_from_end + tt_gear_len | mm | derived: where the motor can leaves the gearbox
clamp_z | tt_wid / 2 | mm | derived: gearbox top
cradle_top | 4 mm | mm | top of the tall cradle walls above the axle
cheek_low | coupler_body_dia / 2 + 1.5 mm | mm | low cradle walls stop this far below the axle (coupler clearance)
tray_top_clear | 2 mm | mm | battery to tub floor: 1 mm clearance plus 1 mm for the strap
tray_cx | batt_len / 2 + tray_clear | mm | derived: tray cavity half length
tray_cy | batt_wid / 2 + tray_clear | mm | derived: tray cavity half width
tray_depth | batt_hgt + tray_top_clear | mm | derived: tray cavity depth
lug_half | 5 mm | mm | half size of a battery tray lug
lug_drop | 10 mm | mm | height of the lug corbel
switch_x | -76 mm | mm | rocker switch cut-out centre, along the body
switch_y | 19 mm | mm | rocker switch cut-out centre, across
switch_len | 20 mm | mm | rocker switch cut-out, across the body
switch_wid | 13 mm | mm | rocker switch cut-out, along the body
wire_slot_x | len_half - 8 mm | mm | motor wire slots, along the body
batt_slot_x | -(len_half - 4 mm) | mm | battery lead slot centre, along the body
batt_slot_y | -15 mm | mm | battery lead slot centre, across
"""


def _seat(key):
    """A seat diameter from hardware/params.toml, the only place where it is written."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "params.toml")
    with open(path, encoding="utf-8") as f:
        return re.search(r"^%s\s*=\s*([\d.]+)" % key, f.read(), re.M).group(1)


SEATS = """
brg_seat | %s mm | mm | 627ZZ seat diameter, measured on a print (hardware/params.toml, axle_seat_mm)
pin_brg_seat | %s mm | mm | 623ZZ seat diameter, between two sizes tried on a print (hardware/params.toml, crank_pin_seat_mm)
""" % (_seat("axle_seat_mm"), _seat("crank_pin_seat_mm"))


def table():
    return _rows(PROMPT) + _rows(SEATS) + _rows(ADDED) + _rows(DERIVED) + _rows(DERIVED2) + _rows(BODY)
