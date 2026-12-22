"""Round two: the structural keel that replaces the Fusion `chassis`, and the deck that goes with it.

The keel is not modelled again from scratch. Every functional interface of today's tub (the four
627ZZ seats with their `press` fit, the post flange pockets and inserts, both motor cradles with
their cheeks, clamp posts and tray inserts, the chain reliefs, the deck-screw inserts, the hall
pads, the side walls the cranks run against, the rim the deck sits on, the drain and wire hole) is
carved out of hardware/cad/step/1-body/chassis.step as a "keep" zone and stays bit for bit; only
the outside of the ends changes:

* the rounded corners (R14) become 45 degree facets (8 mm legs), so the keel is an octagon in plan;
* the lower end edges get a 45 degree chamfer (9 mm), closed inside by a new 3 mm skin that stays
  more than 4 mm from the motor can;
* two windows in the floor under the motor cans (21 x 18 mm), where the floor carries nothing.

`keep_proof()` measures, zone by zone, the volume by which the keel differs from the chassis
inside the zone (it must be zero), so "the interfaces are unchanged" is a measured fact.
Frame: x forward, y left, z up, origin midway between the axles at axle height.
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import geo  # noqa: E402
from geo import box, cyl, three_view  # noqa: E402

STEP_DIR = os.path.join(geo.ROOT, "hardware", "cad", "step", "1-body")
L, W = 97.0, 35.0                 # outside half length and half width of the tub
Z_BOT, Z_RIM, Z_DECK = -21.0, 18.0, 21.0
FACET = 8.0                       # plan corner facet legs (the R14 fillet's 45 degree point is 7.9 in)
CHIN = 9.0                        # lower end chamfer legs
SKIN = 3.0


def load(name):
    return cq.importers.importStep(os.path.join(STEP_DIR, name + ".step")).val()


def _octagon(l, w, f):
    return [(-l, -w + f), (-l + f, -w), (l - f, -w), (l, -w + f), (l, w - f), (l - f, w), (-l + f, w), (-l, w - f)]


def old_outline(z0, z1):
    """The tub's own outside form (and the deck's): a 194 x 70 rectangle with R14 vertical corners."""
    return cq.Workplane().box(2 * L, 2 * W, z1 - z0).translate((0, 0, (z0 + z1) / 2)).edges("|Z").fillet(14.0).val()


def _outer(t=0.0):
    """The keel's new outside form, moved in by t (t = SKIN gives the inside of the new skin)."""
    side = [(-L, Z_BOT + CHIN), (-L + CHIN, Z_BOT), (L - CHIN, Z_BOT), (L, Z_BOT + CHIN), (L, Z_RIM), (-L, Z_RIM)]
    front = [(-W, Z_BOT), (W, Z_BOT), (W, Z_RIM), (-W, Z_RIM)]
    if t:
        side, front = geo.inset(side, t, open_high=True), geo.inset(front, t, open_high=True)
        return three_view(side, geo.inset(_octagon(L, W, FACET), t), front)
    return three_view(side, _octagon(L, W, FACET), front)


def keep_zones():
    """name -> solid: the neighbourhood of every interface the keel must reproduce exactly."""
    ax, bx = geo.AX, geo.AX + 38.0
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


def keel(zones=None):
    """The new structural keel: inside every keep zone exactly the chassis (copied, not remodelled),
    elsewhere the chassis trimmed to the faceted outside, plus the new skin under the chin."""
    c = load("chassis")
    zones = zones or keep_zones()
    kall = None
    for z in zones.values():
        kall = z if kall is None else kall.fuse(z)
    o = _outer()
    free = c.intersect(o).fuse(o.cut(old_outline(Z_BOT - 1, Z_RIM)))
    can = cyl((55.0, 0, 0), (1, 0, 0), 37.0, 2 * 11.3)               # TT can, 1 mm round it
    for sx in (1, -1):
        x0, x1 = sorted((sx * 87.0, sx * 97.1))
        patch = o.cut(_outer(SKIN)).intersect(box(x0, x1, -W, W, Z_BOT - 0.1, -6.0))
        free = free.fuse(patch.cut(can if sx > 0 else can.mirror("YZ")))
    for sx in (1, -1):                                               # floor windows under the motor cans
        x0, x1 = sorted((sx * 65.0, sx * 86.0))
        free = free.cut(cq.Workplane().box(x1 - x0, 18.0, 10).edges("|Z").fillet(3.0).val().translate(
            ((x0 + x1) / 2, 0, Z_BOT)))
    return free.cut(kall).fuse(c.intersect(kall)).clean()


# Windows through the deck where nothing is mounted: under the buck, the L298N and the ESP32
# (between their seats, clips and standoffs). 6.4 g less, and wires can pass.
WINDOWS = [(-61.0, -30.0, -5.5, 5.5), (-11.0, 15.0, -13.0, 13.0), (34.0, 73.0, -8.5, 8.5)]


def deck():
    """The Fusion deck with the keel's corner facets and three windows; nothing else changes."""
    d = load("deck")
    plan = cq.Workplane().polyline(_octagon(L, W, FACET)).close().extrude(Z_DECK - Z_RIM).translate((0, 0, Z_RIM)).val()
    d = d.fuse(plan.cut(old_outline(Z_RIM - 1, Z_DECK + 1)))
    for x0, x1, y0, y1 in WINDOWS:
        w = cq.Workplane().box(x1 - x0, y1 - y0, 10).edges("|Z").fillet(2.0).val().translate(
            ((x0 + x1) / 2, (y0 + y1) / 2, Z_RIM + 1.5))
        d = d.cut(w)
    return d.clean()


def added():
    """What the keel and the deck add outside today's parts, built directly (a boolean difference
    of two parts that share most faces is not reliable): the corner facets beyond the R14 corners
    and the new chin skins. The legs, chains and fixed parts are checked against these."""
    o = _outer()
    k = o.cut(old_outline(Z_BOT - 1, Z_RIM))
    can = cyl((55.0, 0, 0), (1, 0, 0), 37.0, 2 * 11.3)
    for sx in (1, -1):
        x0, x1 = sorted((sx * 87.0, sx * 97.1))
        patch = o.cut(_outer(SKIN)).intersect(box(x0, x1, -W, W, Z_BOT - 0.1, -6.0)).cut(load("chassis"))
        k = k.fuse(patch.cut(can if sx > 0 else can.mirror("YZ")))
    for z in keep_zones().values():
        k = k.cut(z)
    plan = cq.Workplane().polyline(_octagon(L, W, FACET)).close().extrude(Z_DECK - Z_RIM).translate((0, 0, Z_RIM)).val()
    return k.clean(), plan.cut(old_outline(Z_RIM - 1, Z_DECK + 1)).clean()


def keep_proof(new, old, zones):
    """Per zone: volume and surface area of the new part and of the old one inside the zone. Equal
    volume and equal area (to 0.01 mm3 and 0.01 mm2) means the zone was carried over unchanged:
    a moved face, a filled hole or a changed bore would change one of them."""
    out = {}
    for name, z in zones.items():
        a, b = new.intersect(z), old.intersect(z)
        out[name] = dict(old_mm3=round(b.Volume(), 2), new_mm3=round(a.Volume(), 2),
                         old_mm2=round(b.Area(), 2), new_mm2=round(a.Area(), 2),
                         same=abs(a.Volume() - b.Volume()) < 0.01 and abs(a.Area() - b.Area()) < 0.01)
    return out


def deck_zones():
    keep = old_outline(Z_RIM - 0.1, 31.0)
    for x0, x1, y0, y1 in WINDOWS:
        keep = keep.cut(box(x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5, Z_RIM - 1, 32.0))
    return {"deck inside the old outline, windows excepted (board seats, clips, standoffs, switch cut-out, "
            "screw holes, slots, chain reliefs)": keep}
