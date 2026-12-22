"""Shape helpers for the round-two armour: faceted blocks, thin-walled shells made of several of
them, layered plates, panel lines and recessed bands, lenses and the raised name plates.

A block is a three-view solid (geo.three_view): a side outline (x, z), a plan outline (x, y) and a
front outline (y, z), each convex, intersected. Every chamfer is then a flat face that prints
clean, and a shell made of several blocks is their union minus the union of their insets.
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import geo  # noqa: E402
from geo import box, cyl, inset, three_view  # noqa: E402

GLYPHS = os.path.join(geo.ROOT, "..", "lazaro", "hardware", "cad", "marks")
T = 1.6                         # armour skin, mm (the brief's minimum wall)


def _dedupe(pts, tol=0.05):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > tol or abs(p[1] - out[-1][1]) > tol:
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= tol and abs(out[0][1] - out[-1][1]) <= tol:
        out.pop()
    changed = True
    while changed and len(out) > 3:                 # drop corners on a straight run (inset() needs turns)
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
            if abs(u[0] * v[1] - u[1] * v[0]) < 1e-3 * (abs(u[0]) + abs(u[1])) * (abs(v[0]) + abs(v[1])):
                out.pop(i)
                changed = True
                break
    return out


def safe_inset(poly, t, open_low=False, reach=6.0):
    """geo.inset, but an edge shorter than the wall (which would turn inside out) is dropped first."""
    poly = list(poly)
    for _ in range(len(poly)):
        out = inset(poly, t, open_low, reach)
        n = len(poly)
        bad = None
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            c, d = out[i], out[(i + 1) % n]
            if (b[0] - a[0]) * (d[0] - c[0]) + (b[1] - a[1]) * (d[1] - c[1]) <= 0:
                bad = i
                break
        if bad is None or n <= 3:
            return out
        poly.pop((bad + 1) % n)
    return out


class Block:
    def __init__(self, side, plan, front):
        self.side, self.plan, self.front = _dedupe(side), _dedupe(plan), _dedupe(front)

    def solid(self):
        return three_view(self.side, self.plan, self.front)

    def inner(self, t, down=True, reach=0.3):
        """The block moved in by t; with `down` its lowest side and front edges move out by
        `reach` instead, so the shell opens downwards."""
        if not down:
            return three_view(safe_inset(self.side, t), safe_inset(self.plan, t), safe_inset(self.front, t))
        return three_view(safe_inset(self.side, t, True, reach), safe_inset(self.plan, t),
                          safe_inset(self.front, t, True, reach))

    def mirror(self):
        """The same block on the other side of the centre line (y -> -y)."""
        return Block(self.side, [(x, -y) for x, y in reversed(self.plan)], [(-y, z) for y, z in reversed(self.front)])


def union(shapes):
    out = None
    for s in shapes:
        out = s if out is None else out.fuse(s)
    return out


def outer(blocks):
    return union([b.solid() for b in blocks])


def shell(blocks, t=T, down=True):
    """A thin-walled body made of several blocks, open at the bottom (or closed, down=False)."""
    return outer(blocks).cut(union([b.inner(t, down) for b in blocks])).clean()


def skin(blocks, depth):
    """The outermost `depth` of a body: what a panel line or a recessed band may cut into."""
    return outer(blocks).cut(union([b.inner(depth, True, 6.0) for b in blocks]))


def engrave(part, blocks, cutters, depth=0.6):
    """Cut panel lines or bands (`cutters`, any solids) `depth` deep into the outside only."""
    return part.cut(union(cutters).intersect(skin(blocks, depth))).clean()


def slot_x(x, w=0.8):
    """A cutter for a panel line across the body at x (a thin slab normal to x)."""
    return box(x - w / 2, x + w / 2, -200, 200, -200, 200)


def slot_y(y, w=0.8):
    return box(-400, 400, y - w / 2, y + w / 2, -200, 200)


def slot_z(z, w=0.8):
    return box(-400, 400, -200, 200, z - w / 2, z + w / 2)


def band(p0, p1, w, axis="z"):
    """A recessed band cutter: a slab w wide centred between p0 and p1 along `axis`."""
    lo, hi = min(p0, p1), max(p0, p1)
    c = (lo + hi) / 2
    if axis == "z":
        return box(-400, 400, -200, 200, c - w / 2, c + w / 2)
    if axis == "x":
        return box(c - w / 2, c + w / 2, -200, 200, -200, 200)
    return box(-400, 400, c - w / 2, c + w / 2, -200, 200)


def bolt_heads(points, normal, dia=3.6, h=0.8):
    """Small cylinders standing on a face: rivets and bolt heads, the industrial greebles."""
    return union([cyl(p, normal, h, dia) for p in points])


def lens(centre, normal, dia, depth=2.0):
    return cyl(centre, normal, depth, dia)


def ring(centre, normal, dia, width, depth):
    """A bezel: a ring of the given outside diameter and radial width."""
    o = cyl(centre, normal, depth, dia)
    return o.cut(cyl(centre, normal, depth, dia - 2 * width))


def _glyphs():
    if GLYPHS not in sys.path:
        sys.path.insert(0, GLYPHS)
    import glyphs
    return glyphs


def name_plate(rows, caps, centre, along, size, base=2.0, raised=0.6, chamfer=0.8, gap=2.6, tilt=0.0):
    """A flat plate (printed flat, white) with raised letters (the last 0.6 mm, orange after a
    filament swap). rows: lines of text; caps: cap height of each line, mm; centre: the plate's
    centre on the face it sits on (z up); along: "x" (reads along +x) or "y" (along -y, from the
    front), "-x" or "-y" (from behind); tilt: degrees about y (a plate on a slope). size: plate (length, width). Returns (plate, letters) in the robot frame."""
    g = _glyphs()
    L, W = size
    pl = cq.Workplane().box(L, W, base).edges("|Z").chamfer(2.0).faces(">Z").edges().chamfer(chamfer)
    plate = pl.val().translate((0, 0, base / 2))
    total = sum(caps) + gap * (len(caps) - 1)
    y = total / 2
    letters = None
    for s, cap in zip(rows, caps):
        sol, _, _ = g.solid(s, cap / 0.688, geo.FONT, base, base + raised)
        # glyphs.solid centres the bounding box; ask for the cap height through the em size
        y -= cap / 2
        sol = sol.translate((0, y, 0))
        y -= cap / 2 + gap
        letters = sol if letters is None else letters.fuse(sol)
    rot = {"x": 0, "y": 90, "-x": 180, "-y": -90}[along]
    plate = plate.rotate((0, 0, 0), (0, 0, 1), rot).rotate((0, 0, 0), (0, 1, 0), tilt).translate(centre)
    letters = letters.rotate((0, 0, 0), (0, 0, 1), rot).rotate((0, 0, 0), (0, 1, 0), tilt).translate(centre)
    return plate, letters


def text_size(s, cap):
    """Width and height, mm, of a line in Saira Expanded ExtraBold at the given cap height."""
    g = _glyphs()
    geom = g.outline(s, cap / 0.688, geo.FONT)
    a, b, c, d = geom.bounds
    return c - a, d - b
