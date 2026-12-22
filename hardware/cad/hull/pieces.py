"""Every piece of the Vanguard hull, in the robot frame, with its spool, role and print orientation.

`build()` returns the list. Optional pieces (the speaker box of the droid voice) carry
optional=True; bought parts that only the checks and pictures need carry bought=True and a mass.
"""
import math

import cadquery as cq

import config as K
import head as hd
import keel
import livery as lv
import masses
import spine as sp
import voice as vc
from geom import box, outer, rotated

ROOF_DOWN = [((1, 0, 0), 180)]
A_FRONT = math.degrees(math.atan(K.SLOPE))
FRONT_ROOF_DOWN = [((0, 1, 0), -A_FRONT), ((1, 0, 0), 180)]


class Piece:
    def __init__(self, name, shape, spool, role, orient, rot=(), qty=1, optional=False, bought=False, grams=None,
                 fill=None, swap=None, group="hull", print_shape=None, render=None, option=None):
        self.name, self.shape, self.spool, self.role, self.orient = name, shape, spool, role, orient
        self.rot, self.qty, self.optional, self.bought, self.grams = list(rot), qty, optional, bought, grams
        self.fill, self.swap, self.group = fill, swap, group
        self.print_shape = print_shape          # a print layout of its own (the caps in a row, a plate flat)
        self.render = render or [(shape, spool)]
        # None: always fitted; optional: "buzzer", "box" (the printed speaker box), "full" (speaker and
        # amplifier, in the box), "eye" (the display); "blank": fitted only without the display
        self.option = option if option else ("full" if optional else None)

    def mass_g(self):
        """Printed mass by the estimate used since round one: walls of 1.6 mm print solid, the rest
        at 40 % infill (hardware/cad/CAD_REPORT.md: four walls, 40 %)."""
        if self.bought:
            return self.grams
        v, a = self.shape.Volume(), self.shape.Area()
        solid = min(v, a * 0.8)
        fill = 0.4 if self.fill is None else self.fill
        return K.SPOOLS[self.spool][1] / 1000.0 * (solid + fill * (v - solid))

    def printed(self):
        """The piece in print orientation, on the bed (z from 0), centred on x and y."""
        s = self.print_shape if self.print_shape is not None else rotated(self.shape, self.rot)
        bb = s.BoundingBox()
        return s.translate(cq.Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def battery_spacer(t):
    """A plate against the tray's front wall (inside at x 54): it holds the pack t - 1 mm further
    back than today (the pack has 1 mm of play at each end; the tray's rear lip stops it at 2)."""
    return box(54.0 - t, 54.0, -15.0, 15.0, -46.6, -25.0)


def build(spacer_t=2.0):
    p = []
    add = lambda *a, **k: p.append(Piece(*a, **k))  # noqa: E731
    add("hull_keel", keel.keel(), "black", "structure: replaces the Fusion chassis (keep zones copied); chin inserts",
        "as the chassis: floor down", [], group="keel")
    add("hull_deck", keel.deck(), "black", "structure: the Fusion deck with faceted corners and three windows",
        "as the deck: underside down", [], group="keel")
    front, fb = masses.front()
    rear, rb = masses.rear()
    vb, vh = vc.bosses(K.TOP_DECK - K.SKIN)
    bg, bs = vc.buzzer_mount()
    rear = rear.fuse(vb.fuse(bg).intersect(outer(rb))).cut(vh).cut(bs).clean()
    spine = sp.spine()
    hd_shape = hd.head()
    bezel, blank, status = hd.face()

    # ---- the plates, in their pockets ----
    name_p, name_l, name_sz, _ = lv.plate([K.NAME], [K.NAME_CAP])
    model_p, model_l, model_sz, _ = lv.plate(list(K.MODEL_ROWS), [K.MODEL_CAP] * len(K.MODEL_ROWS))
    n_at = (K.TAIL_X + 7.0, 0.0, K.TOP_DECK - 7.0)          # the middle of the tail's 45 degree face
    m_at = (-69.0, -18.0, K.TOP_DECK)
    # the name plate on the tail's 45 degree face has no groove: one there would overhang in the print
    rear = rear.cut(lv.plate_groove(model_sz, -90.0, 0.0, m_at))

    # ---- inlays ----
    inl = {}

    def take(host, key, poly, axis, n, near):
        nonlocal front, rear, spine
        part = {"front": front, "rear": rear, "spine": spine}[host]
        part, piece = lv.inlay(part, poly, axis, n, near)
        if host == "front":
            front = part
        elif host == "rear":
            rear = part
        else:
            spine = part
        inl[key] = piece if key not in inl else inl[key].fuse(piece)

    take("front", "chevrons", lv.chevrons(), "z", lv.roof_normal(), lv.near_front_roof())
    for sy, lr in ((1, "L"), (-1, "R")):
        n = (0, sy, 0)
        take("front", "pin_" + lr, lv.pinstripe(K.FRONT_IN + 1.0, 71.0), "y", n, lv.near_y(sy))
        take("spine", "pin_" + lr, lv.pinstripe(sp.FLANK_X[0] + 1.0, sp.FLANK_X[1] - 1.0), "y", n, lv.near_y(sy))
        take("rear", "pin_" + lr, lv.pinstripe(-98.0, K.REAR_IN - 1.0), "y", n, lv.near_y(sy))
    take("rear", "number", lv.stencil("01", 8.0, (-56.0, 26.0), 180.0), "z", (0, 0, 1), lv.near_z(K.TOP_DECK))
    yel, blk = lv.hazard(-98.0, -82.0, 40.2, 45.6)
    take("rear", "hazard", yel, "y", (0, -1, 0), lv.near_y(-1))
    take("rear", "hazard_bars", blk, "y", (0, -1, 0), lv.near_y(-1))

    add("hull_front", front, "white", "armour: the front mass, on the two front deck screws; holds the spine's front end",
        "roof down (the sloped roof on the bed), no supports", FRONT_ROOF_DOWN)
    add("hull_rear", rear, "white", "armour: the rear mass, on the two rear deck screws; switch port, mast socket, "
        "buzzer guides and grille, speaker bosses", "roof down, no supports", ROOF_DOWN)
    add("hull_spine", spine, "black_pla", "the exposed middle: beam, grille hatch over the L298N, ribs, rams, flanks",
        "top down (the top plane on the bed), no supports; the flank edges bridge 19 mm", sp.print_rot())
    add("hull_head", hd_shape, "white", "droid head, on the chin; eye window and standoffs for the 0.96 inch display, three cheek vents",
        "face down, no supports", [((0, 1, 0), 90)])
    add("hull_chin", hd.chin(), "black", "chin bracket: keel front face to the head", "plate down (its back on the bed)",
        [((0, 1, 0), -90)])
    add("hull_bezel", bezel, "black_pla", "eye bezel hood, glued round the eye window", "back face down",
        [((0, 1, 0), -90)])
    add("hull_eye_blank", blank, "ice", "blank lens with a ring and a pupil, glued into the eye window when no "
        "display is fitted", "flange down (the ring and pupil face up)", [((0, 1, 0), -90)], option="blank")
    add("hull_status", status, "yellow", "status window, glued in", "flat", [((0, 1, 0), -90)])
    add("hull_mast", hd.mast(), "black_pla", "sensor mast, plugs into the rear mass", "lying on a flat",
        [((1, 0, 0), 90)])
    pin = "flat, back down; at %.1f mm pause and swap to orange for the letters" % lv.PLATE_T
    for key, (pl, le, rz, tilt, at, text) in {
            "name": (name_p, name_l, -90.0, -45.0, n_at, K.NAME),
            "model": (model_p, model_l, -90.0, 0.0, m_at, " / ".join(K.MODEL_ROWS))}.items():
        add("hull_%s_plate" % key, lv.place(pl.fuse(le), rz, tilt, at), "white",
            "%s plate, letters raised 0.6 mm in orange (glued on)" % text, pin,
            print_shape=pl.fuse(le), swap=("orange", lv.PLATE_T),
            render=[(lv.place(pl, rz, tilt, at), "white"), (lv.place(le, rz, tilt, at), "orange")])
    rot_in = {"chevrons": [((0, 1, 0), -A_FRONT), ((1, 0, 0), 180)], "pin_L": [((1, 0, 0), -90)],
              "pin_R": [((1, 0, 0), 90)], "number": ROOF_DOWN, "hazard": [((1, 0, 0), 90)], "hazard_bars": [((1, 0, 0), 90)]}
    spool = {"chevrons": "orange", "pin_L": "orange", "pin_R": "orange", "number": "black_pla", "hazard": "yellow",
             "hazard_bars": "black_pla"}
    role = {"chevrons": "inlay: two chevrons on the nose", "pin_L": "inlay: pinstripe, left side (front, middle, rear)",
            "pin_R": "inlay: pinstripe, right side", "number": "inlay: stencilled 01 on the rear deck",
            "hazard": "inlay: hazard mark, right rear (yellow)", "hazard_bars": "inlay: hazard mark bars (black)"}
    for k, s in inl.items():
        add("hull_inlay_" + k, s, spool[k], role[k], "flat, outer face down (0.6 mm)", rot_in[k], group="inlay")
    caps = [(88.0, s * 26.0, K.z_top(88.0), A_FRONT) for s in (1, -1)] + [(-88.0, s * 26.0, K.TOP_DECK, 0.0)
                                                                         for s in (1, -1)]
    add("hull_caps", lv.caps(caps), "black_pla", "four caps over the screwdriver holes (pull out)",
        "head down, in a row", print_shape=lv.cap_print())
    add("hull_battery_spacer", battery_spacer(spacer_t), "black", "battery spacer at the tray's front wall: "
        "%.1f mm, sets the pack %.1f mm back" % (spacer_t, spacer_t - 1.0), "flat", [((0, 1, 0), 90)])
    # ---- optional voice ----
    add("hull_voice_box", vc.speaker_box(), "black_pla", "optional: speaker back box (sealed, glue the lid on)",
        "floor down", [], optional=True, option="box", group="voice")
    add("hull_voice_lid", vc.lid(), "black_pla", "optional: speaker box lid with the port, two tabs to the rear mass",
        "port tube up", ROOF_DOWN, optional=True, option="box", group="voice")
    # ---- bought parts the checks and pictures need ----
    add("buy_oled", hd.oled(), "black", "0.96 inch SSD1306 module, 128 x 64 (olivaw-eyes) [measure]", "bought",
        bought=True, grams=K.BOUGHT_G["oled"], optional=True, option="eye", group="eye", render=hd.oled_render())
    add("buy_buzzer", vc.buzzer(), "black", "KY-006 passive buzzer [measure]", "bought", bought=True,
        grams=K.BOUGHT_G["buzzer"], optional=True, option="buzzer", group="voice")
    add("buy_speaker", vc.speaker(), "black", "1 W 8 ohm micro speaker [measure]", "bought", bought=True,
        grams=K.BOUGHT_G["speaker"], optional=True, option="full", group="voice")
    add("buy_amp", vc.amp(), "black", "Mini PAM8403 [measure]", "bought", bought=True, grams=K.BOUGHT_G["amp"],
        optional=True, option="full", group="voice")
    add("buy_cable", hd.cable(), "black", "4 mm braided sleeve, deck to head", "bought", bought=True, grams=1.0)
    return p


def option_class(piece):
    """None for the base hull, else 'buzzer', 'box', 'full', 'eye' or 'blank' (see Piece.option)."""
    return piece.option
