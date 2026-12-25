"""Two small test pieces to print before anything else. Each is modelled in its print orientation.
The third, fit_bearing, is cut out of the keel by hardware/cad/seats.py, not made here."""
from walker_parts_leg import pivot_boss


def fit_shaft(P):
    """The core of the coupler without its sprocket: TT shaft socket on top, crank key socket and
    insert bore underneath."""
    P.cyl("XY", "0 mm", "0 mm", "coupler_body_dia", "coupler_len", 1, "new", name="Body")
    P.body.name = "fit_shaft"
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


def fit_pivot(P):
    """Two coupons: the end of a bar with collar, boss and insert hole, and a mating eye with the
    counterbore and bore (modelled counterbore-up, the way the triangles print)."""
    sk = P.sketch("XY", "Boss coupon")
    sk.circle("0 mm", "0 mm", "insert_eye_dia")
    sk.rect("0 mm", "16 mm", "-bar_wid / 2", "bar_wid / 2")
    P.extrude(sk, "layer_thk", 1, "new", name="Boss coupon")
    P.body.name = "fit_pivot_boss"
    pivot_boss(P, "0 mm", "0 mm", "boss_top", "test")
    boss = P.body
    sk = P.sketch("XY", "Eye coupon")
    sk.circle("0 mm", "22 mm", "eye_dia")
    sk.rect("0 mm", "16 mm", "22 mm - bar_wid / 2", "22 mm + bar_wid / 2")
    f = P.extrude(sk, "layer_thk", 1, "new", name="Eye coupon")
    eye = f.bodies.item(0)
    eye.name = "fit_pivot_eye"
    P.cyl("XY", "0 mm", "22 mm", "pivot_bore", "layer_thk", 1, "cut", body=eye, name="Bore")
    P.cyl("XY", "0 mm", "22 mm", "cb_dia", "cb_depth", -1, "cut", start="layer_thk", body=eye, name="Counterbore")
    P.body = boss
