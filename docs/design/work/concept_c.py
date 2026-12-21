"""Concept C, "Sentinel": a tall, narrow, faceted torso standing on the deck between the legs, two
sensor pods on its front shoulders, and a keel under the tub that replaces the battery tray and
carries the battery lower. The tub, the deck and every moving part stay."""
from geo import (Part, box, cyl, hollow, lines, text, three_view, DECK_TOP as Z0, SWITCH,
                 TRAY_SCREWS, TUB_BOTTOM)

TITLE = "Sentinel"
IDEA = ("A tall faceted torso in two stepped blocks between the legs, the name down its side, two "
        "sensor pods on its brow, and a keel under the tub that replaces the battery tray and carries "
        "the battery 6 mm lower.")
EYE = (101.5, 19.0, 64.0)          # the left pod's lens
REPLACES = {"battery_tray": (25.9, [0.0, 0.0, -35.0])}   # CAD_REPORT.md mass; centre of its box
BATTERY_Z = -53.4                  # pack underside on the keel floor
ROOF, HALF = 76.0, 31.0            # front block; the cranks pass |y| = 35.5 below z 23
ROOF_R, HALF_R = 60.0, 29.0        # rear block: lower and narrower, a step in the silhouette
SPLIT = -10.0                      # where the two blocks meet (both are open there)
POD_Y, POD_Z = 19.0, 64.0
REAR = SWITCH["x"] + SWITCH["along_x"] / 2 + 2.0                    # -66.5: switch stays outside
KEEL_LOW = -56.0                   # 44.8 mm above the ground; the feet come up to z -60 at |y| 25


def block(x0, x1, roof, half, open_end):
    """One faceted torso block, open at the bottom and at the end that meets the other block."""
    sgn = 1 if open_end > 0 else -1
    lo_x, hi_x = (x0, x1)
    if sgn > 0:      # rear block: square front end (open), 45 degree rear chamfer
        side = [(lo_x, Z0), (hi_x, Z0), (hi_x, roof), (lo_x + 12, roof), (lo_x, roof - 12)]
    else:            # front block: raked front, square rear end (open)
        side = [(lo_x, Z0), (80, Z0), (84, 30), (84, 46), (64, roof), (lo_x, roof)]   # clears the ESP32
    t = hollow([(side,
                 [(lo_x, -half), (hi_x - 8, -half), (hi_x, -half + 8), (hi_x, half - 8), (hi_x - 8, half),
                  (lo_x, half)] if sgn < 0 else
                 [(lo_x, -half + 4), (lo_x + 4, -half), (hi_x, -half), (hi_x, half), (lo_x + 4, half),
                  (lo_x, half - 4)],
                 [(-half, Z0), (half, Z0), (half, roof - 14), (half - 14, roof), (-half + 14, roof),
                  (-half, roof - 14)])], 1.6)
    end = hi_x if sgn > 0 else lo_x
    return t.cut(box(end - 2, end + 2, -half + 1.6, half - 1.6, Z0 - 1, roof - 1.6))


def feet(t, xs):
    for x in xs:
        for y in (26.0, -26.0):
            lo, hi = sorted((y - 5.0, y + (8.0 if y > 0 else -8.0)))
            xa, xb = (70.0, 93.0) if x > 0 else (-93.0, REAR + 2)
            foot = box(xa, xb, lo, hi, Z0, Z0 + 4).cut(cyl((x, y, Z0 - 1), (0, 0, 1), 6, 3.4))
            if x < 0 and y > 0:                                    # round the switch, 0.5 mm off
                foot = foot.cut(box(SWITCH["x"] - SWITCH["along_x"] / 2 - 0.5, REAR + 2, 0, 30.0, Z0 - 1, Z0 + 5))
            t = t.fuse(foot)
    return t


def torso_front():
    t = feet(block(SPLIT, 84, ROOF, HALF, -1), (88,))
    for s in (1, -1):
        t = t.cut(text("JANSEN", 10.0, (37, s * HALF, 44), (-s, 0, 0), (0, s, 0), -0.6))
        for z in (28.0, 58.0):                                     # panel lines
            ya, yb = sorted((s * (HALF - 0.6), s * (HALF + 1.0)))
            t = t.cut(box(SPLIT + 4, 76, ya, yb, z, z + 1.0))
    for sy in (1, -1):                                             # sockets for the pods
        t = t.cut(pod(sy))
    return t.clean()


def torso_rear():
    t = feet(block(REAR, SPLIT - 1, ROOF_R, HALF_R, 1), (-88,))
    for i in range(4):                                             # vents near the heat sink
        t = t.cut(box(-27 + 4 * i, -25 + 4 * i, -12, 12, ROOF_R - 3, ROOF_R + 1))
    plate = lines(["PROJECT", "OLIVAW", "JW-1"], 6.0, 2.2, (REAR, 0, 36.5), (0, -1, 0), (-1, 0, 0), -0.6)
    return t.cut(plate).clean()


def pod(sy):
    """A short octagonal sensor drum: reads as an eye, not a barrel (the brand's robots are never weapons)."""
    y, z, r = sy * POD_Y, POD_Z, 12.0
    k = r * 0.4142
    f = [(y - k, z - r), (y + k, z - r), (y + r, z - k), (y + r, z + k), (y + k, z + r), (y - k, z + r),
         (y - r, z + k), (y - r, z - k)]
    body = three_view([(66, z - r), (96, z - r), (100, z - r + 4), (100, z + r - 4), (96, z + r), (66, z + r)],
                      [(66, y - r), (96, y - r), (100, y - r + 4), (100, y + r - 4), (96, y + r), (66, y + r)], f)
    return body.cut(cyl((95, y, z), (1, 0, 0), 6, 17.4))


def bezel(sy):
    y, z = sy * POD_Y, POD_Z
    ring = cyl((96, y, z), (1, 0, 0), 5.5, 17.2).fuse(cyl((100, y, z), (1, 0, 0), 1.5, 20.0))
    ring = ring.cut(cyl((95, y, z), (1, 0, 0), 8, 13.4))
    lens = cyl((98.5, y, z), (1, 0, 0), 2.0, 13.0)
    return ring, lens


def yoke():
    """Black PETG saddle under both pods, inside the torso (M3 into inserts in the torso walls)."""
    return box(58, 72, -29, 29, 48, 51.6)


def keel():
    k = hollow([(
        [(-78, TUB_BOTTOM), (78, TUB_BOTTOM), (66, KEEL_LOW), (-66, KEEL_LOW)],
        [(-78, -24), (-72, -30), (72, -30), (78, -24), (78, 24), (72, 30), (-72, 30), (-78, 24)],
        [(-30, TUB_BOTTOM), (30, TUB_BOTTOM), (30, -34), (20, KEEL_LOW), (-20, KEEL_LOW), (-30, -34)])],
        2.4, up=True)
    for x, y in TRAY_SCREWS:                                       # lugs on the tray screws
        lug = box(x - 5, x + 5, y - 5, y + 5, TUB_BOTTOM - 4, TUB_BOTTOM).cut(
            cyl((x, y, TUB_BOTTOM - 5), (0, 0, 1), 6, 3.4))
        k = k.fuse(lug)
    k = k.cut(box(-80, -70, -12, 12, -40, -30))                    # battery lead slot at the rear
    for x in (-30, 30):                                            # strap slots
        k = k.cut(box(x - 1.5, x + 1.5, -10.5, 10.5, KEEL_LOW - 1, KEEL_LOW + 4))
    return k.clean()


def build():
    rl, ll = bezel(1)
    rr, lr = bezel(-1)
    return [
        Part("c_torso_front", torso_front(), "print_white", "cosmetic shell on the two front deck screws",
             "roof down, no supports (chamfers 45 degrees or steeper)", [((1, 0, 0), 180)]),
        Part("c_torso_rear", torso_rear(), "print_white", "cosmetic shell on the two rear deck screws",
             "roof down, no supports", [((1, 0, 0), 180)]),
        Part("c_pod_L", pod(1), "print_white", "cosmetic", "on its back face, no supports",
             [((0, 1, 0), 90)], fill=0.15),
        Part("c_pod_R", pod(-1), "print_white", "cosmetic", "on its back face, no supports",
             [((0, 1, 0), 90)], fill=0.15),
        Part("c_pod_yoke", yoke(), "print_black", "carries the pods", "flat"),
        Part("c_bezel_L", rl, "print_black_pla", "cosmetic", "flat", [((0, 1, 0), 90)]),
        Part("c_bezel_R", rr, "print_black_pla", "cosmetic", "flat", [((0, 1, 0), 90)]),
        Part("c_lens_L", ll, "print_iceblue", "cosmetic (camera window)", "flat", [((0, 1, 0), 90)]),
        Part("c_lens_R", lr, "print_yellow", "cosmetic (range sensor window)", "flat", [((0, 1, 0), 90)]),
        Part("c_keel", keel(), "print_white_petg", "structure: carries the battery (replaces the tray)",
             "open top up, no supports (V faces 61 degrees from the bed)"),
    ]
