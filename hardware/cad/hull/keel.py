"""The structural keel that replaces the Fusion `chassis`, and the deck that goes with it (round two's
docs/design/work/round2/hull.py, made the production part).

Neither is modelled again from scratch. Every functional interface of the tub (the four 627ZZ seats
with their lead-in, the post flange pockets and inserts, both motor cradles with their cheeks,
clamp posts and tray inserts, the chain reliefs, the deck-screw inserts, the hall pads, the side
walls the cranks run against, the rim the deck sits on, the drain and wire hole) is carved out of
hardware/cad/step/1-body/chassis.step as a keep zone and copied bit for bit. The seats there have the
diameter of hardware/params.toml ([bearings] axle_seat_mm; ../seats.py cuts them). Only the outside of
the ends changes:

* the R14 corners become 45 degree facets (8 mm legs), so the keel is an octagon in plan;
* the lower end edges get a 9 mm 45 degree chamfer, closed inside by a new 3 mm skin;
* two windows in the floor under the motor cans, where the floor carries nothing;
* stage B: two teardrop bosses inside the front end wall, each for an M3 insert pressed from
  outside, that carry the chin mount (and through it the head).

`keep_proof()` compares, zone by zone, the new part with the old one by volume and by area.
"""
import os

import cadquery as cq

import config as K
from geom import box, cyl, front, three_view, inset

FACET, CHIN, SKIN = 8.0, 9.0, 3.0
CHIN_BOSS = [(15.0, 6.0), (-15.0, 6.0)]     # (y, z) of the chin inserts in the front end wall
BOSS_D, INSERT_D, INSERT_DEPTH = 9.2, 4.0, 6.5


def load(name):
    return cq.importers.importStep(os.path.join(K.FUSION_STEP, name + ".step")).val()


def _octagon(l, w, f):
    return [(-l, -w + f), (-l + f, -w), (l - f, -w), (l, -w + f), (l, w - f), (l - f, w), (-l + f, w), (-l, w - f)]


def old_outline(z0, z1):
    """The tub's own outside form: a 194 x 70 rectangle with R14 vertical corners."""
    return cq.Workplane().box(2 * K.L, 2 * K.W, z1 - z0).translate((0, 0, (z0 + z1) / 2)).edges("|Z").fillet(14.0).val()


def _outer(t=0.0):
    L, W = K.L, K.W
    sd = [(-L, K.Z_BOT + CHIN), (-L + CHIN, K.Z_BOT), (L - CHIN, K.Z_BOT), (L, K.Z_BOT + CHIN), (L, K.Z_RIM), (-L, K.Z_RIM)]
    fr = [(-W, K.Z_BOT), (W, K.Z_BOT), (W, K.Z_RIM), (-W, K.Z_RIM)]
    if t:
        return three_view(inset(sd, t, open_high=True), inset(_octagon(L, W, FACET), t), inset(fr, t, open_high=True))
    return three_view(sd, _octagon(L, W, FACET), fr)


def keep_zones():
    """name -> solid: the neighbourhood of every interface the keel reproduces exactly."""
    ax, bx = K.AX, K.AX + 38.0
    z = (-21.6, 18.1)
    k = {}
    for sx, fr in ((1, "front"), (-1, "rear")):
        for sy, lr in ((1, "left"), (-1, "right")):
            y0, y1 = sorted((sy * 24.0, sy * 35.6))
            k["627ZZ seat, %s %s" % (fr, lr)] = box(sx * ax - 16, sx * ax + 16, y0, y1, z[0], 16.0)
            k["post flange and inserts, %s %s" % (fr, lr)] = box(sx * bx - 17.5, sx * bx + 17.5, y0, y1, z[0], 2.0)
            k["deck screw insert, %s %s" % (fr, lr)] = cyl((sx * 88.0, sy * 26.0, -3.0), (0, 0, 1), 21.1, 12.0)
            y0, y1 = sorted((sy * 31.0, sy * 35.6))
            k["side wall (crank face), %s %s" % (fr, lr)] = box(min(0, sx * 86.0), max(0, sx * 86.0), y0, y1, *z)
        x0, x1 = sorted((sx * 15.0, sx * 62.0))
        k["motor cradle, clamp posts, tray inserts, %s" % fr] = box(x0, x1, -26.0, 26.0, z[0], 12.0)
    for sy, lr in ((1, "left"), (-1, "right")):
        y0, y1 = sorted((sy * 14.0, sy * 28.0))
        k["chain relief, %s" % lr] = box(-51.0, 51.0, y0, y1, z[0], -16.0)
        y0, y1 = sorted((sy * 24.0, sy * 35.6))
        k["hall pad and wire slot, %s" % lr] = box(-20.0, -10.0, y0, y1, *z)
    k["drain and wire hole"] = cyl((0, 0, z[0]), (0, 0, 1), 5.0, 12.0)
    k["rim under the deck"] = old_outline(15.0, 18.1)
    return k


def _teardrop(y, z, r):
    """A boss section that prints without support on a floor-down part: a circle with a 45 degree
    point below it."""
    import math
    pts = [(y + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in range(-45, 226, 15)]
    pts.append((y, z - r * math.sqrt(2.0)))
    return front(pts)


def chin_bosses():
    """Bosses inside the front end wall (x 88 to 94) and the insert holes from outside (x 97)."""
    bosses, holes = [], []
    for y, z in CHIN_BOSS:
        bosses.append(_teardrop(y, z, BOSS_D / 2).intersect(box(88.0, 94.5, -40, 40, -40, 40)))
        holes.append(cyl((K.L + 0.1, y, z), (-1, 0, 0), INSERT_DEPTH + 0.1, INSERT_D))
    return bosses, holes


def _new_material():
    """What the keel adds outside the tub: corner facets, the chin skins, the chin bosses."""
    o = _outer()
    can = cyl((55.0, 0, 0), (1, 0, 0), 37.0, 2 * 11.3)               # TT can, 1 mm round it
    out = []
    for sx in (1, -1):
        x0, x1 = sorted((sx * 87.0, sx * 97.1))
        patch = o.cut(_outer(SKIN)).intersect(box(x0, x1, -K.W, K.W, K.Z_BOT - 0.1, -6.0))
        out.append(patch.cut(can if sx > 0 else can.mirror("YZ")))
    return o, out


def keel(zones=None):
    """Inside every keep zone exactly the chassis; elsewhere the chassis trimmed to the faceted
    outside, plus the new skins, the floor windows and the chin bosses."""
    c = load("chassis")
    zones = zones or keep_zones()
    kall = None
    for z in zones.values():
        kall = z if kall is None else kall.fuse(z)
    o, patches = _new_material()
    free = c.intersect(o).fuse(o.cut(old_outline(K.Z_BOT - 1, K.Z_RIM)))
    for p in patches:
        free = free.fuse(p)
    for sx in (1, -1):                                               # floor windows under the motor cans
        x0, x1 = sorted((sx * 65.0, sx * 86.0))
        free = free.cut(cq.Workplane().box(x1 - x0, 18.0, 10).edges("|Z").fillet(3.0).val().translate(
            ((x0 + x1) / 2, 0, K.Z_BOT)))
    bosses, holes = chin_bosses()
    for b in bosses:
        free = free.fuse(b)
    for h in holes:
        free = free.cut(h)
    return free.cut(kall).fuse(c.intersect(kall)).clean()


# Windows through the deck where nothing is mounted: under the buck, the L298N and the ESP32.
WINDOWS = [(-61.0, -30.0, -5.5, 5.5), (-11.0, 15.0, -13.0, 13.0), (34.0, 73.0, -8.5, 8.5)]


def _deck_rim():
    plan = cq.Workplane().polyline(_octagon(K.L, K.W, FACET)).close().extrude(K.Z_DECK - K.Z_RIM)
    return plan.translate((0, 0, K.Z_RIM)).val()


def deck():
    """The Fusion deck with the keel's corner facets and three windows; nothing else changes."""
    d = load("deck")
    d = d.fuse(_deck_rim().cut(old_outline(K.Z_RIM - 1, K.Z_DECK + 1)))
    for x0, x1, y0, y1 in WINDOWS:
        w = cq.Workplane().box(x1 - x0, y1 - y0, 10).edges("|Z").fillet(2.0).val().translate(
            ((x0 + x1) / 2, (y0 + y1) / 2, K.Z_RIM + 1.5))
        d = d.cut(w)
    return d.clean()


def added():
    """The material the keel and the deck add outside today's parts, built directly (a boolean
    difference of two parts that share most faces is not reliable). The legs, chains and fixed parts
    are checked against these."""
    o, patches = _new_material()
    chassis = load("chassis")
    k = o.cut(old_outline(K.Z_BOT - 1, K.Z_RIM))
    for p in patches:
        k = k.fuse(p.cut(chassis))
    bosses, holes = chin_bosses()
    for b in bosses:
        k = k.fuse(b.cut(chassis))
    for z in keep_zones().values():
        k = k.cut(z)
    return k.clean(), _deck_rim().cut(old_outline(K.Z_RIM - 1, K.Z_DECK + 1)).clean()


def keep_proof(new, old, zones):
    """Per zone: volume and area of the new part and of the old one inside the zone. Equal to
    0.01 mm3 and 0.01 mm2 means the zone was carried over unchanged."""
    out = {}
    for name, z in zones.items():
        a, b = new.intersect(z), old.intersect(z)
        out[name] = dict(old_mm3=round(b.Volume(), 2), new_mm3=round(a.Volume(), 2),
                         old_mm2=round(b.Area(), 2), new_mm2=round(a.Area(), 2),
                         same=abs(a.Volume() - b.Volume()) < 0.01 and abs(a.Area() - b.Area()) < 0.01)
    return out


def deck_zones():
    keep = old_outline(K.Z_RIM - 0.1, 31.0)
    for x0, x1, y0, y1 in WINDOWS:
        keep = keep.cut(box(x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5, K.Z_RIM - 1, 32.0))
    return {"deck inside the old outline, windows excepted (board seats, clips, standoffs, switch cut-out, "
            "screw holes, slots, chain reliefs)": keep}
