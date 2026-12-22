"""Livery and working detail: the raised name and model plates, the inlays (orange chevrons and
pinstripes, the stencilled 01, the hazard mark) and the caps over the screwdriver holes.

An inlay is the outer 0.6 mm of a hull piece inside a region, taken out of the piece as a pocket
and printed flat as its own piece in another colour, 0.1 mm smaller on every side (0.2 mm
clearance), then pressed or glued in. Inlays sit on flat faces only. The plates are printed flat in
white with the letters raised 0.6 mm, swapped to orange at the plate's top layer; each sits in a
0.4 mm groove that locates it (a pocket would need bridging on the bed face).
"""
import math

import cadquery as cq
from shapely.geometry import Polygon
from shapely.ops import unary_union

import config as K
import glyphs
from geom import box, cyl, plan, side, union

DEPTH, CLEAR = 0.6, 0.1
PLATE_T, RAISE, POCKET = 1.6, 0.6, 0.4


def _poly_prism(poly, axis):
    """A shapely polygon (or multipolygon) as a prism right through along an axis: (x, y) along z,
    (x, z) along y."""
    out = []
    for p in (poly.geoms if hasattr(poly, "geoms") else [poly]):
        f = cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(a, b, 0) for a, b in list(p.exterior.coords)[:-1]], close=True),
                                  [cq.Wire.makePolygon([cq.Vector(a, b, 0) for a, b in list(i.coords)[:-1]], close=True)
                                   for i in p.interiors])
        s = cq.Solid.extrudeLinear(f, cq.Vector(0, 0, 800)).translate((0, 0, -400))
        if axis == "y":
            s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90)       # (x, y) plane -> (x, z) plane
        out.append(s)
    return union(out)


def layer(part, n, depth=DEPTH):
    """The outer `depth` of a part on the faces that look along n (any unit vector)."""
    return part.cut(part.translate(cq.Vector(*[-depth * v for v in n])))


def inlay(part, poly, axis, n, near):
    """Cut the pocket into `part`; return (part, inlay piece)."""
    lay = layer(part, n).intersect(near)
    pocket = lay.intersect(_poly_prism(poly, axis))
    piece = lay.intersect(_poly_prism(poly.buffer(-CLEAR, join_style=2), axis))
    keep = [q for q in piece.Solids() if q.Volume() > 0.3]           # no slivers where a region is clipped
    return part.cut(pocket).clean(), union(keep).clean()


def roof_normal():
    a = math.atan(K.SLOPE)
    return (math.sin(a), 0.0, math.cos(a))


def near_front_roof():
    return side([(-300, K.z_top(-300) - 2.5), (300, K.z_top(300) - 2.5), (300, 200), (-300, 200)])


def near_z(z):
    return box(-300, 300, -300, 300, z - 2.5, z + 1.0)


def near_y(sy):
    return box(-300, 300, *sorted((sy * (K.YO - 2.5), sy * (K.YO + 1.0))), -300, 300)


def chevrons(tips=(99.0, 92.0), run=10.0, half=18.0, stroke=4.0):
    """Two orange chevrons pointing forward on the nose (plan), ahead of the name plate."""
    out = []
    for t in tips:
        out.append(Polygon([(t, 0), (t - run, -half), (t - run - stroke, -half), (t - stroke, 0),
                            (t - run - stroke, half), (t - run, half)]))
    return unary_union(out)


def pinstripe(x0, x1):
    from masses import PIN
    return Polygon([(x0, PIN[0]), (x1, PIN[0]), (x1, PIN[1]), (x0, PIN[1])])          # (x, z)


def stencil(text, cap, centre, rot):
    """Stencilled letters as a plan polygon: a 0.8 mm bridge splits every letter with a counter
    down its middle, as a sprayed stencil does."""
    from shapely import affinity
    g = glyphs.outline(text, cap / 0.688, K.FONT)
    a, b, c, d = g.bounds
    g = affinity.translate(g, -(a + c) / 2, -(b + d) / 2)
    parts = list(g.geoms) if hasattr(g, "geoms") else [g]
    bridges = [Polygon([(p.centroid.x - 0.4, -cap), (p.centroid.x + 0.4, -cap), (p.centroid.x + 0.4, cap),
                        (p.centroid.x - 0.4, cap)]) for p in parts if len(p.interiors)]
    g = g.difference(unary_union(bridges))
    g = affinity.rotate(g, rot, origin=(0, 0))
    return affinity.translate(g, *centre)


def hazard(x0, x1, z0, z1, pitch=3.2):
    """A yellow rectangle with black bars at 45 degrees, in (x, z). Returns (yellow, black)."""
    r = Polygon([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    bars, u = [], x0 - (z1 - z0)
    while u < x1:
        bars.append(Polygon([(u, z0), (u + pitch / 2, z0), (u + pitch / 2 + z1 - z0, z1), (u + z1 - z0, z1)]))
        u += pitch
    blk = unary_union(bars).intersection(r)
    return r.difference(blk), blk


def plate(rows, caps, gap=2.4, margin=(4.5, 4.0)):
    """A flat plate with raised letters, built flat at the origin (print orientation): base 0 to
    PLATE_T, letters PLATE_T to PLATE_T + RAISE. Returns (plate, letters, size, outlines)."""
    sizes = [glyphs.outline(r, c / 0.688, K.FONT).bounds for r, c in zip(rows, caps)]
    w = max(b[2] - b[0] for b in sizes)
    total = sum(caps) + gap * (len(caps) - 1)
    L, W = w + 2 * margin[0], total + 2 * margin[1]
    p = cq.Workplane().box(L, W, PLATE_T).edges("|Z").chamfer(2.0).faces(">Z").edges().chamfer(0.5).val()
    p = p.translate((0, 0, PLATE_T / 2))
    letters, outlines, y = [], [], total / 2
    for r, c in zip(rows, caps):
        y -= c / 2
        sol, _, _ = glyphs.solid(r, c / 0.688, K.FONT, PLATE_T - 0.01, PLATE_T + RAISE)
        letters.append(sol.translate((0, y, 0)))
        outlines.append(glyphs.outline(r, c / 0.688, K.FONT))
        y -= c / 2 + gap
    return p, union(letters), (L, W), outlines


def place(shape, rot_z, tilt, at):
    """From the plate's own frame to the robot: turn about z, tilt about y, move."""
    s = shape.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), rot_z)
    s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), tilt)
    return s.translate(cq.Vector(*at))


def plate_groove(size, rot_z, tilt, at, w=0.6):
    """A 0.6 mm groove, 0.4 mm deep, round where a plate is glued on: it locates the plate by eye
    and, unlike a pocket, prints on the bed face without bridging."""
    L, W = size
    o = cq.Workplane().box(L + 0.6 + 2 * w, W + 0.6 + 2 * w, 2 * POCKET).edges("|Z").chamfer(2.0 + w).val()
    i = cq.Workplane().box(L + 0.6, W + 0.6, 4 * POCKET).edges("|Z").chamfer(2.0).val()
    return place(o.cut(i), rot_z, tilt, at)


def caps(points):
    """Black caps over the screwdriver holes: a 6.3 mm plug (the holes are 6.6) and an 8.6 mm head
    with a hex recess. points: (x, y, z, tilt about y in degrees), z on the roof."""
    out = []
    r = 2.5 / math.sqrt(3.0)
    for x, y, z, tilt in points:
        hexa = plan([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 60)])
        head = cyl((0, 0, 0), (0, 0, 1), 1.6, 8.6).cut(hexa.intersect(box(-9, 9, -9, 9, 0.8, 2)))
        head = head.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), tilt)          # on the roof; the plug stays upright
        c = head.fuse(cyl((0, 0, -3.0), (0, 0, 1), 3.2, 6.3))
        out.append(c.translate(cq.Vector(x, y, z)))
    return union(out)


def cap_print():
    """The four caps in a row, head down, for the print."""
    return union([caps([(0, 0, 0, 0)]).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate((12.0 * i, 0, 0))
                  for i in range(4)])


def _residue(outline, r):
    """Length of the longest piece an opening of radius r removes from the outline (a lost stroke is
    long; the corners an opening rounds off are short)."""
    back = outline.buffer(-r, join_style=2).buffer(r + 0.02, join_style=1)
    rest = outline.difference(back)
    if rest.is_empty:
        return 0.0
    out = 0.0
    for p in (rest.geoms if hasattr(rest, "geoms") else [rest]):
        if p.area < 1e-4:
            continue
        xs, ys = p.minimum_rotated_rectangle.exterior.coords.xy
        out = max(out, max(math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(4)))
    return out


def stroke_width(outline):
    """Thinnest stroke of a lettering outline, mm: twice the largest radius whose opening removes no
    piece longer than 1 mm (so it rounds corners but takes away no stroke)."""
    lo, hi = 0.0, 3.0
    for _ in range(16):
        r = (lo + hi) / 2
        if _residue(outline, r) < 1.0:
            lo = r
        else:
            hi = r
    return 2 * lo
