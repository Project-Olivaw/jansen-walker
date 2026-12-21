"""Concept A, "Rig": an open roll cage over the deck, a sensor head between the front legs and a
power pack between the rear legs. Everything bolts to the four deck screws; the tub, the deck and
every moving part stay as they are."""
from geo import (Part, bar, box, cyl, lines, screw_boss, shell_open, text, three_view,
                 DECK_TOP as Z0, SWITCH)

TITLE = "Rig"
IDEA = ("An open black roll cage over the deck, a faceted sensor head with one camera eye between "
        "the front legs and a power pack with the model plate between the rear legs.")
EYE = (148.0, 0.0, 24.0)           # camera position for the field-of-view check
CAGE_Y, CAGE_T, CAGE_W = 30.0, 5.0, 6.0
FOOT_Z = Z0 + 4.0                  # cage feet sit on the 4 mm head neck and tail mount plates


def head():
    s = [(101, 4), (134, 4), (146, 16), (146, 32), (134, 44), (101, 44)]
    p = [(101, -22), (138, -22), (146, -14), (146, 14), (138, 22), (101, 22)]
    f = [(-22, 10), (-16, 4), (16, 4), (22, 10), (22, 36), (14, 44), (-14, 44), (-22, 36)]
    h = shell_open(three_view(s, p, f), 1.6, "-X")
    h = h.cut(cyl((135, 0, EYE[2]), (1, 0, 0), 20, 24.4))
    for sy in (1, -1):
        h = h.cut(text("JW-1", 8.0, (118, sy * 22, 24), (-sy, 0, 0), (0, sy, 0), -0.6))
    return h


def eye():
    ring = cyl((140, 0, EYE[2]), (1, 0, 0), 6, 24.0).fuse(cyl((146, 0, EYE[2]), (1, 0, 0), 2, 29.0))
    ring = ring.cut(cyl((139, 0, EYE[2]), (1, 0, 0), 10, 17.4))
    lens = cyl((143, 0, EYE[2]), (1, 0, 0), 2, 17.0)
    return ring, lens


def neck():
    """Black PETG plate under the front cage feet, clamped by the two front deck screws, with a
    block that reaches forward into the open back of the head (two M3 inserts hold the head)."""
    plate = box(82, 97, -31, 31, Z0, Z0 + 4)
    block = box(93, 112, -12, 12, 12, Z0 + 4)
    n = plate.fuse(block)
    for x, y in ((88, 26), (88, -26)):
        n = n.cut(cyl((x, y, Z0 - 1), (0, 0, 1), 6, 3.4))
    return n


def tail():
    s = [(-101, -8), (-132, -8), (-136, -4), (-136, 22), (-132, 26), (-101, 26)]
    p = [(-101, -30), (-130, -30), (-136, -24), (-136, 24), (-130, 30), (-101, 30)]
    f = [(-30, -2), (-24, -8), (24, -8), (30, -2), (30, 20), (24, 26), (-24, 26), (-30, 20)]
    t = shell_open(three_view(s, p, f), 1.6, "+X")
    for i in range(3):                                  # vent grooves on both sides
        for sy in (1, -1):
            t = t.cut(box(-127 + 7 * i, -123 + 7 * i, sy * 30 - 0.8, sy * 30 + 0.8, 0, 18))
    plate = lines(["PROJECT", "OLIVAW", "JW-1"], 6.0, 2.0, (-136, 0, 9), (0, -1, 0), (-1, 0, 0), -0.6)
    return t.cut(plate)


def tail_mount():
    """Mirror of the neck at the rear. It stops at x = -84: the rocker switch bezel starts at -83.5."""
    edge = SWITCH["x"] - SWITCH["along_x"] / 2 - 0.5                 # -84
    plate = box(-97, edge, -31, 31, Z0, Z0 + 4)
    block = box(-112, -93, -12, 12, 4, Z0 + 4)
    n = plate.fuse(block)
    for x, y in ((-88, 26), (-88, -26)):
        n = n.cut(cyl((x, y, Z0 - 1), (0, 0, 1), 6, 3.4))
    return n


def cage_side(sy):
    path = [(88, FOOT_Z + 2), (86, 44), (72, 60), (-62, 60), (-80, 44), (-88, FOOT_Z + 2)]
    y0 = sy * CAGE_Y
    c = bar(path, CAGE_W, CAGE_T, y0)
    c = c.fuse(bar([(86, 44), (-80, 44)], 5.0, CAGE_T, y0))
    c = c.fuse(bar([(55, 44), (30, 60)], 5.0, CAGE_T, y0)).fuse(bar([(-45, 44), (-20, 60)], 5.0, CAGE_T, y0))
    for x in (88, -88):                                    # feet over the deck screws
        ya, yb = sorted((sy * 21.0, sy * (CAGE_Y + CAGE_T / 2)))
        foot = box(x - 5, x + 5, ya, yb, FOOT_Z, FOOT_Z + 4)
        c = c.fuse(foot).cut(cyl((x, sy * 26, FOOT_Z - 1), (0, 0, 1), 6, 3.4))
    if sy > 0:                                             # 1 mm clear of the rocker switch
        c = c.cut(box(SWITCH["x"] - SWITCH["along_x"] / 2 - 1.0, -60, 0, 40, FOOT_Z - 1, FOOT_Z + 5))
    return c.clean()


def guard(sy):
    """The head guard: bolted to the front of the hoop (two M3 into inserts), so the hoop fits the bed."""
    return bar([(80, 46), (112, 52), (140, 43)], 5.0, CAGE_T, sy * CAGE_Y)


def cage_cross(x, z=60.0):
    b = box(x - 3, x + 3, -CAGE_Y - CAGE_T / 2, CAGE_Y + CAGE_T / 2, z - 3, z + 3)
    for sy in (1, -1):                                       # bolt bosses onto the hoops
        b = b.fuse(cyl((x, sy * (CAGE_Y - CAGE_T / 2 - 4.6), z - 5), (0, 0, 1), 8, 9.2))
    return b


def lamps():
    return cyl((75, 12, 60), (1, 0, 0), 2.5, 7).fuse(cyl((75, -12, 60), (1, 0, 0), 2.5, 7))


def build():
    ring, lens = eye()
    parts = [
        Part("a_head_shell", head(), "print_white", "cosmetic shell",
             "back (open) face down, no supports; the eye bore bridges as a circle", [((0, 1, 0), 90)]),
        Part("a_eye_bezel", ring, "print_black_pla", "cosmetic", "flange down", [((0, 1, 0), -90)]),
        Part("a_eye_lens", lens, "print_iceblue", "cosmetic", "flat", [((0, 1, 0), 90)]),
        Part("a_head_neck", neck(), "print_black", "structure (carries the head)",
             "plate down, no supports"),
        Part("a_tail_pack", tail(), "print_white", "cosmetic shell",
             "open front face down, no supports", [((0, 1, 0), -90)]),
        Part("a_tail_mount", tail_mount(), "print_black", "structure (carries the tail)",
             "plate down, no supports"),
        Part("a_cage_side_L", cage_side(1), "print_black", "light structure",
             "flat, outer face down", [((1, 0, 0), 90)]),
        Part("a_cage_side_R", cage_side(-1), "print_black", "light structure",
             "flat, outer face down", [((1, 0, 0), -90)]),
        Part("a_guard_L", guard(1), "print_black", "light structure (head guard)", "flat",
             [((1, 0, 0), 90)]),
        Part("a_guard_R", guard(-1), "print_black", "light structure (head guard)", "flat",
             [((1, 0, 0), -90)]),
        Part("a_cage_cross_F", cage_cross(72), "print_black", "light structure", "top face down",
             [((1, 0, 0), 180)]),
        Part("a_cage_cross_M", cage_cross(5), "print_black", "light structure", "top face down",
             [((1, 0, 0), 180)]),
        Part("a_cage_cross_R", cage_cross(-62), "print_black", "light structure", "top face down",
             [((1, 0, 0), 180)]),
        Part("a_cage_cross_H", cage_cross(136, 47.0), "print_black", "light structure (head guard)",
             "top face down", [((1, 0, 0), 180)]),
        Part("a_lamps", lamps(), "print_iceblue", "cosmetic (lamp lenses)", "flat", [((0, 1, 0), 90)]),
        Part("a_antenna", cyl((-62, 20, 63), (0, 0, 1), 52, 3.5), "print_black", "cosmetic",
             "lying down", [((1, 0, 0), 90)]),
        Part("a_antenna_tip", cyl((-62, 20, 115), (0, 0, 1), 6, 7.0), "print_yellow", "cosmetic", "flat"),
    ]
    return parts
