"""Concept F, "Bastion" (the language of Halo's UNSC hardware): hard angular faceting and chunky
45 degree bevels, the back armoured in four overlapping scale plates that step down from the
shoulders to the tail, a narrow waist between wide shoulder and hip scales, and a low helmet head
with a visor slit, carried on a black chin.
"""
import armour as ar
import livery
import voice
from armour import Block
from common import FLAT, ROOF_DOWN, SKIRT_Y, UNDER, armour_on_screws, base_parts, plates, sensor_face, sorted_ccw
from geo import Part, box, SWITCH

TITLE = "Bastion"
IDEA = ("An armoured machine in overlapping scales: four hard-faceted plates with thick bevelled edges "
        "step down from the shoulders to the tail, each one lapping over the next; wide shoulder and hip "
        "scales with skirts over the legs and a narrow waist between them; a low helmet head with a "
        "visor slit on a black chin.")
EYE = ()
BATTERY_X = -7.5       # the pack sits 7.5 mm further back in the tray: a spacer at its front wall
YO = SKIRT_Y + 1.6
WAIST_Y = 44.0           # half width of the waist scale

# (lip tip |x|, far end |x|, crest z, half width, skirt bottom z, direction): the shoulder scale laps
# back over the waist scale and the hip scale laps forward over it, so the waist sits lowest and
# both lips throw a shadow line onto it.
SHOULDER = (48.0, 106.0, 74.0, YO, 35.0, 1)
HIP = (40.0, 116.0, 72.0, YO, 34.0, -1)
WAIST = (-48.0, 56.0, 60.0, WAIST_Y)
LIP = 12.0               # how far a lip overhangs the waist


def _section(z, w, bevel):
    edge = max(z - 16.0, UNDER + 4.0)
    return sorted_ccw([(-w, UNDER), (w, UNDER), (w, edge), (w - 10, edge + 6), (20, z - bevel), (20 - bevel, z),
                       (-20 + bevel, z), (-20, z - bevel), (-w + 10, edge + 6), (-w, edge)])


def lapping(a, b, z, w, sx, bevel=7.0):
    """A big scale from |x| = a (the lip tip, over the waist) to b; the lip is undercut at 55
    degrees so it reads as a plate lying on top of the waist, and is a V in plan."""
    def S(pts):
        return sorted_ccw([(sx * u, v) for u, v in pts])
    side = S([(a + LIP, UNDER), (b, UNDER), (b, z - bevel - 4), (b - bevel, z), (a + bevel, z), (a, z - 6),
              (a, z - 10)])
    plan = S([(b, -w + 8), (b, w - 8), (b - 8, w), (a + 8, w), (a, 0.0), (a + 8, -w), (b - 8, -w)])
    return Block(side, plan, _section(z, w, bevel))


def waist():
    a, b, z, w = WAIST
    side = sorted_ccw([(a, UNDER), (b, UNDER), (b, z - 5), (b - 5, z), (a + 5, z), (a, z - 5)])
    plan = sorted_ccw([(a, -w), (b, -w), (b, w), (a, w)])
    return Block(side, plan, _section(z, w, 6.0))


def skirt(a, b, zb, sx):
    def S(pts):
        return sorted_ccw([(sx * u, v) for u, v in pts])
    s = Block(S([(a + 14, zb + 8), (a + 22, zb), (b - 14, zb), (b - 6, zb + 8), (b - 6, UNDER + 2), (a + 14, UNDER + 2)]),
              S([(a + 14, SKIRT_Y), (b - 6, SKIRT_Y), (b - 6, YO), (a + 14, YO)]),
              [(SKIRT_Y, zb), (YO, zb), (YO, UNDER + 2), (SKIRT_Y, UNDER + 2)])
    return [s.solid(), s.mirror().solid()]


def big(spec):
    a, b, z, w, zb, sx = spec
    bl = [lapping(a, b, z, w, sx)]
    s = ar.shell(bl).fuse(ar.union(skirt(a, b, zb, sx)))
    s = ar.engrave(s, bl, [ar.slot_x(sx * (a + 34.0)), ar.slot_y(30.0), ar.slot_y(-30.0)], 0.6)
    vents = [box(sx * (b - 1.0) - 2.0, sx * (b - 1.0) + 2.0, -14.0, 14.0, z0 - 1.0, z0 + 1.0)
             for z0 in (z - 20.0, z - 16.0)]
    s = s.cut(ar.union(vents).intersect(ar.skin(bl, 0.8)))
    return armour_on_screws(s, bl, (sx * 88.0,)), bl


def front():
    return big(SHOULDER)[0]


def rear():
    s, bl = big(HIP)
    sx, sy = SWITCH["x"], SWITCH["y"]                    # a well down to the rocker switch
    hole = box(sx - 7.6, sx + 12.0, sy - 11.0, sy + 11.0, 34.0, 90.0)
    wall = box(sx - 9.2, sx + 13.6, sy - 12.6, sy + 12.6, 34.0, 90.0).intersect(ar.outer(bl)).cut(hole)
    return s.cut(hole).fuse(wall).cut(hole)


def mid():
    """The waist scale, black: it carries the hatch over the boards and sits under both lips."""
    bl = [waist()]
    s = ar.shell(bl)
    s = ar.engrave(s, bl, [ar.slot_x(x) for x in (-36.0, 36.0)], 0.6)
    grille = livery.hex_grille((2.0, 0.0), (0, 0, 1), 7, 12, af=3.6).intersect(box(-26, 30, -16, 16, 50, 80))
    return s.cut(grille)                      # a hex grille over the L298N heat sink


def head():
    """A low helmet: faceted, wider than tall, a brow ridge and a long visor slit."""
    main = Block([(112, 6), (117, 1), (136, 1), (144, 9), (144, 25), (137, 33), (112, 33)],
                 [(112, -22), (137, -22), (144, -15), (144, 15), (137, 22), (112, 22)],
                 [(-22, 7), (-16, 1), (16, 1), (22, 7), (22, 23), (13, 33), (-13, 33), (-22, 23)])
    s = ar.shell([main], down=False).cut(box(110, 114, -18, 18, 4, 30))
    s = s.cut(box(141.4, 150, -15.5, 15.5, 13.0, 20.0))                        # visor slit
    brow = Block([(120, 31.4), (140, 31.4), (147, 25), (147, 28), (141, 35), (120, 35)],
                 [(120, -16), (141, -16), (147, -11), (147, 11), (141, 16), (120, 16)],
                 [(-16, 31.4), (16, 31.4), (16, 33), (13, 35), (-13, 35), (-16, 33)])
    s = s.fuse(brow.solid().cut(main.solid()))
    return ar.engrave(s, [main], [ar.slot_x(126.0), ar.slot_z(9.0)], 0.6).clean()


def chin():
    b = Block([(97, -4), (110, -4), (114, 4), (114, 10), (97, 10)], [(97, -12), (114, -12), (114, 12), (97, 12)],
              [(-12, 0), (-8, -4), (8, -4), (12, 0), (12, 10), (-12, 10)])
    return b.solid().cut(b.inner(1.6, False)).cut(box(96, 99, -9, 9, -1, 8)).clean()


def build():
    global EYE
    parts = base_parts("f")
    face, EYE = sensor_face("f", 141.4, 16.5, main=(7.0, 0.0), w=15.5, h=3.5, cluster=False)
    parts += [
        Part("f_shoulder", front(), "print_white", "shoulder scale with skirts, on the two front deck screws",
             "roof down, no supports (bevels 45 degrees, lip undercut 55)", ROOF_DOWN),
        Part("f_hip", rear(), "print_white", "hip scale with skirts, on the two rear deck screws; switch well",
             "roof down, no supports", ROOF_DOWN),
        Part("f_waist", mid(), "print_black", "waist scale under both lips, grille over the motor driver: lifts off for the boards",
             "roof down, no supports", ROOF_DOWN),
        Part("f_head", head(), "print_white", "helmet head, on the chin", "open back down", [((0, 1, 0), -90)]),
        Part("f_chin", chin(), "print_black", "chin: bolts to the keel's front end", "on its side", [((1, 0, 0), 90)]),
    ] + face
    parts += plates("f", (84.0, 0.0, 74.0), "x", (-82.0, 0.0, 72.0), "x", name_cap=7.5, name_size=(52.0, 14.0),
                    model_size=(47.0, 27.6), model_caps=(6.0, 6.0, 6.0))
    parts = voice.fit(parts, "f", (126.0, 20.4, 17.0), (-70.0, -13.5, 36.0), "y", (35.0, 24.0, 21.0))
    return dress(parts)


def dress(parts):
    """Livery: orange stripes on the shoulder skirts, a stencilled 01 on the hip skirts, a hazard
    mark on the helmet's right cheek; caps on the screw holes; the sleeved lead to the head."""
    items = []
    for sy in (1, -1):
        n = (0, sy, 0)
        for pts in ([(70, 35), (76, 35), (84, 46.5), (78, 46.5)], [(79, 35), (81.5, 35), (89.5, 46.5), (87, 46.5)]):
            items.append(("f_shoulder", "print_orange", "stripes", livery.prism(pts, n), n, sy * YO))
        items.append(("f_hip", "print_black_pla", "number", livery.text_prism("01", 7.0, (-86.0, 0, 40.5), n), n,
                      sy * YO))
    n = (0, -1, 0)
    yel, blk = livery.hazard((118.0, 134.0, 5.0, 11.0), n)
    items += [("f_head", "print_yellow", "hazard", yel, n, -22.0), ("f_head", "print_black_pla", "hazard_bars", blk, n, -22.0)]
    parts = livery.apply(parts, "f", items)
    by = {p.name: p.shape for p in parts}
    parts.append(livery.caps("f", [by["f_shoulder"], by["f_hip"]], [(88, 26), (88, -26), (-88, 26), (-88, -26)]))
    parts.append(livery.cable("f", [(90, -16, 24), (100, -17, 14), (106, -17, 2), (112, -16, -1), (118, -15, 3)]))
    return parts
