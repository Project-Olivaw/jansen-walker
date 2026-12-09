"""Reference components that are bought, not printed: TT motor, its shaft, bearings."""


def tt_motor(P):
    """Front motor in the robot frame, shaft on the y axis through x = ax, can pointing forward."""
    P.box("XY", "gear_end", "can_start", "-tt_thk / 2", "tt_thk / 2", "tt_wid", 1, "new", start="-tt_wid / 2", name="Gearbox")
    P.body.name = "tt_motor"
    sk = P.sketch("YZ", "Can")
    sk.circle("0 mm", "0 mm", "tt_can_dia - 0.5 mm")
    P.extrude(sk, "tt_total_len - tt_gear_len", 1, "join", start="can_start", name="Motor can")
    P.box("XY", "gear_end - tt_tab_len", "gear_end", "-1.25 mm", "1.25 mm", "5 mm", 1, "join", start="-2.5 mm", name="Mounting tab")
    # the shaft is a separate part (tt_shaft) so that it can turn with the couplers
    sk = P.sketch("XZ", "Shaft bore")
    sk.circle("ax", "0 mm", "tt_shaft_dia + 1 mm")
    P.extrude(sk, "tt_thk", 1, "cut", start="-tt_thk / 2", name="Shaft bore")


def tt_shaft(P):
    """Output shaft with two flats, axis along y through the origin; flats face +x and -x."""
    sk = P.sketch("XZ", "Shaft")
    sk.circle("0 mm", "0 mm", "tt_shaft_dia")
    for sgn in ("-", ""):
        sk.line(("%stt_shaft_flats / 2" % sgn, "-tt_shaft_dia"), ("%stt_shaft_flats / 2" % sgn, "tt_shaft_dia"))
    P.extrude(sk, "tt_thk + 2 * tt_stub", 1, "new", start="-tt_thk / 2 - tt_stub", at=[("0 mm", "0 mm")], name="Shaft")
    P.body.name = "tt_shaft"
    P.pivots({"O": ("0 mm", "0 mm")})


def _ring(P, name, od, bore, width):
    sk = P.sketch("XY", "Ring")
    sk.circle("0 mm", "0 mm", od)
    sk.circle("0 mm", "0 mm", bore)
    P.extrude(sk, width, 1, "new", at=[("(%s + %s) / 4" % (od, bore), "0 mm")], name=name)
    P.body.name = name


def brg_627(P):
    _ring(P, "brg_627", "brg_od", "brg_id", "brg_wid")


def brg_623(P):
    _ring(P, "brg_623", "pin_brg_od", "pin_brg_id", "pin_brg_wid")
