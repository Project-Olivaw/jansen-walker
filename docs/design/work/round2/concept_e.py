"""Concept E, "Vanguard" (the language of Star Wars walkers and droids): one long wedge hull,
arrowhead in plan and rising towards the rear, with slab sides broken by recessed bands and small
purposeful greebles, a dorsal spine, a single sensor mast set off to one side, and a droid head
with one big eye that sits forward of the hull on a black chin mount.
"""
import armour as ar
import livery
import voice
from armour import Block
from common import FLAT, ROOF_DOWN, SKIRT_Y, UNDER, armour_on_screws, base_parts, plates, sensor_face, sorted_ccw
from geo import Part, box, cyl, SWITCH

TITLE = "Vanguard"
IDEA = ("One long wedge-shaped hull, pointed in plan and rising towards the rear, with flat slab sides "
        "outside the legs broken by recessed bands, small vents and hatches; a raised dorsal spine, one "
        "sensor mast set off to the left, and a droid head with one big eye that sits forward of the "
        "hull on a black chin mount.")
EYE = ()
BATTERY_X = -4.5       # the pack sits 4.5 mm further back in the tray: a spacer at its front wall
YO = SKIRT_Y + 1.6                  # outside face of the slab sides
NOSE_X, TAIL_X = 104.0, -110.0


TOP_NOSE, TOP_DECK, X_DECK = 58.0, 74.0, -40.0     # the wedge: 58 at the nose, 74 from x -40 back
SLOPE = (TOP_DECK - TOP_NOSE) / (NOSE_X - 6 - X_DECK)


def z_top(x):
    return TOP_DECK if x <= X_DECK else TOP_DECK - (x - X_DECK) * SLOPE


def hull_blocks():
    side = sorted_ccw([(NOSE_X, UNDER), (NOSE_X, 52), (NOSE_X - 6, TOP_NOSE), (X_DECK, TOP_DECK), (-96, TOP_DECK),
                       (TAIL_X, 62), (TAIL_X, UNDER)])
    core = Block(side,
                 [(NOSE_X, -12), (NOSE_X, 12), (58, 34), (TAIL_X, 34), (TAIL_X, -34), (58, -34)],
                 [(-34, UNDER), (34, UNDER), (34, 70), (16, 76), (-16, 76), (-34, 70)])
    wing = Block(side,
                 [(94, 30), (78, YO), (TAIL_X + 8, YO), (TAIL_X, YO - 8), (TAIL_X, 30)],
                 [(30, UNDER), (YO, UNDER), (YO, 58), (34, 71.6), (30, 71.6)])
    return [core, wing, wing.mirror()]


def slabs():
    """The slab sides: flat plates outside the legs from the wing edge down to z 30, cut short at
    both ends where the legs swing out from under them."""
    s = Block([(-82, 40), (-76, 33), (68, 33), (76, 40), (76, UNDER + 2), (-82, UNDER + 2)],
              [(-82, SKIRT_Y), (76, SKIRT_Y), (76, YO), (-82, YO)],
              [(SKIRT_Y, 33), (YO, 33), (YO, UNDER + 2), (SKIRT_Y, UNDER + 2)])
    return [s.solid(), s.mirror().solid()]


def hull():
    bl = hull_blocks()
    h = ar.shell(bl).fuse(ar.union(slabs()))
    lines = ar.union([ar.slot_x(x) for x in (-12.0, 30.0, 70.0)] + [ar.slot_y(y) for y in (-30.0, 30.0)])
    h = h.cut(lines.intersect(ar.skin(bl, 0.6)))
    cuts = []
    for sy in (1, -1):
        y0, y1 = sorted((sy * (YO - 0.8), sy * (YO + 1.0)))
        cuts += [box(-72, 74, y0, y1, 37.0, 39.4), box(-72, 74, y0, y1, 42.0, 44.4)]     # recessed bands
        cuts += [box(x - 1.0, x + 1.0, y0, y1, 34.2, 35.8) for x in (40.0, 45.0, 50.0, 55.0, 60.0)]  # vents
    cuts.append(box(-34.0, -20.0, -12.0, 12.0, 0.0, 120.0).intersect(ar.skin(bl, 0.8)))          # deck hatch
    h = h.cut(ar.union(cuts))
    grs = []
    for x0, x1, y0, y1 in ((14.0, 28.0, 18.0, 25.0), (-22.0, -10.0, -25.0, -18.0), (40.0, 46.0, -24.0, -16.0)):
        z = z_top(max(x0, x1)) - 0.5
        grs.append(box(x0, x1, y0, y1, z, z + 3.0))
    h = h.fuse(ar.union(grs))
    sx, sy = SWITCH["x"], SWITCH["y"]                    # a well down to the rocker switch
    hole = box(sx - 7.6, sx + 12.0, sy - 11.0, sy + 11.0, 34.0, 90.0)
    wall = box(sx - 9.2, sx + 13.6, sy - 12.6, sy + 12.6, 34.0, 90.0).intersect(ar.outer(bl)).cut(hole)
    h = h.cut(hole).fuse(wall)
    return armour_on_screws(h, bl, (88.0, -88.0)).cut(hole)


def spine():
    """The dorsal spine: a black rail 3 mm proud along the crest, from the nose to the deck."""
    o = ar.outer(hull_blocks())
    rail = o.translate((0, 0, 3.0)).intersect(box(74.0, NOSE_X - 10, -4, 4, 0, 120)).cut(o)
    return rail.clean()


def mast():
    """One sensor mast, set off to the left: the sparing asymmetry."""
    m = cyl((-96.0, 24.0, 60.0), (0, 0, 1), 42.0, 4.0)
    m = m.fuse(box(-101.0, -91.0, 19.0, 29.0, 96.0, 101.0)).fuse(cyl((-96.0, 24.0, 101.0), (0, 0, 1), 3.0, 2.0))
    return m.cut(ar.outer(hull_blocks())).clean()


def head():
    """A droid head: a wide flat wedge with a black visor band and one big eye, on a chin mount."""
    main = Block([(114, 8), (119, 3), (140, 3), (148, 11), (148, 24), (143, 31), (114, 31)],
                 [(114, -25), (141, -25), (148, -18), (148, 18), (141, 25), (114, 25)],
                 [(-25, 8), (-20, 3), (20, 3), (25, 8), (25, 26), (19, 31), (-19, 31), (-25, 26)])
    s = ar.shell([main], down=False).cut(box(112, 116, -21, 21, 6, 28))
    s = s.cut(box(145.4, 152, -21.5, 21.5, 11.0, 24.0))                       # visor opening
    fin = Block([(118, 30), (140, 30), (135, 36), (122, 36)],
                [(118, -1.2), (140, -1.2), (140, 1.2), (118, 1.2)],
                [(-1.2, 30), (1.2, 30), (1.2, 36), (-1.2, 36)])
    s = s.fuse(fin.solid())
    return ar.engrave(s, [main], [ar.slot_x(128.0), ar.band(17.5, 17.5, 1.0)], 0.6).clean()


def chin():
    """Black chin mount from the keel's front end up under the head."""
    b = Block([(97, -6), (114, -6), (120, 4), (120, 10), (97, 10)], [(97, -12), (120, -12), (120, 12), (97, 12)],
              [(-12, -2), (-8, -6), (8, -6), (12, -2), (12, 10), (-12, 10)])
    c = b.solid().cut(b.inner(1.6, False)).cut(box(96, 99, -9, 9, -3, 8))
    return c.clean()


def build():
    global EYE
    parts = base_parts("e")
    face, EYE = sensor_face("e", 145.4, 17.5, main=(-6.0, 0.0), w=21.5, h=6.5, cluster=False)
    h = hull()
    split = -12.0
    parts += [
        Part("e_hull_front", h.intersect(box(split, 200, -100, 100, 0, 200)), "print_white",
             "armour: front half of the hull, on the two front deck screws",
             "roof down, no supports (every chamfer 45 degrees or steeper)", ROOF_DOWN),
        Part("e_hull_rear", h.intersect(box(-200, split, -100, 100, 0, 200)), "print_white",
             "armour: rear half of the hull, on the two rear deck screws; switch well",
             "roof down, no supports", ROOF_DOWN),
        Part("e_spine", spine(), "print_black", "dorsal rail ahead of the name", "on its side", [((1, 0, 0), 90)]),
        Part("e_mast", mast(), "print_black", "sensor mast (left side only)", "lying down", [((0, 1, 0), 90)]),
        Part("e_head", head(), "print_white", "droid head, on the chin mount", "open back down", [((0, 1, 0), -90)]),
        Part("e_chin", chin(), "print_black", "chin mount: bolts to the keel's front end", "on its side",
             [((1, 0, 0), 90)]),
    ] + face
    ang = __import__("math").degrees(__import__("math").atan(SLOPE))
    parts += plates("e", (38.0, 0.0, z_top(38.0)), "x", (-66.0, 0.0, TOP_DECK), "x", name_cap=8.0,
                    name_tilt=ang, model_size=(47.0, 27.6), model_caps=(6.0, 6.0, 6.0))
    parts = voice.fit(parts, "e", (132.0, 23.4, 17.0), (-68.0, -12.5, 44.0), "y", (33.0, 26.0, 21.0))
    return dress(parts)


def dress(parts):
    """Livery: two orange chevrons on the nose, an orange pinstripe between the bands on the slab
    sides, a stencilled 01 on the left flank and a hazard mark on the right; a hex grille in the
    roof over the motor driver; caps on the screw holes; the sleeved lead to the head."""
    up = (0, 0, 1)
    items = []
    for dx in (0.0, -11.0):
        v = [(88 + dx, 0), (72 + dx, -26), (77 + dx, -26), (93 + dx, 0), (77 + dx, 26), (72 + dx, 26)]
        items.append(("e_hull_front", "print_orange", "chevrons", livery.prism(v, up), up, z_top(80.0 + dx)))
    for sy in (1, -1):
        n = (0, sy, 0)
        items.append(("e_hull_front", "print_orange", "pinstripe_front", box(-12, 74, -100, 100, 39.6, 41.8), n, sy * YO))
        items.append(("e_hull_rear", "print_orange", "pinstripe_rear", box(-72, -12, -100, 100, 39.6, 41.8), n, sy * YO))
    items.append(("e_hull_rear", "print_black_pla", "number", livery.text_prism("01", 8.0, (-62.0, 48.0, 0.0), up), up,
                  65.4))
    yel, blk = livery.hazard((-72.0, -52.0, -52.0, -45.0), up)
    items += [("e_hull_rear", "print_yellow", "hazard", yel, up, 65.0),
              ("e_hull_rear", "print_black_pla", "hazard_bars", blk, up, 65.0)]
    parts = livery.apply(parts, "e", items)
    for p in parts:
        if p.name == "e_hull_front":
            p.shape = p.shape.cut(livery.hex_grille((3.0, 0.0), up, 5, 5).intersect(box(-10, 16, -14, 14, 62, 80)))
    by = {p.name: p.shape for p in parts}
    parts.append(livery.caps("e", [by["e_hull_front"], by["e_hull_rear"]], [(88, 26), (88, -26), (-88, 26), (-88, -26)]))
    parts.append(livery.cable("e", [(90, -16, 24), (100, -18, 14), (106, -18, 2), (113, -17, 0), (120, -16, 5)]))
    return parts
