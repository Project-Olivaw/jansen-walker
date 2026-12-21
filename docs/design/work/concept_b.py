"""Concept B, "Carapace": two armoured humps over the leg pairs, a low saddle between them and a
sensor prow between the front legs. Each hump stands on two tubes that take the deck screws; the
tub, the deck and every moving part stay."""
from geo import (Part, box, cyl, hollow, lines, text, three_view, DECK_SCREWS,
                 DECK_TOP as Z0, LEG_TOP_Z, SWITCH)

TITLE = "Carapace"
IDEA = ("Two armoured humps over the leg pairs, reaching out over the legs like a shell, a low "
        "saddle between them with a window onto the drive board, a sensor prow with a black visor "
        "and one lens between the front legs, and a tail with the plate.")
EYE = (141.5, 0.0, 27.0)
UNDER = LEG_TOP_Z + 3.7            # 43.5: hull underside over the legs
ROOF = 62.0
SADDLE = 57.5                      # L298N heat sink top is 52
T = 1.6
W = 58.5                           # half width over the legs (they reach |y| = 57.4)
NOSE_W = 36.5                      # prow and tail half width (legs come to |y| = 42 there)


def front_views():
    hump = ([(36, UNDER), (112, UNDER), (120, 51), (110, ROOF), (52, ROOF), (36, ROOF - 16)],
            [(36, -W), (100, -W), (120, -38), (120, 38), (100, W), (36, W)],
            [(-W, UNDER), (W, UNDER), (W, 50), (W - 12, ROOF), (-W + 12, ROOF), (-W, 50)])
    prow = ([(98, 6), (126, 6), (138, 18), (138, 36), (128, 46), (98, 46)],
            [(98, -NOSE_W), (128, -NOSE_W), (138, -26), (138, 26), (128, NOSE_W), (98, NOSE_W)],
            [(-NOSE_W, 12), (-NOSE_W + 6, 6), (NOSE_W - 6, 6), (NOSE_W, 12), (NOSE_W, 46), (-NOSE_W, 46)])
    return [hump, prow]


def rear_views():
    hump = ([(-110, UNDER), (-36, UNDER), (-36, ROOF - 16), (-52, ROOF), (-100, ROOF), (-110, 52)],
            [(-110, -46), (-100, -W), (-36, -W), (-36, W), (-100, W), (-110, 46)],
            [(-W, UNDER), (W, UNDER), (W, 50), (W - 12, ROOF), (-W + 12, ROOF), (-W, 50)])
    tail = ([(-98, 6), (-116, 6), (-122, 12), (-122, 40), (-116, 46), (-98, 46)],
            [(-98, -NOSE_W), (-116, -NOSE_W), (-122, -30), (-122, 30), (-116, NOSE_W), (-98, NOSE_W)],
            [(-NOSE_W, 10), (-NOSE_W + 4, 6), (NOSE_W - 4, 6), (NOSE_W, 10), (NOSE_W, 46), (-NOSE_W, 46)])
    return [hump, tail]


def tubes(h, xs):
    for x, y in DECK_SCREWS:                 # tubes down to the deck screws, M3 x 12
        if x not in xs:
            continue
        tube = cyl((x, y, Z0), (0, 0, 1), ROOF - T - Z0, 10.0)
        if x < 0 and y > 0:                  # 0.5 mm off the rocker switch bezel
            flat = SWITCH["x"] - SWITCH["along_x"] / 2 - 0.5
            tube = tube.cut(box(flat, flat + 20, y - 10, y + 10, Z0 - 1, ROOF))
        tube = tube.cut(cyl((x, y, Z0 + 4), (0, 0, 1), ROOF, 6.6)).cut(cyl((x, y, Z0 - 1), (0, 0, 1), 6, 3.4))
        h = h.fuse(tube).cut(cyl((x, y, ROOF - 3), (0, 0, 1), 6, 6.6))
    return h


def shell_front():
    h = tubes(hollow(front_views(), T), (88.0,))
    for s in (1, -1):                        # JANSEN on the 45 degree shoulders
        o = (74, s * (W - 6), 56)
        h = h.cut(text("JANSEN", 8.0, o, (-s, 0, 0), (0, s * 0.7071, 0.7071), -0.6))
    return h.clean()


def shell_rear():
    h = tubes(hollow(rear_views(), T), (-88.0,))
    sx, sy = SWITCH["x"], SWITCH["y"]        # finger port over the rocker switch
    h = h.cut(box(sx - 11, sx + 11, sy - 12, sy + 12, ROOF - 3, ROOF + 1))
    plate = lines(["PROJECT", "OLIVAW", "JW-1"], 6.5, 2.5, (-122, 0, 26), (0, -1, 0), (-1, 0, 0), -0.6)
    return h.cut(plate).clean()


def saddle():
    """The low middle panel between the humps, with the engine window over the L298N. Four tabs
    take M3 screws into inserts in bosses on the humps' end walls."""
    s = hollow([([(-35, 30), (35, 30), (35, SADDLE - 8), (29, SADDLE), (-29, SADDLE), (-35, SADDLE - 8)],
                 [(-35, -34), (35, -34), (35, 34), (-35, 34)],
                 [(-34, 30), (34, 30), (34, SADDLE - 8), (26, SADDLE), (-26, SADDLE), (-34, SADDLE - 8)])], T)
    s = s.cut(three_view([(-27, SADDLE - 4), (21, SADDLE - 4), (21, SADDLE + 1), (-27, SADDLE + 1)],
                         [(-27, -14), (-23, -18), (17, -18), (21, -14), (21, 14), (17, 18), (-23, 18), (-27, 14)],
                         [(-18, SADDLE - 4), (18, SADDLE - 4), (18, SADDLE + 1), (-18, SADDLE + 1)]))
    # both ends stay open: the ESP32 header pins pass under the front end, and the humps close the view
    s = s.cut(box(-37, -33.4, -32.4, 32.4, 29, SADDLE - T)).cut(box(33.4, 37, -32.4, 32.4, 29, SADDLE - T))
    for x in (-40.0, 33.0):
        for y in (-22.0, 14.0):
            s = s.fuse(box(x, x + 7, y, y + 8, SADDLE - 10, SADDLE - 7))
    return s.clean()


def build():
    visor = box(138, 140, -24, 24, 22, 32)
    lens = cyl((140, 0, 27), (1, 0, 0), 1.5, 9.0)
    roof_down = [((1, 0, 0), 180)]
    return [
        Part("b_shell_front", shell_front(), "print_white", "cosmetic shell on the two front deck screws",
             "roof down, no supports (every chamfer is 45 degrees or steeper)", roof_down),
        Part("b_shell_rear", shell_rear(), "print_white", "cosmetic shell on the two rear deck screws",
             "roof down, no supports; the tail top bridges 12 mm", roof_down),
        Part("b_saddle", saddle(), "print_white", "cosmetic, screwed to both humps", "roof down", roof_down),
        Part("b_visor", visor, "print_black_pla", "cosmetic", "flat, front face down", [((0, 1, 0), 90)]),
        Part("b_lens", lens, "print_iceblue", "cosmetic", "flat", [((0, 1, 0), 90)]),
    ]
