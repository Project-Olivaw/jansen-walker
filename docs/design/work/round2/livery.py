"""Livery and working detail for the round-two concepts: orange stripes and chevrons, stencilled
numbers and small hazard marks as printed inlays, hex grilles over what needs air, black caps over
the screwdriver holes, and the sleeved cable loop to the head.

An inlay is the outer 0.8 mm of an armour part inside a region, taken out of the part and printed
as its own piece in another colour (flat faces only, so each inlay prints flat), then pressed or
glued into its pocket. The part loses what the inlay weighs, so inlays cost no mass.
"""
import cadquery as cq

import armour as ar
import geo
from geo import Part, box, cyl

geo.SPOOLS.setdefault("sleeve", ("Bought: braided cable sleeve", 1000.0))
geo.RENDER.setdefault("sleeve", "#3b4046")
DEPTH = 0.8
AXIS = {"x": 0, "y": 1, "z": 2}


def layer(shape, n, d=DEPTH):
    """The outer d of a shape on the faces that look along n (a unit axis vector)."""
    return shape.cut(shape.translate(tuple(-d * v for v in n)))


def slab(n, at, half=3.0):
    """A thick slab across the axis of n, round the face at coordinate `at`: keeps an inlay on the
    face it is meant for and off the inner face of the opposite wall."""
    lo, hi = at - half, at + half
    return {0: box(lo, hi, -300, 300, -300, 300), 1: box(-300, 300, lo, hi, -300, 300),
            2: box(-300, 300, -300, 300, lo, hi)}[[i for i, v in enumerate(n) if v][0]]


def prism(pts, n):
    """A polygon drawn in the plane across n, as a prism along n: (x, z) for n along y, (x, y) for
    n along z, (y, z) for n along x."""
    i = [k for k, v in enumerate(n) if v][0]
    return {0: geo.front, 1: geo.side, 2: geo.plan}[i](pts)


def text_prism(s, cap, centre, n, along=1):
    """Stencilled letters as a prism along n, centred at `centre`, read from outside the face:
    a 0.7 mm bridge splits every letter down the middle, as a sprayed stencil does."""
    g = ar._glyphs()
    sol, _, _ = g.solid(s, cap / 0.688, geo.FONT, -150.0, 150.0)
    w, _ = ar.text_size(s, cap)
    for i, ch in enumerate(s):
        x0 = ar.text_size(s[:i], cap)[0] if i else 0.0
        x1 = ar.text_size(s[: i + 1], cap)[0]
        if ch.isalnum():
            u = -w / 2 + (x0 + x1) / 2
            sol = sol.cut(box(u - 0.35, u + 0.35, -cap, cap, -160, 160))
    i = [k for k, v in enumerate(n) if v][0]
    sgn = n[i]
    if i == 1:            # side face: text x along -x seen from +y, along +x seen from -y
        sol = sol.rotate((0, 0, 0), (1, 0, 0), 90)
        if sgn > 0:
            sol = sol.rotate((0, 0, 0), (0, 0, 1), 180)
    elif i == 0:          # front or back face
        sol = sol.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 90 if sgn > 0 else -90)
    elif along != 1:      # top face, read from the side
        sol = sol.rotate((0, 0, 0), (0, 0, 1), 90 * along)
    return sol.translate(centre)


def hazard(rect, n, pitch=3.2):
    """A hazard mark: a yellow rectangle with black bars at 45 degrees. rect: (u0, u1, v0, v1) in
    the face's plane coordinates (as `prism`). Returns (yellow, black) prisms."""
    u0, u1, v0, v1 = rect
    r = prism([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], n)
    bars, u = [], u0 - (v1 - v0)
    while u < u1:
        bars.append(prism([(u, v0), (u + pitch / 2, v0), (u + pitch / 2 + v1 - v0, v1), (u + v1 - v0, v1)], n))
        u += pitch
    black = ar.union(bars).intersect(r)
    return r.cut(black), black


def hex_grille(c, n, rows, cols, af=3.2, web=1.2):
    """Hexagonal holes (across flats af, webs `web`) through a wall, centred on c in the face's
    plane coordinates, as a cutter along n."""
    import math
    r = af / math.sqrt(3.0)
    pitch_u, pitch_v = af + web, (af + web) * math.sqrt(3.0) / 2
    cut = []
    for j in range(rows):
        for i in range(cols):
            u = c[0] + (i - (cols - 1) / 2) * pitch_u + (pitch_u / 2 if j % 2 else 0.0)
            v = c[1] + (j - (rows - 1) / 2) * pitch_v
            cut.append(prism([(u + r * math.sin(math.radians(a)), v + r * math.cos(math.radians(a)))
                              for a in range(0, 360, 60)], n))
    return ar.union(cut)


def caps(key, armour_parts, points):
    """Black caps that close the screwdriver holes over the deck screws: a 6.4 mm plug and an
    8.6 mm head with a hex socket recess, sitting on the roof (they read as the armour's bolts)."""
    out = []
    for x, y in points:
        top = None
        for s in armour_parts:
            hit = s.intersect(cyl((x, y, 0.0), (0, 0, 1), 150.0, 9.0).cut(cyl((x, y, 0.0), (0, 0, 1), 150.0, 7.0)))
            if hit.Volume() > 0.01:
                top = hit.BoundingBox().zmax
        if top is None:
            continue
        head = cyl((x, y, top), (0, 0, 1), 1.6, 8.6).cut(prism_hex((x, y), top + 0.8, 2.5))
        out.append(head.fuse(cyl((x, y, top - 3.0), (0, 0, 1), 3.0, 6.4)))
    return Part(key + "_caps", ar.union(out), "print_black_pla", "caps over the screwdriver holes (pull out)",
                "head down")


def prism_hex(c, z0, af):
    import math
    r = af / math.sqrt(3.0)
    pts = [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    return geo.plan(pts).intersect(box(-300, 300, -300, 300, z0, z0 + 5.0))


def cable(key, pts, dia=4.0):
    """The sleeved lead from the deck to the head (buzzer, sensors, a camera later), as a loop."""
    path = cq.Workplane().spline([cq.Vector(*p) for p in pts]).val()
    prof = cq.Wire.makeCircle(dia / 2, cq.Vector(*pts[0]), cq.Vector(*[b - a for a, b in zip(pts[0], pts[1])]))
    s = cq.Solid.sweep(prof, [], cq.Wire.assembleEdges([path]), isFrenet=True)

    class Sleeve(Part):
        def mass_g(self):
            return 1.0
    return Sleeve(key + "_cable", s, "sleeve", "sleeved lead to the head, 4 mm braid", "bought")


def apply(parts, key, items):
    """items: [(part name, spool, label, region solid, n, face coordinate)]: each region becomes an
    inlay of that spool taken out of the named part. Inlays of one spool and part are one piece."""
    by = {p.name: p for p in parts}
    out = {}
    for name, spool, label, region, n, at in items:
        p = by[name]
        lay = layer(p.shape, n).intersect(slab(n, at)).intersect(region)
        if lay.Volume() < 0.01:
            continue
        p.shape = p.shape.cut(lay)
        k = (key + "_" + label, spool)
        out[k] = lay if k not in out else out[k].fuse(lay)
    return parts + [Part(nm, s.clean(), sp, "inlay: " + nm.split("_", 1)[1].replace("_", " "),
                         "flat, face down (0.8 mm)") for (nm, sp), s in out.items()]
