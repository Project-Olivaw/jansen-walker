"""Body parts, modelled in the robot frame: chassis (tub), deck, battery tray, motor clamp.

Robot frame: origin on the centre line midway between the axles at axle height, +x forward,
+y left, +z up.
"""
import os

import adsk.core
import adsk.fusion

import walker_params
from walker_lib import bbox_mm, is_circ, is_line, line_along, near


def S(sign, expr):
    """Signed copy of an expression."""
    return "(%s)" % expr if sign > 0 else "-(%s)" % expr


# -- the CadQuery hull ------------------------------------------------------------------------------
_hull = {}      # piece name -> [(temporary body, (r, g, b))], read once per build
hull_colour = {}        # body name -> (r, g, b), for walker_assembly.colour


def read_hull():
    """Every piece of HULL_STEP as temporary bodies in the robot frame, with their colours. Fusion
    nests an imported STEP one component per piece; the scripts need the bodies directly in their
    component, so the file is opened in a document of its own, copied and closed. Nothing is moved:
    a piece that does not sit at the identity stops the build."""
    want = {l.strip() for l in open(os.path.join(walker_params.HULL_DIR, "replaces.txt")) if l.strip()}
    if want != set(walker_params.HULL_REPLACES):
        raise RuntimeError("hull/replaces.txt lists %s, HULL_REPLACES lists %s" % (sorted(want), sorted(walker_params.HULL_REPLACES)))
    app = adsk.core.Application.get()
    tm = adsk.fusion.TemporaryBRepManager.get()
    home = app.activeDocument
    im = app.importManager
    doc = im.importToNewDocument(im.createSTEPImportOptions(walker_params.HULL_STEP))
    _hull.clear()

    def rgb(a):
        for p in a.appearanceProperties:
            if isinstance(p, adsk.core.ColorProperty) and p.id == "opaque_albedo":
                return p.value.red, p.value.green, p.value.blue
        return 200, 200, 200

    def walk(occs):
        for occ in occs:
            if not occ.transform2.isEqualTo(adsk.core.Matrix3D.create()):
                raise RuntimeError("%s is not in the robot frame: transform %s" % (occ.name, [round(v, 5) for v in occ.transform2.asArray()]))
            bodies = occ.component.bRepBodies
            if bodies.count:
                _hull[occ.component.name] = [(tm.copy(b), rgb(b.appearance)) for b in bodies]
            walk(occ.component.occurrences)
    try:
        walk(adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType")).rootComponent.occurrences)
    finally:
        doc.close(False)
        home.activate()


def _place_hull(P, pieces):
    """Put hull pieces into P's component as they are, named after the piece (_1, _2 ... if the
    piece has several bodies). walker_assembly.colour gives them the colours of the STEP file."""
    todo = [(n if len(_hull[n]) == 1 else "%s_%d" % (n, i + 1), b, c) for n in pieces for i, (b, c) in enumerate(_hull[n])]
    bf = P.c.features.baseFeatures.add()
    bf.startEdit()
    for n, b, c in todo:
        P.c.bRepBodies.add(b, bf)
    bf.finishEdit()
    bf.name = "Hull import"
    for (n, src, rgb), body in zip(todo, list(P.c.bRepBodies)):
        if abs(body.volume - src.volume) > 1e-6:
            raise RuntimeError("%s: body order changed on import" % n)
        body.name = n
        hull_colour[n] = rgb
    P.body = P.c.bRepBodies.item(0)


def _hull_part(P, component):
    if component == "chassis":
        read_hull()             # the chassis is the first component of every build
    _place_hull(P, [walker_params.HULL_REPLACES[component]])
    box, lx, wy = bbox_mm(P.body), P.mm("len_half + wall"), P.mm("wall_y")
    z0, z1 = (P.mm("z_bot"), P.mm("z_rim")) if component == "chassis" else (P.mm("z_rim"), None)
    off = [box[0] + lx, box[1] + wy, box[2] - z0, box[3] - lx, box[4] - wy, 0 if z1 is None else box[5] - z1]
    if max(abs(v) for v in off) > 0.01:
        raise RuntimeError("%s is offset from the %s it replaces by %s mm" % (P.body.name, component, [round(v, 3) for v in off]))


def hull(P):
    """The hull pieces that replace nothing: armour, spine, head, plates, inlays, battery spacer."""
    _place_hull(P, [n for n in _hull if n not in walker_params.HULL_REPLACES.values()])


def chassis(P):
    if walker_params.USE_HULL:
        return _hull_part(P, "chassis")
    P.box("XY", "-len_half - wall", "len_half + wall", "-wall_y", "wall_y", "floor_thk + inner_depth", 1, "new",
          start="z_bot", name="Tub")
    P.body.name = "chassis"

    def corners(x, y):
        return P.edges(lambda e: line_along(e, "Z") and near(abs(bbox_mm(e)[0]), x) and near(abs(bbox_mm(e)[1]), y))
    P.box("XY", "-len_half", "len_half", "-inner_wid / 2", "inner_wid / 2", "inner_depth", 1, "cut", start="z_floor",
          name="Cavity")
    P.fillet(corners(P.mm("len_half"), P.mm("inner_wid / 2")), "corner_rad - wall", name="Inside corners")
    zf = P.mm("z_floor")
    P.fillet(P.edges(lambda e: near(bbox_mm(e)[2], zf) and near(bbox_mm(e)[5], zf)), "2 mm", name="Floor fillet")
    # deck bosses: a block in each corner under the rim, on a 45 degree corbel that grows out of the
    # end wall. Built before the outside corners are rounded, so the rounding trims them flush.
    for sx, fr in ((1, "front"), (-1, "rear")):
        for sy, lr in ((1, "left"), (-1, "right")):
            tag = " %s %s" % (fr, lr)
            x_in, y_in = S(sx, "len_half - 2 * deck_boss_in"), S(sy, "inner_wid / 2 - 2 * deck_boss_in")
            f = P.box("XY", x_in, S(sx, "len_half"), y_in, S(sy, "inner_wid / 2"), "insert_depth + 1.5 mm + 2 * deck_boss_in", -1,
                      "new", start="z_rim", name="Deck boss block" + tag)
            blk = f.bodies.item(0)
            zb, xe = P.mm("z_rim - insert_depth - 1.5 mm - 2 * deck_boss_in"), P.mm(x_in)

            def low_x(e, xe=xe, zb=zb):
                b = bbox_mm(e)
                return line_along(e, "Y") and near(b[2], zb) and near(b[0], xe)
            P.chamfer(P.edges(low_x, blk), "2 * deck_boss_in - 0.01 mm", name="Deck boss corbel" + tag)
            P.combine(P.body, [blk], "join", name="Join deck boss" + tag)
    P.fillet(corners(P.mm("len_half + wall"), P.mm("wall_y")), "corner_rad", name="Outside corners")

    for sx, fr in ((1, "front"), (-1, "rear")):
        axx = S(sx, "ax")
        bx = S(sx, "ax + ja")
        for sy, lr in ((1, "left"), (-1, "right")):
            tag = " %s %s" % (fr, lr)
            inner = S(sy, "inner_wid / 2")
            outer = S(sy, "wall_y")
            # bearing seat: round boss carried to the floor by a 45 degree tail (prints without
            # support), lip bore, pocket from inside
            sk = P.sketch("XZ", "Bearing boss" + tag)
            sk.circle(axx, "0 mm", "brg_boss_dia")
            sk.poly([("%s - boss_r45" % axx, "-boss_r45"), ("%s + boss_r45" % axx, "-boss_r45"),
                     ("%s + boss_tail" % axx, "z_floor"), ("%s - boss_tail" % axx, "z_floor")])
            P.extrude(sk, "brg_boss", -sy, "join", start=inner, name="Bearing boss" + tag)
            P.cyl("XZ", axx, "0 mm", "brg_bore_clear", "wall + brg_boss", -sy, "cut", start=outer, name="Axle bore" + tag)
            P.cyl("XZ", axx, "0 mm", "brg_od - press", "brg_wid", sy, "cut", start=S(sy, "brg_face"), name="Bearing seat" + tag)
            # post pad inside, flange pocket outside (45 degree roof), two inserts
            P.box("XZ", "%s - post_flange_len / 2 - 1 mm" % bx, "%s + post_flange_len / 2 + 1 mm" % bx, "z_floor",
                  "-jl + post_flange_wid / 2 + 1 mm", "post_pad_thk", -sy, "join", start=inner, name="Post pad" + tag)
            z0, z1 = "(-jl - post_flange_wid / 2 - post_fit)", "(-jl + post_flange_wid / 2 + post_fit)"
            sk = P.sketch("YZ", "Flange pocket" + tag)
            sk.poly([(outer, z0), (S(sy, "wall_y - post_flange_thk"), z0), (S(sy, "wall_y - post_flange_thk"), z1),
                     (outer, "%s + post_flange_thk" % z1)])
            P.extrude(sk, "post_flange_len + 2 * post_fit", 1, "cut", start="%s - post_flange_len / 2 - post_fit" % bx,
                      name="Flange pocket" + tag)
            for sgn in ("-", "+"):
                P.cyl("XZ", "%s %s post_hole_pitch / 2" % (bx, sgn), "-jl", "insert_hole", "insert_depth", -sy, "cut",
                      start=S(sy, "wall_y - post_flange_thk"), name="Post insert" + tag)
            # clamp post (insert on top) that is also the battery tray boss (insert from below)
            px, py = S(sx, "tray_pitch_x / 2"), S(sy, "tray_pitch_y / 2")
            P.cyl("XY", px, py, "post_col_dia", "axle_above_floor + clamp_z - clamp_preload", 1, "join", start="z_floor",
                  name="Clamp post" + tag)
            P.box("XY", S(sx, "can_start"), S(sx, "can_start + cheek_thk"), S(sy, "tt_half"), py,
                  "axle_above_floor + cradle_top", 1, "join", start="z_floor", name="Post web" + tag)
            P.cyl("XY", px, py, "insert_hole", "insert_depth", -1, "cut", start="clamp_z - clamp_preload",
                  name="Clamp insert" + tag)
            P.cyl("XY", px, py, "insert_hole", "insert_depth", 1, "cut", start="z_bot", name="Tray insert" + tag)
            # insert for the deck screw (the boss was built before the outside corners were rounded)
            P.cyl("XY", S(sx, "len_half - deck_boss_in"), S(sy, "inner_wid / 2 - deck_boss_in"), "insert_hole", "insert_depth", -1,
                  "cut", start="z_rim", name="Deck insert" + tag)
            # cradle cheeks: low beside the coupler, tall at both ends
            y0, y1 = S(sy, "tt_half"), S(sy, "tt_half + cheek_thk")
            P.box("XY", S(sx, "gear_end - cheek_thk"), S(sx, "can_start + cheek_thk"), y0, y1,
                  "axle_above_floor - cheek_low", 1, "join", start="z_floor", name="Cheek low" + tag)
            P.box("XY", S(sx, "ax + coupler_body_dia / 2 + 3 mm"), S(sx, "can_start + cheek_thk"), y0, y1,
                  "axle_above_floor + cradle_top", 1, "join", start="z_floor", name="Cheek tall" + tag)
        # motor cradle: three ribs under the gearbox, wall at the gear end, saddle under the can
        for i, (a, b) in enumerate((("gear_end + 1 mm", "gear_end + 5 mm"),
                                    ("gear_end + tt_gear_len / 2 - 2 mm", "gear_end + tt_gear_len / 2 + 2 mm"),
                                    ("can_start - 5 mm", "can_start - 1 mm"))):
            P.box("XY", S(sx, a), S(sx, b), "-tt_half", "tt_half", "axle_above_floor - tt_wid / 2", 1, "join",
                  start="z_floor", name="Gearbox rib %d %s" % (i + 1, fr))
        wide = "tt_half + cheek_thk"
        P.box("XY", S(sx, "gear_end - cheek_thk"), S(sx, "gear_end"), "-" + wide, wide, "axle_above_floor + cradle_top", 1,
              "join", start="z_floor", name="Gear end wall " + fr)
        P.box("XY", S(sx, "gear_end - cheek_thk - 1 mm"), S(sx, "gear_end + 1 mm"), "-tt_tab_slot / 2", "tt_tab_slot / 2",
              "cradle_top + 6 mm", 1, "cut", start="-5 mm", name="Tab slot " + fr)
        P.box("XY", S(sx, "can_start"), S(sx, "can_start + cheek_thk"), "-" + wide, wide, "axle_above_floor + cradle_top", 1,
              "join", start="z_floor", name="Can saddle " + fr)
        sk = P.sketch("YZ", "Can clearance " + fr)
        sk.circle("0 mm", "0 mm", "tt_can_dia + 0.6 mm")
        sk.rect("-tt_can_dia / 2 - 0.3 mm", "tt_can_dia / 2 + 0.3 mm", "0 mm", "cradle_top + 1 mm")
        P.extrude(sk, "cheek_thk + 2 mm", sx, "cut", start=S(sx, "can_start - 1 mm"), name="Can clearance " + fr)

    # hall sensor provision at the rear axle (not used in version 1)
    xh = "-(ax - hall_from_axle)"
    for sy, lr in ((1, "left"), (-1, "right")):
        inner = S(sy, "inner_wid / 2")
        P.box("XZ", "%s - 1 mm" % xh, "%s + 4.25 mm" % xh, "z_floor", "5.25 mm", "brg_boss", -sy, "join", start=inner,
              name="Hall pad " + lr)
        P.box("XZ", "%s - 2.25 mm" % xh, "%s + 2.25 mm" % xh, "-2.25 mm", "2.25 mm", "2 mm", sy, "cut",
              start=S(sy, "brg_face"), name="Hall pocket " + lr)
        P.box("XZ", "%s - 1 mm" % xh, "%s + 1 mm" % xh, "2.25 mm", "z_rim", "brg_boss + 1 mm", sy, "cut",
              start=S(sy, "brg_face"), name="Hall wire slot " + lr)
        P.box("XY", "-(ax + 18 mm)", "ax + 18 mm", S(sy, "15.5 mm"), S(sy, "26.5 mm"), "chain_relief", -1, "cut",
              start="z_floor", name="Chain relief " + lr)
    P.cyl("XY", "0 mm", "0 mm", "8 mm", "floor_thk", 1, "cut", start="z_bot", name="Drain and wire hole")
    r, face = P.mm("(brg_od - press) / 2"), P.mm("brg_face")

    def pocket_mouth(e):
        b = bbox_mm(e)
        return is_circ(e) and near(abs(b[1]), face) and near(abs(b[4]), face) and near(b[5] - b[2], 2 * r, 0.02)
    P.chamfer(P.edges(pocket_mouth), "0.5 mm", name="Bearing seat lead-in")


def O(centre, sign, expr):
    """centre + expr or centre - expr."""
    return "%s %s (%s)" % (centre, "+" if sign > 0 else "-", expr)


def _board_mount(P, name, cx, length, width, lift):
    """Four corner seats with fences and two snap clips for a bare board lying along x."""
    top = "z_rim + deck_thk"
    for sx in (1, -1):
        for sy in (1, -1):
            x_in, x_out, x_f = (O(cx, sx, "%s / 2 - 4 mm" % length), O(cx, sx, "%s / 2 + 0.3 mm" % length),
                                O(cx, sx, "%s / 2 + 1.5 mm" % length))
            y_in, y_out, y_f = (S(sy, "%s / 2 - 4 mm" % width), S(sy, "%s / 2 + 0.3 mm" % width),
                                S(sy, "%s / 2 + 1.5 mm" % width))
            P.box("XY", x_in, x_f, y_in, y_f, lift, 1, "join", start=top, name="%s seat" % name)
            P.box("XY", x_out, x_f, y_in, y_f, "pcb_thk + 1 mm", 1, "join", start="%s + %s" % (top, lift), name="%s end fence" % name)
            P.box("XY", x_in, x_f, y_out, y_f, "pcb_thk + 1 mm", 1, "join", start="%s + %s" % (top, lift), name="%s side fence" % name)
    for sy in (1, -1):
        y0 = S(sy, "%s / 2 + 0.3 mm" % width)
        y1 = S(sy, "%s / 2 + 0.3 mm + clip_thk" % width)
        yh = S(sy, "%s / 2 - 0.4 mm" % width)
        z0 = top
        zb = "%s + %s + pcb_thk + 0.2 mm" % (top, lift)
        sk = P.sketch("YZ", "%s clip" % name)
        sk.poly([(y0, z0), (y1, z0), (y1, "%s + 1.4 mm" % zb), (y0, "%s + 1.4 mm" % zb), (yh, "%s + 0.5 mm" % zb), (yh, zb), (y0, zb)])
        P.extrude(sk, "14 mm", 1, "join", start="%s - 7 mm" % cx, name="%s clip" % name)


def deck(P):
    if walker_params.USE_HULL:
        return _hull_part(P, "deck")
    P.box("XY", "-len_half - wall", "len_half + wall", "-wall_y", "wall_y", "deck_thk", 1, "new", start="z_rim", name="Deck plate")
    P.body.name = "deck"
    lx, wy = P.mm("len_half + wall"), P.mm("wall_y")
    P.fillet(P.edges(lambda e: line_along(e, "Z") and near(abs(bbox_mm(e)[0]), lx) and near(abs(bbox_mm(e)[1]), wy)),
             "corner_rad", name="Corners")
    for sx in (1, -1):
        for sy in (1, -1):
            P.cyl("XY", S(sx, "len_half - deck_boss_in"), S(sy, "inner_wid / 2 - deck_boss_in"), "m3_clear", "deck_thk", 1, "cut",
                  start="z_rim", name="Deck screw hole")
            hx, hy = O("l298n_x", sx, "l298n_hole_pitch / 2"), S(sy, "l298n_hole_pitch / 2")
            P.cyl("XY", hx, hy, "insert_boss", "standoff_h", 1, "join", start="z_rim + deck_thk", name="L298N standoff")
            P.cyl("XY", hx, hy, "insert_hole", "insert_depth", -1, "cut", start="z_rim + deck_thk + standoff_h", name="L298N insert")
        P.box("XY", S(sx, "wire_slot_x - 3 mm"), S(sx, "wire_slot_x + 3 mm"), "-6 mm", "6 mm", "deck_thk", 1, "cut", start="z_rim",
              name="Motor wire slot")
    for sy in (1, -1):
        P.box("XY", "-(ax + 18 mm)", "ax + 18 mm", S(sy, "15.5 mm"), S(sy, "26.5 mm"), "chain_relief", 1, "cut", start="z_rim",
              name="Chain relief (underside)")
    _board_mount(P, "ESP32", "esp32_x", "esp32_len", "esp32_wid", "esp32_lift")
    _board_mount(P, "Buck", "buck_x", "buck_len", "buck_wid", "buck_lift")
    P.box("XY", "switch_x - switch_wid / 2", "switch_x + switch_wid / 2", "switch_y - switch_len / 2", "switch_y + switch_len / 2",
          "deck_thk", 1, "cut", start="z_rim", name="Switch cut-out")
    P.box("XY", "batt_slot_x - 3 mm", "batt_slot_x + 3 mm", "batt_slot_y - 5 mm", "batt_slot_y + 5 mm", "deck_thk", 1, "cut",
          start="z_rim", name="Battery lead slot")


def motor_clamp(P):
    """Front clamp in the robot frame; the rear one is the same part turned half a turn."""
    sk = P.sketch("XY", "Clamp")
    sk.rect("tray_pitch_x / 2 - 5 mm", "tray_pitch_x / 2 + 5 mm", "-tray_pitch_y / 2 - 5 mm", "tray_pitch_y / 2 + 5 mm")
    sk.rect("ax + 10 mm", "tray_pitch_x / 2 - 5 mm", "-8 mm", "8 mm")
    P.extrude(sk, "clamp_thk", 1, "new", start="clamp_z", name="Clamp")
    P.body.name = "motor_clamp"
    for sy in (1, -1):
        P.cyl("XY", "tray_pitch_x / 2", S(sy, "tray_pitch_y / 2"), "m3_clear", "clamp_thk", 1, "cut", start="clamp_z", name="Screw hole")


def battery_tray(P):
    bot = "z_bot - tray_depth - tray_wall"
    P.box("XY", "-tray_cx - tray_wall", "tray_cx + tray_wall", "-tray_cy - tray_wall", "tray_cy + tray_wall",
          "tray_depth + tray_wall", 1, "new", start=bot, name="Tray")
    P.body.name = "battery_tray"
    P.box("XY", "-tray_cx - tray_wall - 1 mm", "tray_cx", "-tray_cy", "tray_cy", "tray_depth", -1, "cut", start="z_bot",
          name="Cavity (open at the rear)")
    P.box("XY", "-tray_cx - tray_wall", "-tray_cx", "-tray_cy", "tray_cy", "1.2 mm", 1, "join", start="z_bot - tray_depth",
          name="Rear lip")
    # four lugs on the screw pattern, each on a 45 degree corbel
    for sx in (1, -1):
        for sy in (1, -1):
            x0, x1 = S(sx, "tray_cx"), S(sx, "tray_pitch_x / 2 + lug_half")
            # at the open rear end the lugs must stay outside the opening the pack slides through
            y0 = S(sy, "tray_pitch_y / 2 - lug_half") if sx > 0 else S(sy, "tray_cy")
            y1 = S(sy, "tray_pitch_y / 2 + lug_half")
            f = P.box("XY", x0, x1, y0, y1, "lug_drop", -1, "new", start="z_bot", name="Lug block")
            lug = f.bodies.item(0)
            zb = P.mm("z_bot - lug_drop")
            xe, ye = P.mm(x1), P.mm(y1)

            def bottom_x(e, xe=xe, zb=zb):
                b = bbox_mm(e)
                return line_along(e, "Y") and near(b[2], zb) and near(b[0], xe)

            def bottom_y(e, ye=ye, zb=zb):
                b = bbox_mm(e)
                return line_along(e, "X") and near(b[2], zb) and near(b[1], ye)
            P.chamfer(P.edges(bottom_x, lug), "tray_pitch_x / 2 + lug_half - tray_cx - tray_wall", name="Lug corbel (end)")
            P.chamfer(P.edges(bottom_y, lug), "tray_pitch_y / 2 + lug_half - tray_cy - tray_wall", name="Lug corbel (side)")
            P.combine(P.body, [lug], "join", name="Join lug")
            cx, cy = S(sx, "tray_pitch_x / 2"), S(sy, "tray_pitch_y / 2")
            P.cyl("XY", cx, cy, "m3_clear", "tray_lug_thk", -1, "cut", start="z_bot", name="Lug screw hole")
            P.cyl("XY", cx, cy, "6.5 mm", "lug_drop", -1, "cut", start="z_bot - tray_lug_thk", name="Screw head access")
    # strap: two slots in the floor next to the side walls; the strap goes round the pack and under the floor
    for sy in (1, -1):
        P.box("XY", "-strap_wid / 2", "strap_wid / 2", S(sy, "tray_cy - strap_slot"), S(sy, "tray_cy"), "tray_wall", 1, "cut",
              start=bot, name="Strap slot")
    # lightening: floor windows and side windows no wider than a 30 mm bridge
    for xc in ("-32 mm", "32 mm"):
        P.box("XY", "%s - 13 mm" % xc, "%s + 13 mm" % xc, "-10 mm", "10 mm", "tray_wall", 1, "cut", start=bot, name="Floor window")
    for xc in ("-32 mm", "0 mm", "32 mm"):
        P.box("XZ", "%s - 13 mm" % xc, "%s + 13 mm" % xc, "z_bot - tray_depth + 6 mm", "z_bot - 6 mm", "2 * tray_cy + 4 * tray_wall", 1,
              "cut", start="-tray_cy - 2 * tray_wall", name="Side window")
