"""Where the optional droid voice (the olivaw-voice kit) would go in a round-two concept. Nothing
depends on it: the walker is built, balanced and checked the same way with or without it.

* A passive buzzer, the minimum voice: a KY-006 board (about 18.5 x 15 mm, buzzer about 12 mm
  round; both [measure]) in a pocket inside the head's left cheek, behind three grille slots.
* The optional speaker: a 1 W 8 ohm micro speaker (taken as 30 x 20 x 4.5 mm, [measure]) firing
  down out of a sealed back box of about 15 cm3 net of the speaker, with a 5.5 mm port tube through
  its side wall. It sits at the back of the body, not in the head: there its 13 g help
  the balance instead of pushing the centre of mass forward, and the head stays free for the
  sensor face and a camera.
* A Mini PAM8403 amplifier board (about 22 x 18 mm, [measure]) on the deck next to the buck, on
  the 5 V rail.

Bought parts are drawn as plain blocks with their catalogue mass ([measure]).
"""
import geo
from geo import Part, box, cyl

geo.SPOOLS.setdefault("bought", ("Bought part, not printed", 1000.0))
geo.RENDER.setdefault("bought", "#2f7de1")

BOUGHT_G = {"buzzer": 2.0, "speaker": 3.5, "amp": 1.5}      # catalogue values, [measure]
WIRES_G = 3.0                                                # leads and connectors, an estimate
POCKET = (19.1, 15.6, 11.0)       # inside: the board's 18.5 x 15 plus 0.3 mm a side, 11 mm deep
SPK = (30.0, 20.0, 4.5)           # speaker outline [measure]
CAVITY = (44.0, 25.0, 16.0)       # back box inside: 17.6 cm3 gross, about 14.9 net of the speaker
WALL = 1.6
PORT = 5.5
AMP = (22.0, 18.0, 4.0)


class Bought(Part):
    def __init__(self, name, shape, grams, role):
        super().__init__(name, shape, "bought", role, "bought, not printed")
        self.grams = grams

    def mass_g(self):
        return self.grams


def pocket(key, at):
    """The buzzer pocket on the inside of the left cheek (wall face at y = at[1]), and the grille
    slots to cut through the cheek. at: (x, inner wall y, z)."""
    x, y, z = at
    lx, lz, d = POCKET
    outer = box(x - lx / 2 - WALL, x + lx / 2 + WALL, y - d - WALL, y, z - lz / 2 - WALL, z + lz / 2 + WALL)
    cup = outer.cut(box(x - lx / 2, x + lx / 2, y - d - WALL - 1.0, y + 1.0, z - lz / 2, z + lz / 2))
    cup = cup.fuse(box(x - lx / 2 - WALL, x + lx / 2 + WALL, y - d - WALL, y - d, z - 1.0, z + 1.0))  # a bar holds the board
    board = box(x - 9.25, x + 9.25, y - 1.6 - 0.3, y - 0.3, z - 7.5, z + 7.5)
    can = cyl((x, y - 0.3 - 1.6, z), (0, -1, 0), 8.0, 6.0)
    grille = [box(x - 5.0, x + 5.0, y - 1.0, y + 6.0, zz - 0.6, zz + 0.6) for zz in (z - 4.0, z, z + 4.0)]
    parts = [Part(key + "_voice_pocket", cup, "print_black_pla", "buzzer pocket: a frame with a bar behind the board (prints with the head in stage B)",
                  "with the head"),
             Bought(key + "_voice_buzzer", board.fuse(can), BOUGHT_G["buzzer"], "passive buzzer, KY-006 [measure]")]
    return parts, grille


def speaker(key, at, along="x", cavity=CAVITY):
    """The speaker in its sealed back box, firing down through the box floor; the 5.5 mm port is a
    tube through the side wall. at: centre of the box's underside (x, y, z); along: the axis of the
    box's long side (and the speaker's); cavity: inside size along, across, up."""
    x, y, z = at
    cx, cy, cz = cavity if along == "x" else (cavity[1], cavity[0], cavity[2])
    sx, sy = (SPK[0], SPK[1]) if along == "x" else (SPK[1], SPK[0])
    outer = box(x - cx / 2 - WALL, x + cx / 2 + WALL, y - cy / 2 - WALL, y + cy / 2 + WALL, z, z + cz + 2 * WALL)
    inner = box(x - cx / 2, x + cx / 2, y - cy / 2, y + cy / 2, z + WALL, z + WALL + cz)
    hole = box(x - sx / 2 + 1.5, x + sx / 2 - 1.5, y - sy / 2 + 1.5, y + sy / 2 - 1.5, z - 1, z + WALL + 1)
    pz = z + WALL + SPK[2] + 4.0 + PORT / 2
    if along == "x":                      # port through the +y wall, tube inwards
        o, n, edge = (x + cx / 2 - 6.0, y + cy / 2 + WALL + 0.5, pz), (0, -1, 0), cy
    else:                                 # port through the +x wall
        o, n, edge = (x + cx / 2 + WALL + 0.5, y + cy / 2 - 6.0, pz), (-1, 0, 0), cx
    tube = cyl(o, n, 8.0, PORT + 2 * WALL)
    bore = cyl(o, n, 10.0, PORT)
    shell = outer.cut(inner).cut(hole).fuse(tube).cut(bore)
    spk = box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z + WALL, z + WALL + SPK[2])
    net = (cx * cy * cz - SPK[0] * SPK[1] * SPK[2]) / 1000.0
    return [Part(key + "_voice_box", shell, "print_black_pla",
                 "speaker back box, sealed, %.1f cm3 net, 5.5 mm port" % net, "floor down, lid glued on"),
            Bought(key + "_voice_speaker", spk, BOUGHT_G["speaker"], "1 W 8 ohm micro speaker [measure]")]


def amp(key, at=(-80.0, -13.0, 24.0)):
    x, y, z = at
    b = box(x - AMP[0] / 2, x + AMP[0] / 2, y - AMP[1] / 2, y + AMP[1] / 2, z, z + AMP[2])
    return [Bought(key + "_voice_amp", b, BOUGHT_G["amp"], "Mini PAM8403 amplifier, on the 5 V rail [measure]")]


def fit(parts, key, cheek, spk_at, spk_along="x", cavity=CAVITY, amp_at=(-80.0, -13.0, 24.0)):
    """Add the voice to a concept's part list: cut the grille into <key>_head, append the parts."""
    pk, grille = pocket(key, cheek)
    for p in parts:
        if p.name == key + "_head":
            for g in grille:
                p.shape = p.shape.cut(g)
    return parts + pk + speaker(key, spk_at, spk_along, cavity) + amp(key, amp_at)


def is_voice(name):
    return "_voice_" in name
