"""The droid head (E Vanguard's one-eyed head) on its black chin mount, its eye and the mast.

* Chin: a black bracket screwed to the keel's front end wall (two M3 x 8 into the inserts of
  keel.CHIN_BOSS) with a platform forward under the head. Printed standing on its plate.
* Head: a wide faceted shell open at the back, with a flat front round the eye window so it prints
  face down; every facet that leans out from the front is at 45 degrees. A rail on its floor takes
  two inserts for the screws up through the chin platform. Three vents on the left cheek.
* Eye: a window through the front for the active area of a 0.96 inch SSD1306 module (the
  olivaw-eyes kit, `Layout::CYCLOPS`), framed by a black bezel hood. Four standoffs behind the
  front take the module (M2 x 5 self-tapping from behind, through the open back); its four wires
  run along the ceiling and out of the open back into the braided sleeve to the deck (I2C0, GPIO32
  SDA and GPIO33 SCL). The display is optional: without it an ice-blue blank lens, with a ring and a
  pupil on its face, is glued into the window, and the head looks finished.
* A yellow status window under the eye, right.

Every size of the module is a catalogue value, [measure]: board 27 x 27.3, glass 26.7 x 19.3 x 1.5,
active area 21.74 x 10.86 sitting 1.5 mm above the board's centre, M2 holes on a 24 mm square.
"""
import math

import cadquery as cq

import config as K
import keel
from geom import Block, box, cyl, plan, shell, side, union

XB, XF = 104.0, 132.0            # head back and front faces
HW, Z0, Z1 = 21.0, 3.0, 36.0     # half width, underside, top
CH = 3.0                         # the front's lower chamfer; the upper one is 4
SCREWS = (110.0, 122.0)          # chin to head, x on the centre line
CHIN_Y = 19.0                    # plate half width (the keel screws are at y = 15)
CHIN_W = 6.0                     # gusset and platform half width
CHIN_T = 3.0                     # plate and platform thickness

OLED_BOARD = (27.0, 27.3, 1.2)   # along y, along z, thick [measure]
OLED_GLASS = (26.7, 19.3, 1.5)   # [measure]
OLED_AA = (21.74, 10.86)         # active area [measure]
AA_DZ = 1.5                      # active area centre above the board centre [measure]
HOLE_PITCH = 24.0                # M2 holes, square [measure]
ZC = 19.0                        # board centre height
WIN = (OLED_AA[0] + 2.0, OLED_AA[1] + 2.0)        # the window: 1 mm round the active area
WIN_Z = ZC + AA_DZ
BEZEL = (31.0, 20.0, 2.4)        # hood outside: along y, along z, proud of the front
STATUS = (12.5, 7.6)             # yellow status window (y, z)


def _block():
    sd = [(XB, 8.0), (XB + 5.0, Z0), (XF - CH, Z0), (XF, Z0 + CH), (XF, Z1 - 4.0), (XF - 4.0, Z1), (XB, Z1)]
    pl = [(XB, -HW), (XF - 4.0, -HW), (XF, -HW + 4.0), (XF, HW - 4.0), (XF - 4.0, HW), (XB, HW)]
    fr = [(-HW, 8.0), (-HW + 5.0, Z0), (HW - 5.0, Z0), (HW, 8.0), (HW, Z1 - 5.0), (HW - 5.0, Z1), (-HW + 5.0, Z1),
          (-HW, Z1 - 5.0)]
    return Block(sd, pl, fr)


def standoffs():
    """Four posts from the front wall back to the module's board, 3.4 mm round, 1.6 mm pilot holes."""
    x0, x1 = XF - K.SKIN + 0.01, XF - K.SKIN - OLED_GLASS[2]
    h = HOLE_PITCH / 2
    posts = union([cyl((x1, y, ZC + z), (1, 0, 0), x0 - x1, 3.4) for y in (-h, h) for z in (-h, h)])
    pilots = union([cyl((x1 - 0.1, y, ZC + z), (1, 0, 0), x0 - x1, 1.6) for y in (-h, h) for z in (-h, h)])
    return posts.intersect(_block().solid()), pilots


def vents():
    """E's three grille slots on the left cheek (vents only: the buzzer lives in the tail, where its
    grams help the balance)."""
    xc, zc = XF - 12.0, (Z0 + Z1) / 2
    return union([box(xc - 5.0, xc + 5.0, HW - 3.0, HW + 1.0, z - 0.6, z + 0.6) for z in (zc - 4.0, zc, zc + 4.0)])


def head():
    b = _block()
    s = shell([b], K.SKIN, down=False)
    s = s.cut(box(XB - 1.0, XB + K.SKIN + 0.01, -HW - 1.0, HW + 1.0, Z0 - 1.0, Z1 + 1.0))   # open back: no ledge
    s = s.cut(box(XF - K.SKIN - 1.0, XF + 1.0, -WIN[0] / 2, WIN[0] / 2, WIN_Z - WIN[1] / 2, WIN_Z + WIN[1] / 2))
    sy, sz = STATUS
    s = s.cut(cyl((XF - K.SKIN - 1.0, sy, sz), (1, 0, 0), 3.0, 3.6))
    fin = Block([(XB + 6.0, Z1 - 1.0), (XF - 10.0, Z1 - 1.0), (XF - 15.0, Z1 + 4.0), (XB + 11.0, Z1 + 4.0)],
                [(XB + 6.0, -1.2), (XF - 10.0, -1.2), (XF - 10.0, 1.2), (XB + 6.0, 1.2)],
                [(-1.2, Z1 - 1.0), (1.2, Z1 - 1.0), (1.2, Z1 + 4.0), (-1.2, Z1 + 4.0)])         # 45 degree ends
    s = s.fuse(fin.solid())
    rail = box(XB + K.SKIN, XF - 5.0, -4.6, 4.6, Z0, Z0 + 7.0)                       # insert rail, behind the module
    s = s.fuse(rail.intersect(b.solid()))
    for x in SCREWS:
        s = s.cut(cyl((x, 0, Z0 - 0.1), (0, 0, 1), 5.6, 4.0))
    posts, pilots = standoffs()
    s = s.fuse(posts).cut(pilots)
    s = s.cut(vents())
    for x in (XB + 12.0,):                                                            # panel line round the head
        s = s.cut(box(x - 0.4, x + 0.4, -40, 40, -10, 60).intersect(b.solid().cut(b.inner(0.6, False))))
    return s.clean()


def face():
    """The black bezel hood round the eye window (glued on the front), the ice-blue blank lens that
    fills the window when no display is fitted (a ring and a pupil on its face) and the yellow
    status window. Returns (bezel, blank, status)."""
    bw, bh, bd = BEZEL
    wy, wz = WIN
    hood = Block([(XF, WIN_Z - bh / 2), (XF + bd, WIN_Z - bh / 2), (XF + bd, WIN_Z + bh / 2), (XF, WIN_Z + bh / 2)],
                 [(XF, -bw / 2), (XF + bd, -bw / 2), (XF + bd, bw / 2), (XF, bw / 2)],
                 [(-bw / 2 + 3, WIN_Z - bh / 2), (bw / 2 - 3, WIN_Z - bh / 2), (bw / 2, WIN_Z - bh / 2 + 3),
                  (bw / 2, WIN_Z + bh / 2 - 3), (bw / 2 - 3, WIN_Z + bh / 2), (-bw / 2 + 3, WIN_Z + bh / 2),
                  (-bw / 2, WIN_Z + bh / 2 - 3), (-bw / 2, WIN_Z - bh / 2 + 3)]).solid()
    # the opening widens 45 degrees towards the front (a hood): a pyramid frustum cut
    w0 = cq.Wire.makePolygon([cq.Vector(XF - 0.01, y, z) for y, z in
                              ((-wy / 2, WIN_Z - wz / 2), (wy / 2, WIN_Z - wz / 2), (wy / 2, WIN_Z + wz / 2),
                               (-wy / 2, WIN_Z + wz / 2))], close=True)
    e = bd + 0.02
    w1 = cq.Wire.makePolygon([cq.Vector(XF + e, y, z) for y, z in
                              ((-wy / 2 - e, WIN_Z - wz / 2 - e), (wy / 2 + e, WIN_Z - wz / 2 - e),
                               (wy / 2 + e, WIN_Z + wz / 2 + e), (-wy / 2 - e, WIN_Z + wz / 2 + e))], close=True)
    hood = hood.cut(cq.Solid.makeLoft([w0, w1]))
    c = 0.15
    blank = box(XF - K.SKIN, XF, -wy / 2 + c, wy / 2 - c, WIN_Z - wz / 2 + c, WIN_Z + wz / 2 - c)
    flange = box(XF - K.SKIN - 0.8, XF - K.SKIN, -wy / 2 - 1.5, wy / 2 + 1.5, WIN_Z - wz / 2 - 1.5, WIN_Z + wz / 2 + 1.5)
    blank = blank.fuse(flange)
    ring = cyl((XF - 0.6, 0, WIN_Z), (1, 0, 0), 1.0, 9.0).cut(cyl((XF - 1.0, 0, WIN_Z), (1, 0, 0), 2.0, 7.4))
    blank = blank.cut(ring).cut(cyl((XF - 0.6, -1.0, WIN_Z), (1, 0, 0), 1.0, 3.2))      # the ring, the pupil
    sy, sz = STATUS
    status = cyl((XF - K.SKIN, sy, sz), (1, 0, 0), K.SKIN + 0.6, 3.4)
    return hood.clean(), blank.clean(), status


def oled():
    """The bought module as a block: board, glass and the header pins at its top edge [measure]."""
    bw, bh, bt = OLED_BOARD
    gw, gh, gt = OLED_GLASS
    xg = XF - K.SKIN
    glass = box(xg - gt, xg, -gw / 2, gw / 2, ZC - gh / 2 + 0.5, ZC + gh / 2 + 0.5)
    board = box(xg - gt - bt, xg - gt, -bw / 2, bw / 2, ZC - bh / 2, ZC + bh / 2)
    pins = box(xg - gt - bt - 8.0, xg - gt - bt, -5.1, 5.1, ZC + bh / 2 - 2.5, ZC + bh / 2 - 0.5)
    return glass.fuse(board).fuse(pins)


def oled_render():
    """The module for the pictures: black board, a dark panel, and the olivaw-eyes CYCLOPS lens eye
    lit on it (a rounded ring 64 x 41 px, a pupil 17 px with its highlight; 0.17 mm a pixel)."""
    xg = XF - K.SKIN
    px = OLED_AA[0] / 128.0
    panel = box(xg - 0.2, xg, -OLED_AA[0] / 2, OLED_AA[0] / 2, WIN_Z - OLED_AA[1] / 2, WIN_Z + OLED_AA[1] / 2)

    def rrect(w, h, r, x0, t):
        return (cq.Workplane("YZ", origin=(x0, 0, WIN_Z)).sketch().rect(w, h).vertices().fillet(r).finalize()
                .extrude(t).val())

    w, h, lw = 64 * px, 41 * px, 2 * px
    ring = rrect(w, h, h / 2 - 0.01, xg, 0.05).cut(rrect(w - 2 * lw, h - 2 * lw, h / 2 - lw - 0.02, xg - 0.1, 0.3))
    pupil = cyl((xg, 0.0, WIN_Z), (1, 0, 0), 0.05, 17 * px).cut(cyl((xg - 0.1, -3 * px, WIN_Z + 3 * px), (1, 0, 0),
                                                                     0.3, 4 * px))
    return [(oled().cut(panel), "black"), (panel, "glass"), (ring.fuse(pupil), "screen")]


def chin():
    """Black chin bracket: a plate on the keel's front face (wide enough for the two screws), a
    45 degree gusset and a narrower platform under the head. Each part is one profile across y."""
    x0, t = K.L, CHIN_T
    plate = box(x0, x0 + t, -CHIN_Y, CHIN_Y, -8.0, 14.0)
    prof = [(x0 + 1.0, -8.0), (x0 + t, -8.0), (x0 + t + Z0 - t + 8.0, Z0 - t), (XF - 6.0, Z0 - t), (XF - 6.0, Z0),
            (x0 + 1.0, Z0)]
    arm = side(prof).intersect(box(-300, 300, -CHIN_W, CHIN_W, -300, 300))
    c = plate.fuse(arm)
    for y, z in keel.CHIN_BOSS:
        c = c.cut(cyl((x0 - 1.0, y, z), (1, 0, 0), t + 2.0, 3.4))
    for x in SCREWS:
        c = c.cut(cyl((x, 0, Z0 - t - 1.0), (0, 0, 1), t + 2.0, 3.4))
    return c.clean()


def mast(af=5.0):
    """The sensor mast (black, the one asymmetric thing on the hull): a hexagonal shaft that plugs
    into the socket in the rear mass and a sensor head with a slot, both flush on one side so it
    prints lying on that flat."""
    from masses import MAST_AT
    x, y = MAST_AT
    r = af / math.sqrt(3.0)
    h = af / 2.0
    z0, zt = K.TOP_DECK - 19.0, K.TOP_DECK
    shaft = plan([(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in range(0, 360, 60)])
    shaft = shaft.intersect(box(-300, 300, -300, 300, z0, zt + 26.0))
    headb = Block([(x - 6, zt + 24.0), (x + 4, zt + 24.0), (x + 7, zt + 27.0), (x + 4, zt + 30.0), (x - 6, zt + 30.0)],
                  [(x - 6, y - h), (x + 7, y - h), (x + 7, y + h), (x - 6, y + h)],
                  [(y - h, zt + 24.0), (y + h, zt + 24.0), (y + h, zt + 30.0), (y - h, zt + 30.0)]).solid()
    headb = headb.cut(box(x + 3.0, x + 8.0, y - 1.6, y + 1.6, zt + 26.4, zt + 27.6))
    return shaft.fuse(headb).clean()


def cable_path():
    return [(90.0, -16.0, 24.0), (99.0, -17.0, 15.0), (102.0, -17.0, 6.0), (105.0, -15.0, 12.0)]


def cable(dia=4.0):
    pts = cable_path()
    path = cq.Workplane().spline([cq.Vector(*p) for p in pts]).val()
    prof = cq.Wire.makeCircle(dia / 2, cq.Vector(*pts[0]), cq.Vector(*[b - a for a, b in zip(pts[0], pts[1])]))
    return cq.Solid.sweep(prof, [], cq.Wire.assembleEdges([path]), isFrenet=True)
