"""Leg members: bars j, k, c, f, the two triangles and the foot pad.

Local frame of every plate: pivots in the XY plane, inner face (towards the chassis wall) at
z = 0, outer face at z = layer_thk. Hand "L" builds the parts of the front-left and rear-right
legs, hand "R" their mirror images (y -> -y).
"""
from walker_lib import near, bbox_mm, is_circ, is_line, line_along


def _s(hand):
    return -1 if hand == "L" else 1


def _v(expr, sign):
    """Local y of a picture-frame offset q, for sign = +1 (R) or -1 (L)."""
    return "(%s)" % expr if sign > 0 else "-(%s)" % expr


def pivot_boss(P, a, b, top, name):
    """Collar + boss on the outer face at (a, b), insert hole from the inner face, screw hole."""
    P.cyl("XY", a, b, "insert_boss", "collar_h", 1, "join", start="layer_thk", name="Collar " + name)
    P.cyl("XY", a, b, "boss_dia", "%s - layer_thk - collar_h" % top, 1, "join", start="layer_thk + collar_h",
          name="Boss " + name)
    P.cyl("XY", a, b, "m3_clear", top, 1, "cut", name="Screw hole " + name)
    P.cyl("XY", a, b, "insert_hole", "insert_len + 0.3 mm", 1, "cut", name="Insert hole " + name)


def seat_chamfers(P, name):
    """Small lead-in on both sides of the 623ZZ seat at the local origin."""
    r = P.mm("(pin_brg_od - press) / 2")

    def seat_edge(e):
        b = bbox_mm(e)
        return (is_circ(e) and near(b[3] - b[0], 2 * r, 0.02) and near((b[0] + b[3]) / 2, 0, 0.02)
                and near((b[1] + b[4]) / 2, 0, 0.02))
    P.chamfer(P.edges(seat_edge), "0.3 mm", name=name)


def bar_c(P):
    sk = P.sketch("XY", "Outline")
    sk.circle("0 mm", "0 mm", "eye_dia")
    sk.circle("jc", "0 mm", "eye_dia")
    sk.rect("0 mm", "jc", "-bar_wid / 2", "bar_wid / 2")
    P.extrude(sk, "layer_thk", 1, "new", name="Bar c")
    P.body.name = "bar_c"
    P.cyl("XY", "0 mm", "0 mm", "pivot_bore", "layer_thk", 1, "cut", name="Bore B")
    P.cyl("XY", "jc", "0 mm", "pivot_bore", "layer_thk", 1, "cut", name="Bore E")
    P.cyl("XY", "jc", "0 mm", "cb_dia", "cb_depth", 1, "cut", name="Counterbore E")
    P.pivots({"B": ("0 mm", "0 mm"), "E": ("jc", "0 mm")})


def bar_j(P):
    sk = P.sketch("XY", "Outline")
    sk.circle("0 mm", "0 mm", "crank_eye_dia")
    sk.circle("jj", "0 mm", "insert_eye_dia")
    sk.rect("0 mm", "jj", "-bar_wid / 2", "bar_wid / 2")
    P.extrude(sk, "layer_thk", 1, "new", name="Bar j")
    P.body.name = "bar_j"
    P.cyl("XY", "0 mm", "0 mm", "pin_brg_od - press", "layer_thk", 1, "cut", name="Bearing seat A")
    seat_chamfers(P, "Bearing seat lead-in")
    pivot_boss(P, "jj", "0 mm", "boss_top", "C")
    P.pivots({"A": ("0 mm", "0 mm"), "C": ("jj", "0 mm")})


def bar_f(P):
    sk = P.sketch("XY", "Outline")
    sk.circle("0 mm", "0 mm", "insert_eye_dia")
    sk.circle("jf", "0 mm", "insert_eye_dia")
    sk.rect("0 mm", "jf", "-bar_wid / 2", "bar_wid / 2")
    P.extrude(sk, "layer_thk", 1, "new", name="Bar f")
    P.body.name = "bar_f"
    pivot_boss(P, "0 mm", "0 mm", "boss_top", "D")
    pivot_boss(P, "jf", "0 mm", "boss_top", "F")
    P.pivots({"D": ("0 mm", "0 mm"), "F": ("jf", "0 mm")})


def bar_k(P, hand):
    """Arc from A (0, 0) to E (jk, 0), bowed away from the fixed pivot B."""
    s = _s(hand)
    bow = _v("k_bow", -s)                    # picture offset -k_bow -> local s * (-k_bow)
    yc = _v("k_bow - k_rad", -s)             # arc centre
    t = "((k_rad + k_wid) / k_rad)"
    sk = P.sketch("XY", "Arc")
    sk.circle("jk / 2", yc, "2 * k_rad + k_wid")
    sk.circle("jk / 2", yc, "2 * k_rad - k_wid")
    sk.line(("jk / 2", yc), ("jk / 2 - jk / 2 * %s" % t, "(%s) - (%s) * %s" % (yc, yc, t)))
    sk.line(("jk / 2", yc), ("jk / 2 + jk / 2 * %s" % t, "(%s) - (%s) * %s" % (yc, yc, t)))
    P.extrude(sk, "layer_thk", 1, "new", at=[("jk / 2", bow)], name="Bar k")
    P.body.name = "bar_k_" + hand
    sk = P.sketch("XY", "Eyes")
    sk.circle("0 mm", "0 mm", "crank_eye_dia")
    sk.circle("jk", "0 mm", "insert_eye_dia")
    P.extrude(sk, "layer_thk", 1, "join", name="Eyes")
    P.cyl("XY", "0 mm", "0 mm", "pin_brg_od - press", "layer_thk", 1, "cut", name="Bearing seat A")
    seat_chamfers(P, "Bearing seat lead-in")
    pivot_boss(P, "jk", "0 mm", "boss_top_k", "E")
    P.pivots({"A": ("0 mm", "0 mm"), "E": ("jk", "0 mm")})


def _frame(P, pts, hand, eyes, name):
    """Open triangular frame through three pivot points; returns nothing, sets P.body."""
    (a0, b0), (a1, b1), (a2, b2) = pts
    sk = P.sketch("XY", "Frame")
    for p, q in ((pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])):
        sk.bar(p, q, "bar_wid / 2")
    for i in eyes:
        sk.circle(pts[i][0], pts[i][1], "eye_dia")
    # everything except the window in the middle
    sk.finish()
    profs = sk.sk.profiles
    cx = sum(P.mm(p[0]) for p in pts) / 30.0
    cy = sum(P.mm(p[1]) for p in pts) / 30.0
    c = sk.xy("%.6f mm" % (cx * 10), "%.6f mm" % (cy * 10))
    import adsk.core
    coll = adsk.core.ObjectCollection.create()
    for i in range(profs.count):
        if not sk._contains(profs.item(i), c[0], c[1]):
            coll.add(profs.item(i))
    P.extrude(sk, "layer_thk", 1, "new", profiles=coll, name=name)
    return (cx * 10, cy * 10)


def _fillet_window(P, pts_mm, name):
    """Fillet the three inside corners of the window."""
    def side_dist(x, y, i):
        (x0, y0), (x1, y1) = pts_mm[i], pts_mm[(i + 1) % 3]
        return ((x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    orient = 1 if side_dist(pts_mm[2][0], pts_mm[2][1], 0) > 0 else -1
    half = P.mm("bar_wid / 2")

    def inner(e):
        if not line_along(e, "Z"):
            return False
        b = bbox_mm(e)
        d = sorted(orient * side_dist(b[0], b[1], i) for i in range(3))
        return near(d[0], half, 0.05) and near(d[1], half, 0.05)
    P.fillet(P.edges(inner), "tri_fillet", name=name)


def _ring(P, a, b, name):
    """Thrust ring on the inner face, then the bore through ring and plate."""
    P.cyl("XY", a, b, "thrust_dia", "thrust_h", -1, "join", name="Thrust ring " + name)
    P.cyl("XY", a, b, "pivot_bore", "layer_thk + thrust_h", 1, "cut", start="-thrust_h", name="Bore " + name)


def upper_triangle(P, hand):
    s = _s(hand)
    B, C, D = ("0 mm", "0 mm"), ("jb", "0 mm"), ("ut_dx", _v("ut_dy", -s))
    _frame(P, (B, C, D), hand, (0, 1, 2), "Upper triangle")
    P.body.name = "upper_triangle_" + hand
    pts_mm = [(P.mm(p[0]), P.mm(p[1])) for p in (B, C, D)]
    _fillet_window(P, pts_mm, "Window fillets")
    _ring(P, B[0], B[1], "B")
    for n, p in (("C", C), ("D", D)):
        P.cyl("XY", p[0], p[1], "pivot_bore", "layer_thk", 1, "cut", name="Bore " + n)
        P.cyl("XY", p[0], p[1], "cb_dia", "cb_depth", 1, "cut", name="Counterbore " + n)
    P.pivots({"B": B, "C": C, "D": D})


def lower_triangle(P, hand):
    s = _s(hand)
    E, F, G = ("0 mm", "0 mm"), ("jg", "0 mm"), ("lt_gx", _v("lt_gy", -s))
    _frame(P, (E, F, G), hand, (0, 1), "Lower triangle")
    P.body.name = "lower_triangle_" + hand
    pts_mm = [(P.mm(p[0]), P.mm(p[1])) for p in (E, F, G)]
    _fillet_window(P, pts_mm, "Window fillets")
    _ring(P, E[0], E[1], "E")
    P.cyl("XY", F[0], F[1], "pivot_bore", "layer_thk", 1, "cut", name="Bore F")
    P.cyl("XY", F[0], F[1], "cb_dia", "cb_depth", 1, "cut", name="Counterbore F")
    # foot: forward (f) and up (u) unit vectors of the robot at crank_angle = 0, in local axes
    fx, fy = "ft_c", _v("ft_s", -s)
    ux, uy = "ft_s", _v("ft_c", s)

    def at(along, up):
        return ("(%s) + (%s) * %s + (%s) * %s" % (G[0], along, fx, up, ux),
                "(%s) + (%s) * (%s) + (%s) * (%s)" % (G[1], along, fy, up, uy))
    sk = P.sketch("XY", "Foot blade")
    sk.bar(at("-foot_len / 2", "-foot_thk / 2"), at("foot_len / 2", "-foot_thk / 2"), "foot_thk / 2")
    P.extrude(sk, "foot_wid", -1, "join", start="layer_thk", name="Foot blade")
    sk = P.sketch("XY", "Foot rail")
    sk.bar(at("-rail_stem_w / 2", "-foot_thk - rail_h / 2"), at("rail_stem_w / 2", "-foot_thk - rail_h / 2"), "rail_h / 2")
    sk.bar(at("-rail_cap_w / 2", "-foot_thk - rail_h * 1.5"), at("rail_cap_w / 2", "-foot_thk - rail_h * 1.5"), "rail_h / 2")
    P.extrude(sk, "foot_wid", -1, "join", start="layer_thk", name="Foot rail")
    sk = P.sketch("XY", "Foot gusset")
    sk.bar(at("0 mm", "0 mm"), at("0 mm", "12 mm"), "1.5 mm")
    P.extrude(sk, "12 mm", -1, "join", name="Foot gusset")
    tip = at("0 mm", "12 mm")
    tx, ty = P.mm(tip[0]), P.mm(tip[1])

    def far_edge(e):
        if not is_line(e):
            return False
        b = bbox_mm(e)
        return (near(b[2], -12, 0.02) and near(b[5], -12, 0.02)
                and near((b[0] + b[3]) / 2, tx, 0.05) and near((b[1] + b[4]) / 2, ty, 0.05))
    P.chamfer(P.edges(far_edge), "11 mm", name="Gusset slope")
    P.pivots({"E": E, "F": F, "G": G})


def foot_pad(P):
    """TPU sole. Local frame: x along the walking direction, y up, origin on the axis through G,
    z along the foot blade from the closed (inner) end."""
    sk = P.sketch("XY", "Sole")
    sk.rect("-pad_len / 2", "pad_len / 2", "-sole_rad - 1 mm", "-foot_thk")
    sk.circle("0 mm", "0 mm", "2 * sole_rad")
    P.extrude(sk, "pad_wid", 1, "new", at=[("0 mm", "-foot_thk - pad_thk / 2")], name="Sole")
    P.body.name = "foot_pad"
    sk = P.sketch("XY", "Rail slot")
    sk.rect("-rail_stem_w / 2 - pad_fit", "rail_stem_w / 2 + pad_fit", "-foot_thk - rail_h", "-foot_thk")
    sk.rect("-rail_cap_w / 2 - pad_fit", "rail_cap_w / 2 + pad_fit", "-foot_thk - 2 * rail_h - pad_fit", "-foot_thk - rail_h + pad_fit")
    P.extrude(sk, "foot_wid + 0.5 mm", 1, "cut", start="pad_wid - foot_wid - 0.5 mm", name="Rail slot")
    sk = P.sketch("XY", "Tread grooves")
    for c in ("-5.1 mm", "-1.7 mm", "1.7 mm", "5.1 mm"):
        sk.rect("%s - 0.6 mm" % c, "%s + 0.6 mm" % c, "-sole_rad - 1 mm", "-sqrt(sole_rad ^ 2 - (%s) ^ 2) + 0.6 mm" % c)
    P.extrude(sk, "pad_wid", 1, "cut", name="Tread grooves")
