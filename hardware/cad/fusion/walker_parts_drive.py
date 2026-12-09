"""Drive parts: crank, pin spacer, coupler with sprocket, pivot post, chain link, chain pin."""
import adsk.core

from walker_lib import bbox_mm, is_circ, is_line, line_along, near


def crank(P):
    """Local frame = print orientation: outer face (towards the legs) at z = 0, arm from the axle
    at the origin to the pin at (jm, 0), sleeve and key pointing up."""
    sk = P.sketch("XY", "Arm")
    sk.circle("0 mm", "0 mm", "crank_eye_dia")
    sk.circle("jm", "0 mm", "crank_eye_dia")
    sk.rect("0 mm", "jm", "-crank_eye_dia / 2", "crank_eye_dia / 2")
    P.extrude(sk, "crank_thk", 1, "new", name="Arm")
    P.body.name = "crank"
    P.cyl("XY", "0 mm", "0 mm", "axle_ring_dia", "crank_gap + brg_lip", 1, "join", start="crank_thk", name="Ring")
    P.cyl("XY", "0 mm", "0 mm", "brg_id - sleeve_fit", "brg_wid - axle_clamp_gap", 1, "join", start="axle_stack",
          name="Sleeve")
    sk = P.sketch("XY", "Key")
    sk.circle("0 mm", "0 mm", "brg_id - sleeve_fit")
    for sgn in ("-", ""):
        sk.line(("%saxle_key_flats / 2" % sgn, "-brg_id"), ("%saxle_key_flats / 2" % sgn, "brg_id"))
    P.extrude(sk, "axle_key_len", 1, "join", start="axle_stack + brg_wid - axle_clamp_gap", at=[("0 mm", "0 mm")], name="Key")
    total = "axle_stack + brg_wid - axle_clamp_gap + axle_key_len"
    P.cyl("XY", "0 mm", "0 mm", "m3_clear", total, 1, "cut", name="Axle screw hole")
    P.cyl("XY", "0 mm", "0 mm", "axle_cbore_dia", "axle_cbore_depth", 1, "cut", name="Screw head counterbore")
    # two bridging layers so the counterbore prints without support (outer face is on the bed)
    P.box("XY", "-m3_clear / 2", "m3_clear / 2", "-axle_cbore_dia / 2", "axle_cbore_dia / 2", "0.2 mm", 1, "cut",
          start="axle_cbore_depth", name="Bridge layer 1")
    P.box("XY", "-m3_clear / 2", "m3_clear / 2", "-m3_clear / 2", "m3_clear / 2", "0.2 mm", 1, "cut",
          start="axle_cbore_depth + 0.2 mm", name="Bridge layer 2")
    ztop = P.mm(total)

    def key_end(e):
        b = bbox_mm(e)
        if not (near(b[2], ztop) and near(b[5], ztop)):
            return False
        return max(abs(b[0]), abs(b[3]), abs(b[1]), abs(b[4])) > P.mm("m3_clear") / 2 + 0.2
    P.chamfer(P.edges(key_end), "0.4 mm", name="Key lead-in")
    P.cyl("XY", "jm", "0 mm", "insert_hole", "crank_thk", 1, "cut", name="Pin insert hole")
    sk = P.sketch("XY", "Arrow")
    sk.rect("4.6 mm", "8.6 mm", "-0.6 mm", "0.6 mm")
    sk.poly([("8.6 mm", "-1.9 mm"), ("11.8 mm", "0 mm"), ("8.6 mm", "1.9 mm")])
    P.extrude(sk, "0.4 mm", 1, "cut", name="Arrow")
    P.pivots({"O": ("0 mm", "0 mm"), "A": ("jm", "0 mm")})


def pin_spacer(P):
    sk = P.sketch("XY", "Ring")
    sk.circle("0 mm", "0 mm", "spacer_od")
    sk.circle("0 mm", "0 mm", "spacer_id")
    P.extrude(sk, "layer_gap", 1, "new", at=[("(spacer_od + spacer_id) / 4", "0 mm")], name="Spacer")
    P.body.name = "pin_spacer"
    P.pivots({"O": ("0 mm", "0 mm")})


def coupler(P):
    """Local frame = print orientation: axis along z, wall end (bears on the 627ZZ) at z = 0,
    motor socket at the top. A barrel seat and the timing dot lie on +x."""
    P.cyl("XY", "0 mm", "0 mm", "coupler_body_dia", "coupler_len - sprocket_z0", 1, "new", start="sprocket_z0", name="Body")
    P.body.name = "coupler"
    P.cyl("XY", "0 mm", "0 mm", "axle_ring_dia", "sprocket_z0 - 0.5 mm", 1, "join", start="0.5 mm", taper="45 deg",
          name="Support cone")
    P.cyl("XY", "0 mm", "0 mm", "axle_ring_dia", "0.5 mm", 1, "join", name="Nose")
    P.cyl("XY", "0 mm", "0 mm", "2 * root_rad", "tooth_thk", 1, "join", start="sprocket_z0", name="Sprocket root")
    # one tooth between the barrel seats at 0 and 360/N degrees, then a pattern
    ang = "(360 deg / sprocket_teeth)"
    sk = P.sketch("XY", "Tooth")
    sk.circle("pitch_rad", "0 mm", "2 * flank_rad")
    sk.circle("pitch_rad * cos(%s)" % ang, "pitch_rad * sin(%s)" % ang, "2 * flank_rad")
    sk.circle("0 mm", "0 mm", "2 * tip_rad")
    sk.circle("0 mm", "0 mm", "2 * root_rad - 0.6 mm")
    mid = "((root_rad + tip_rad) / 2)"
    f = P.extrude(sk, "tooth_thk", 1, "new", start="sprocket_z0",
                  at=[("%s * cos(%s / 2)" % (mid, ang), "%s * sin(%s / 2)" % (mid, ang))], name="Tooth")
    tooth = f.bodies.item(0)
    tip = P.mm("tip_rad")

    def tip_corner(e):
        if not line_along(e, "Z"):
            return False
        b = bbox_mm(e)
        return near((b[0] ** 2 + b[1] ** 2) ** 0.5, tip, 0.05)
    P.fillet(P.edges(tip_corner, tooth), "0.5 mm", name="Tooth tip corners")
    pat = P.pattern([tooth], "Z", "sprocket_teeth", name="Teeth")
    P.combine(P.body, [b for b in pat.bodies] + [tooth], "join", name="Join teeth")
    sk = P.sketch("XY", "Shaft socket")
    sk.circle("0 mm", "0 mm", "tt_shaft_dia + fit")
    for sgn in ("-", ""):
        sk.line(("-tt_shaft_dia", "%s(tt_shaft_flats + fit) / 2" % sgn), ("tt_shaft_dia", "%s(tt_shaft_flats + fit) / 2" % sgn))
    P.extrude(sk, "shaft_socket_depth", -1, "cut", start="coupler_len", at=[("0 mm", "0 mm")], name="Shaft socket")
    sk = P.sketch("XY", "Key socket")
    sk.circle("0 mm", "0 mm", "brg_id + fit")
    for sgn in ("-", ""):
        sk.line(("-brg_id", "%s(axle_key_flats + fit) / 2" % sgn), ("brg_id", "%s(axle_key_flats + fit) / 2" % sgn))
    P.extrude(sk, "key_socket_depth", 1, "cut", at=[("0 mm", "0 mm")], name="Key socket")
    P.cyl("XY", "0 mm", "0 mm", "insert_hole", "coupler_len - shaft_socket_depth", 1, "cut", name="Insert bore")
    P.cyl("XY", "9 mm", "0 mm", "2 mm", "0.6 mm", -1, "cut", start="sprocket_z0 + tooth_thk", name="Timing dot")
    P.cyl("XY", "9 mm", "0 mm", "3.1 mm", "2.2 mm", 1, "cut", start="sprocket_z0", name="Magnet pocket")
    P.pivots({"O": ("0 mm", "0 mm")})


def pivot_post(P):
    """Local frame: axis along z, z = 0 at the wall's outer face, flange below it."""
    sk = P.sketch("XY", "Flange")
    sk.rect("-post_flange_len / 2", "post_flange_len / 2", "-post_flange_wid / 2", "post_flange_wid / 2")
    P.extrude(sk, "post_flange_thk", -1, "new", name="Flange")
    P.body.name = "pivot_post"
    P.cyl("XY", "0 mm", "0 mm", "post_body_dia", "lay_x - layer_gap", 1, "join", name="Body")
    P.cyl("XY", "0 mm", "0 mm", "post_neck_dia", "lay_y - lay_x + layer_gap", 1, "join", start="lay_x - layer_gap", name="Neck")
    P.cyl("XY", "0 mm", "0 mm", "boss_dia", "post_top - lay_y", 1, "join", start="lay_y", name="Journal")
    post_shoulder(P)
    P.cyl("XY", "0 mm", "0 mm", "m3_clear", "post_top + post_flange_thk", 1, "cut", start="-post_flange_thk", name="Screw hole")
    P.cyl("XY", "0 mm", "0 mm", "insert_hole", "post_insert_bore", 1, "cut", start="-post_flange_thk", name="Insert bore")
    for sgn in ("-", ""):
        P.cyl("XY", "%spost_hole_pitch / 2" % sgn, "0 mm", "m3_clear", "post_flange_thk", -1, "cut", name="Flange hole")
    P.pivots({"B": ("0 mm", "0 mm")})


def post_shoulder(P):
    """Chamfer the step from body to neck: bar k passes within a millimetre of that corner."""
    z, r = P.mm("lay_x - layer_gap"), P.mm("post_body_dia / 2")

    def step(e):
        b = bbox_mm(e)
        return is_circ(e) and near(b[2], z) and near(b[5], z) and near(b[3] - b[0], 2 * r, 0.02)
    P.chamfer(P.edges(step), "(post_body_dia - post_neck_dia) / 2 - 0.1 mm", name="Shoulder chamfer")


def chain_link(P):
    """Local frame: its own barrel axis is the y axis through the origin, the fork hole is at
    x = chain_pitch, +z points away from the sprockets (the spine side)."""
    half = "link_barrel_len / 2"
    sk = P.sketch("XZ", "Barrel")
    sk.circle("0 mm", "0 mm", "roller_dia")
    P.extrude(sk, "link_barrel_len", 1, "new", start="-" + half, name="Barrel")
    P.body.name = "chain_link"
    P.box("XZ", "-link_neck / 2", "link_neck / 2", "0 mm", "link_spine_z", "link_barrel_len", 1, "join", start="-" + half,
          name="Neck")
    P.box("XY", "-2 mm", "chain_pitch - 2.5 mm", "-" + half, half, "link_spine_thk", 1, "join", start="link_spine_z",
          name="Spine")
    outer = "(chain_inner_wid / 2 + link_plate_thk)"
    P.box("XY", "sqrt(link_rear_rad ^ 2 - link_spine_z ^ 2)", "chain_pitch - 2.5 mm", "-" + outer, outer, "link_spine_thk", 1,
          "join", start="link_spine_z", name="Cross bar")
    for sgn, nm in ((1, "left"), (-1, "right")):
        start = "chain_inner_wid / 2" if sgn > 0 else "-chain_inner_wid / 2"
        sk = P.sketch("XZ", "Plate " + nm)
        sk.rect("link_rear_rad", "chain_pitch", "-link_in", "link_out")
        sk.rect("sqrt(link_rear_rad ^ 2 - link_out ^ 2)", "link_rear_rad", "0 mm", "link_out")
        sk.circle("chain_pitch", "link_zc", "2 * link_end_rad")
        sk.poly([("chain_pitch", "link_out"), ("chain_pitch + 2 * link_r45 - link_out + link_zc", "link_out"),
                 ("chain_pitch + link_r45", "link_zc + link_r45"), ("chain_pitch", "link_zc + link_r45")])
        P.extrude(sk, "link_plate_thk", sgn, "join", start=start, name="Plate " + nm)
        sk = P.sketch("XZ", "Plate clearance " + nm)
        sk.circle("0 mm", "0 mm", "2 * link_rear_rad")
        P.extrude(sk, "link_plate_thk", sgn, "cut", start=start, name="Plate clearance " + nm)
    sk = P.sketch("XZ", "Barrel bore")
    sk.circle("0 mm", "0 mm", "link_barrel_bore")
    P.extrude(sk, "link_barrel_len", 1, "cut", start="-" + half, name="Barrel bore")
    sk = P.sketch("XZ", "Fork bore")
    sk.circle("chain_pitch", "0 mm", "link_fork_bore")
    P.extrude(sk, "2 * %s" % outer, 1, "cut", start="-" + outer, name="Fork bore")
    P.pivots({"N": ("0 mm", "0 mm"), "N1": ("chain_pitch", "0 mm")})


def chain_pin(P):
    sk = P.sketch("XZ", "Pin")
    sk.circle("0 mm", "0 mm", "chain_pin_dia")
    P.extrude(sk, "chain_pin_len", 1, "new", start="-chain_pin_len / 2", name="Pin")
    P.body.name = "chain_pin"
