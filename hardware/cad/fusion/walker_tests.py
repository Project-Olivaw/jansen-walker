"""Three small test pieces to print before anything else. Each is modelled in its print orientation."""
from walker_lib import bbox_mm, is_circ, near
from walker_parts_leg import pivot_boss, seat_chamfers


def fit_bearing(P):
    """A slice of the chassis wall with the 627ZZ seat (axis horizontal, as it prints in the tub)
    and a flat eye with the 623ZZ seat (as it prints in bars j and k)."""
    P.box("XY", "-18 mm", "24 mm", "-10 mm", "10 mm", "2 mm", 1, "new", name="Base")
    P.body.name = "fit_bearing"
    half = "(wall + brg_boss) / 2"
    P.box("XZ", "-brg_boss_dia / 2", "brg_boss_dia / 2", "2 mm", "2 mm + brg_boss_dia", "wall + brg_boss", 1, "join",
          start="-" + half, name="Wall slice")
    zc = "2 mm + brg_boss_dia / 2"
    P.cyl("XZ", "0 mm", zc, "brg_bore_clear", "wall + brg_boss", 1, "cut", start="-" + half, name="Axle bore")
    P.cyl("XZ", "0 mm", zc, "brg_od - press", "brg_wid", 1, "cut", start="-" + half, name="627ZZ seat")
    r, face = P.mm("(brg_od - press) / 2"), P.mm("-" + half)

    def mouth(e):
        b = bbox_mm(e)
        return is_circ(e) and near(b[1], face) and near(b[4], face) and near(b[5] - b[2], 2 * r, 0.02)
    P.chamfer(P.edges(mouth), "0.5 mm", name="627ZZ lead-in")
    # 623ZZ eye, joined to the base by a short neck; the seat is at this component's (30, 0)
    sk = P.sketch("XY", "Eye")
    sk.circle("30 mm", "0 mm", "crank_eye_dia")
    P.extrude(sk, "layer_thk", 1, "join", name="Eye")
    P.cyl("XY", "30 mm", "0 mm", "pin_brg_od - press", "layer_thk", 1, "cut", name="623ZZ seat")
    r2 = P.mm("(pin_brg_od - press) / 2")

    def seat(e):
        b = bbox_mm(e)
        return is_circ(e) and near(b[3] - b[0], 2 * r2, 0.02) and near((b[0] + b[3]) / 2, 30, 0.02)
    P.chamfer(P.edges(seat), "0.3 mm", name="623ZZ lead-in")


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
