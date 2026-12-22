"""Concept D, "Hauler" (the industrial language of Arc Raiders' machines): two heavy white armour
masses with layered pauldron plates and deep chamfers, the shoulders leaning forward and the hips
back, an exposed black spine between them over the drive board, a sensor-cluster face on a low head
hung forward on a black neck, and a power pack behind the hips. The shells are skins only: open
underneath, no wall that nobody sees.
"""
import armour as ar
import livery
import voice
from armour import Block
from common import FLAT, ROOF_DOWN, UNDER, base_parts, carapace, plates, sensor_face, shear, tubes
from geo import Part, box, cyl, SWITCH

TITLE = "Hauler"
IDEA = ("An industrial work machine. Two heavy armour masses, the shoulders over the front legs and "
        "the hips over the rear legs, with pauldron plates layered over the legs, the shoulders leaning "
        "forward and the hips back; between them an exposed black spine over the drive board; a low "
        "sensor head hung forward on a black neck; a power pack behind the hips.")
EYE = ()
BATTERY_X = -4.0       # the pack sits 4 mm further back in the tray: a spacer at its front wall


def lines(xs):
    return [ar.slot_x(x) for x in xs] + [ar.slot_y(y) for y in (-34.0, 34.0)]


LEAN_F, LEAN_R = 0.22, -0.12      # the shoulders lean forward, the hips back: a hunched, forward stance


def shoulder():
    bl, skirts = carapace(1, 40.0, 102.0, 82.0, 10.0, 66.0, 52.0, 35.0, chest_z=40.0, chest_w=20.0, waist=74.0,
                          flare=3.0)
    s = ar.shell(bl).fuse(ar.union(skirts))
    s = ar.engrave(s, bl, lines((58.0, 80.0)), 0.6)
    s = ar.engrave(s, bl, [box(99, 110, -14, 14, z - 1.2, z + 1.2) for z in (50.0, 55.0, 60.0)], 0.8)  # chest vents
    # lean first, then the screw tubes and holes, so they stay vertical over the deck screws
    t, h = tubes(shear(ar.outer(bl), LEAN_F, UNDER), (88.0,))
    return shear(s, LEAN_F, UNDER).fuse(t).cut(h).clean()


def hip():
    bl, skirts = carapace(-1, 40.0, 100.0, 62.0, 12.0, 58.0, 49.0, 34.0, waist=70.0, flare=3.0)
    s = ar.shell(bl).fuse(ar.union(skirts))
    s = shear(ar.engrave(s, bl, lines((-58.0, -80.0)), 0.6), LEAN_R, UNDER)
    o = shear(ar.outer(bl), LEAN_R, UNDER)
    sx, sy = SWITCH["x"], SWITCH["y"]                    # a vertical well down to the rocker switch
    hole = box(sx - 7.6, sx + 12.0, sy - 11.0, sy + 11.0, 36.0, 80.0)
    wall = box(sx - 9.2, sx + 13.6, sy - 12.6, sy + 12.6, 36.0, 80.0).intersect(o).cut(hole)
    t, h = tubes(o, (-88.0,))
    return s.cut(hole).fuse(wall).fuse(t).cut(h).cut(hole).clean()


def spine():
    """The exposed waist: a black box beam from hips to shoulders over the drive board with three
    vertebra fins, and a pair of dummy rams low on the flanks; the board, its heat sink and the
    wiring stay in view between the armour."""
    beam = Block([(-40.5, 57), (40.5, 57), (40.5, 63), (37.5, 66), (-37.5, 66), (-40.5, 63)],
                 [(-40.5, -7), (40.5, -7), (40.5, 7), (-40.5, 7)],
                 [(-7, 57), (7, 57), (7, 63), (4, 66), (-4, 66), (-7, 63)])
    s = ar.shell([beam])
    for x in (-18.0, 0.0, 18.0):
        fin = Block([(x - 0.8, 56), (x + 0.8, 56), (x + 0.8, 67), (x - 0.8, 67)],
                    [(x - 0.8, -20), (x + 0.8, -20), (x + 0.8, 20), (x - 0.8, 20)],
                    [(-20, 59), (-17, 56), (17, 56), (20, 59), (20, 61), (12, 67), (-12, 67), (-20, 61)])
        s = s.fuse(fin.solid())
    for sy in (1, -1):                              # rams: cylinder from the hips, rod into the shoulders
        ram = cyl((-42.0, sy * 27.5, 34.0), (1, 0, 0), 36.0, 7.0).cut(cyl((-39.0, sy * 27.5, 34.0), (1, 0, 0), 38.0, 4.2))
        s = s.fuse(ram).fuse(cyl((-6.5, sy * 27.5, 34.0), (1, 0, 0), 48.5, 4.0).cut(
            cyl((-3.0, sy * 27.5, 34.0), (1, 0, 0), 42.0, 1.6)))
    return s.clean()


def head():
    """A low sensor head hung forward: a faceted helmet with a brow over the face and cheek plates."""
    main = Block([(116, 2), (121, -3), (138, -3), (146, 5), (146, 28), (141, 33), (116, 33)],
                 [(116, -19), (141, -19), (146, -14), (146, 14), (141, 19), (116, 19)],
                 [(-19, 3), (-14, -3), (14, -3), (19, 3), (19, 28), (14, 33), (-14, 33), (-19, 28)])
    brow = Block([(124, 30.5), (146, 30.5), (152, 34), (148, 37.5), (124, 37.5)],
                 [(124, -21), (148, -21), (152, -16), (152, 16), (148, 21), (124, 21)],
                 [(-21, 30.5), (21, 30.5), (21, 35), (18, 37.5), (-18, 37.5), (-21, 35)])
    s = ar.shell([main, brow], down=False).cut(box(114, 118, -16, 16, 0, 30))        # open at the back
    s = s.cut(box(120, 134, -10, 10, -6, 0))                                        # and under the chin
    s = s.cut(box(143.4, 150, -13.5, 13.5, 3.5, 26.5))                              # face opening
    cheek = Block([(122, 6), (136, 6), (141, 11), (141, 24), (136, 28), (122, 28)],
                  [(122, 18), (136, 18), (136, 20.4), (122, 20.4)],
                  [(18, 6), (20.4, 8), (20.4, 26), (18, 28)])
    s = s.fuse(ar.outer([cheek, cheek.mirror()]))
    return ar.engrave(s, [main], [ar.slot_x(130.0)], 0.6).clean()


def neck():
    """Black neck: from the keel's front end to the head, ribbed like a joint housing."""
    b = Block([(97, -3), (118, -3), (118, 17), (97, 17)], [(97, -13), (118, -13), (118, 13), (97, 13)],
              [(-13, 1), (-9, -3), (9, -3), (13, 1), (13, 13), (9, 17), (-9, 17), (-13, 13)])
    n = b.solid().cut(b.inner(1.6, False))
    for x in (102.0, 107.0, 112.0, 117.0):
        n = n.cut(box(x - 1.0, x + 1.0, -20, 20, -10, 30).cut(b.inner(1.0, False)))
    return n.cut(box(96, 99, -10, 10, 0, 14)).clean()


def tail():
    side = [(-102, 18), (-130, 18), (-138, 26), (-138, 44), (-134, 48), (-102, 48)]
    plan = [(-102, -28), (-134, -28), (-138, -24), (-138, 24), (-134, 28), (-102, 28)]
    front = [(-28, 22), (-24, 18), (24, 18), (28, 22), (28, 44), (24, 48), (-24, 48), (-28, 44)]
    b = Block(side, plan, front)
    s = ar.shell([b]).cut(box(-104, -100, -25, 25, 17, 41))
    s = s.cut(livery.hex_grille((0.0, 34.0), (1, 0, 0), 4, 7).intersect(box(-140, -135, -20, 20, 25, 43)))
    mount = box(-102.0, -97.0, -12, 12, 8.0, 30.0).cut(box(-101, -96, -9, 9, 11.0, 27.0))
    mount = mount.fuse(box(-142.0, -138.0, -22, 22, 20.0, 26.0))                    # black bumper under the vents
    return s.clean(), mount.clean()


def build():
    global EYE
    parts = base_parts("d")
    face, EYE = sensor_face("d", 143.4, 15.0, w=13.5, h=11.5)
    t, mount = tail()
    parts += [
        Part("d_shoulder", shoulder(), "print_white", "armour: shoulders, on the two front deck screws",
             "roof down, no supports (every chamfer 45 degrees or steeper)", ROOF_DOWN),
        Part("d_hip", hip(), "print_white", "armour: hips, on the two rear deck screws; switch well",
             "roof down, no supports", ROOF_DOWN),
        Part("d_spine", spine(), "print_black", "the exposed waist over the drive board, clipped between the armour",
             "on its side", [((1, 0, 0), 90)]),
        Part("d_head", head(), "print_white", "head shell, on the neck", "open back down, no supports",
             [((0, 1, 0), -90)]),
        Part("d_neck", neck(), "print_black", "neck: bolts to the keel's front end, carries the head",
             "on its side", [((1, 0, 0), 90)]),
        Part("d_tail", t, "print_white", "power pack shell: room for the optional speaker",
             "open front down", [((0, 1, 0), 90)]),
        Part("d_tail_mount", mount, "print_black", "tail joint on the keel's rear end", "flat", FLAT),
    ] + face
    parts += plates("d", (-66.0, 0.0, 66.6), "x", (-118.0, 0.0, 48.0), "-y", name_cap=7.5, name_size=(52.0, 14.0),
                    model_size=(47.0, 27.6), model_caps=(6.0, 6.0, 6.0))
    parts = voice.fit(parts, "d", (129.0, 17.4, 15.0), (-119.5, 0.0, 26.0), "y")
    return dress(parts)


def dress(parts):
    """Livery: a double orange stripe on the shoulder skirts, a stencilled 01 on the hip skirts,
    hazard marks on the power pack; caps on the screw holes; the sleeved lead to the head."""
    items = []
    for sy in (1, -1):
        n = (0, sy, 0)
        for pts in ([(64, 35), (70, 35), (80, 46.5), (74, 46.5)], [(73, 35), (75.5, 35), (85.5, 46.5), (83, 46.5)]):
            items.append(("d_shoulder", "print_orange", "stripes", livery.prism(pts, n), n, sy * 66.0))
        items.append(("d_hip", "print_black_pla", "number", livery.text_prism("01", 7.0, (-74.0, 0, 40.5), n), n,
                      sy * 66.0))
        yel, blk = livery.hazard((-128.0, -110.0, 38.0, 44.0), n)
        items += [("d_tail", "print_yellow", "hazard", yel, n, sy * 28.0),
                  ("d_tail", "print_black_pla", "hazard_bars", blk, n, sy * 28.0)]
    parts = livery.apply(parts, "d", items)
    by = {p.name: p.shape for p in parts}
    parts.append(livery.caps("d", [by["d_shoulder"], by["d_hip"]], [(88, 26), (88, -26), (-88, 26), (-88, -26)]))
    parts.append(livery.cable("d", [(90, -16, 24), (100, -17, 14), (106, -17, 0), (113, -15, -3), (120, -13, 2)]))
    return parts
