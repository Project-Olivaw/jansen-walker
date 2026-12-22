"""The optional droid voice (the olivaw-voice kit). Nothing depends on it: the walker is built,
balanced and checked without it, and leaving it out changes no other piece.

* Buzzer (the minimum voice): a KY-006 board in two card guides inside the tail of the rear mass,
  its can facing three grille slots in the tail's back wall. The guides print with the rear mass.
  (Round two put it in the head's cheek; at the tail its 3 g move the centre of mass back instead
  of forward.)
* Speaker (optional): a 1 W 8 ohm micro speaker firing down out of a sealed back box with a port in
  its lid, hung under the rear mass's roof from two bosses that are always there (two M3 x 6
  self-tapping into 2.6 mm holes). At the back its grams help the balance, unlike in the head.
* Amplifier: a Mini PAM8403 on foam tape on the speaker box's -y wall, on the 5 V rail. (The
  deck is a proven keep zone and has no free spot clear of the rear screws and the battery lead.)

All sizes of bought parts are catalogue values, [measure].
"""
import config as K
from geom import box, cyl, union

BOX_AT = (-72.6, -5.8, 44.5)         # centre of the box's underside: behind the spine's beam, beside the switch
                                     # port, between the deck screw tubes, 4.5 mm over the legs
CAVITY = (33.0, 20.4, 18.0)          # inside: along x, along y, up (12.1 cm3; the kit suggests about 15)
WALL = 1.6
PORT = 5.5
BOSS_X = (-79.0, -60.0)              # bosses under the rear roof, beside the box on its -y side
BOSS_Y = BOX_AT[1] - (CAVITY[1] / 2 + WALL) - 4.0


def _box_extent():
    x, y, z = BOX_AT
    cx, cy, cz = CAVITY
    return (x - cx / 2 - WALL, x + cx / 2 + WALL, y - cy / 2 - WALL, y + cy / 2 + WALL, z, z + cz + WALL)


def speaker_box():
    """The open-topped box, floor down; the speaker sits on the floor over its hole."""
    x, y, z = BOX_AT
    cx, cy, cz = CAVITY
    x0, x1, y0, y1, z0, z1 = _box_extent()
    b = box(x0, x1, y0, y1, z0, z1).cut(box(x - cx / 2, x + cx / 2, y - cy / 2, y + cy / 2, z + WALL, z1 + 1))
    sx, sy = K.SPEAKER[0], K.SPEAKER[1]              # the speaker lies along: 30 along x, 20 along y
    return b.cut(box(x - sx / 2 + 1.5, x + sx / 2 - 1.5, y - sy / 2 + 1.5, y + sy / 2 - 1.5, z - 1, z + WALL + 1)).clean()


def lid():
    """The lid (glued on), with a tab along the -y side to the two bosses and the port tube down
    into the box."""
    x, y, z = BOX_AT
    x0, x1, y0, y1, z0, z1 = _box_extent()
    t = box(x0, x1, y0, y1, z1, z1 + WALL).fuse(box(min(BOSS_X) - 4.5, max(BOSS_X) + 4.5, BOSS_Y - 4.5, y0 + 0.01,
                                                    z1, z1 + WALL))
    for bx in BOSS_X:
        t = t.cut(cyl((bx, BOSS_Y, z1 - 1), (0, 0, 1), 5.0, 3.4))
    px, py = x + CAVITY[0] / 2 - 6.0, y + CAVITY[1] / 2 - 6.0
    t = t.fuse(cyl((px, py, z1 - 8.0), (0, 0, 1), 8.0, PORT + 2 * WALL))
    return t.cut(cyl((px, py, z1 - 9.0), (0, 0, 1), 12.0, PORT)).clean()


def bosses(roof_under):
    """Bosses that hang from the rear roof to the lid's top, with 2.6 mm holes for M3 self-tapping
    screws from below. Always printed (about 0.3 g): nothing has to change to fit the speaker."""
    _, _, _, _, _, z1 = _box_extent()
    top = z1 + WALL
    out, holes = [], []
    for bx in BOSS_X:
        out.append(cyl((bx, BOSS_Y, top), (0, 0, 1), roof_under - top + 0.5, 7.0))
        holes.append(cyl((bx, BOSS_Y, top - 0.1), (0, 0, 1), min(roof_under - top + 1.0, 6.0), 2.6))
    return union(out), union(holes)


def speaker():
    x, y, z = BOX_AT
    sx, sy = K.SPEAKER[0], K.SPEAKER[1]
    return box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z + WALL, z + WALL + K.SPEAKER[2])


def amp():
    """The amplifier board standing against the box's -y wall, under the lid's tab."""
    x, _, _ = BOX_AT
    _, _, y0, _, _, z1 = _box_extent()
    return box(x - K.AMP[0] / 2, x + K.AMP[0] / 2, y0 - K.AMP[2], y0, z1 - 2.0 - K.AMP[1], z1 - 2.0)


CAN_AT = (-104.3, 0.0, 50.0)         # buzzer can centre: facing back, 0.5 mm from the tail's back wall
SLOT_Z = (47.0, 50.0, 53.0)


def buzzer_mount():
    """Two card guides hanging from the rear mass's roof (the board slides up into them from below
    and takes a dab of hot glue) and three grille slots in the tail's back wall. Returns
    (guides, slots); both are part of the rear mass whether the buzzer is fitted or not."""
    x, y, z = CAN_AT
    bl, bh, bt = K.BUZZER_BOARD
    h = K.BUZZER_CAN[1]
    xb = x + h / 2                                   # the board's face towards the can
    z0 = z - bh / 2
    out = []
    for sy in (1, -1):
        y_in, y_out = sy * (bl / 2 - 0.8), sy * (bl / 2 + 2.2)
        g = box(xb - 1.8, xb + bt + 1.8, min(y_in, y_out), max(y_in, y_out), z0 - 1.0, 90.0)
        g = g.cut(box(xb - 0.2, xb + bt + 0.2, min(sy * (bl / 2 - 1.0), sy * (bl / 2 + 0.3)),
                      max(sy * (bl / 2 - 1.0), sy * (bl / 2 + 0.3)), z0 - 2.0, z0 + bh + 0.3))
        out.append(g)
    slots = [box(K.TAIL_X - 1.0, K.TAIL_X + K.SKIN + 1.0, -6.0, 6.0, sz - 0.6, sz + 0.6) for sz in SLOT_Z]
    return union(out), union(slots)


def buzzer():
    """The KY-006 board and its can, can facing back (-x)."""
    x, y, z = CAN_AT
    bl, bh, bt = K.BUZZER_BOARD
    d, h = K.BUZZER_CAN
    board = box(x + h / 2, x + h / 2 + bt, y - bl / 2, y + bl / 2, z - bh / 2, z + bh / 2)
    return board.fuse(cyl((x - h / 2, y, z), (1, 0, 0), h, d))
