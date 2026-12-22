"""Shape helpers for the hull (CadQuery), carried over from the round-two concept code
(docs/design/work/geo.py and round2/armour.py) so the production package stands on its own.

A block is a three-view solid: a side outline (x, z), a plan outline (x, y) and a front outline
(y, z), each convex, extruded right through and intersected. Every chamfer is then a flat face, and
a shell made of several blocks is their union minus the union of their insets.
"""
import math

import cadquery as cq


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val()


def cyl(p0, axis, length, dia):
    return cq.Solid.makeCylinder(dia / 2, length, cq.Vector(*p0), cq.Vector(*axis))


def _extrude(pts, plane, length):
    return cq.Workplane(plane).polyline(pts).close().extrude(length).val()


def side(pts, half=400.0):
    """A side outline (x, z), extruded right through along y."""
    return _extrude(pts, cq.Plane((0, half, 0), (1, 0, 0), (0, -1, 0)), 2 * half)


def plan(pts, half=400.0):
    """A plan outline (x, y), extruded right through along z."""
    return _extrude(pts, cq.Plane((0, 0, -half), (1, 0, 0), (0, 0, 1)), 2 * half)


def front(pts, half=400.0):
    """A front outline (y, z), extruded right through along x."""
    return _extrude(pts, cq.Plane((-half, 0, 0), (0, 1, 0), (1, 0, 0)), 2 * half)


def three_view(s, p, f):
    return side(s).intersect(plan(p)).intersect(front(f))


def union(shapes):
    out = None
    for s in shapes:
        if s is None:
            continue
        out = s if out is None else out.fuse(s)
    return out


def sorted_ccw(pts):
    """Convex hull of the points, anticlockwise."""
    p = sorted(set((round(x, 4), round(y, 4)) for x, y in pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 1e-9:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 1e-9:
            hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]


def inset(poly, t, open_low=False, reach=6.0, open_high=False):
    """A convex outline moved inwards by t on every edge; with open_low (open_high) the edge along
    the lowest (highest) second coordinate moves outwards by `reach` instead, so a hollow opens."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    low = min(q[1] for q in poly) if open_low else max(q[1] for q in poly)
    opened = open_low or open_high
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        nx, ny = -sgn * dy / ln, sgn * dx / ln
        d = -reach if (opened and abs(y0 - low) < 1e-6 and abs(y1 - low) < 1e-6) else t
        lines.append(((x0 + nx * d, y0 + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p0, d0), (p1, d1) = lines[i - 1], lines[i]
        den = d0[0] * d1[1] - d0[1] * d1[0]
        k = ((p1[0] - p0[0]) * d1[1] - (p1[1] - p0[1]) * d1[0]) / den
        out.append((p0[0] + k * d0[0], p0[1] + k * d0[1]))
    return out


def _dedupe(pts, tol=0.05):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > tol or abs(p[1] - out[-1][1]) > tol:
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= tol and abs(out[0][1] - out[-1][1]) <= tol:
        out.pop()
    changed = True
    while changed and len(out) > 3:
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
    """inset(), but an edge shorter than the wall (which would turn inside out) is dropped first."""
    poly = list(poly)
    out = poly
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
    def __init__(self, side_, plan_, front_):
        self.side, self.plan, self.front = _dedupe(side_), _dedupe(plan_), _dedupe(front_)

    def solid(self):
        return three_view(self.side, self.plan, self.front)

    def inner(self, t, down=True, reach=0.3):
        if not down:
            return three_view(safe_inset(self.side, t), safe_inset(self.plan, t), safe_inset(self.front, t))
        return three_view(safe_inset(self.side, t, True, reach), safe_inset(self.plan, t),
                          safe_inset(self.front, t, True, reach))

    def mirror(self):
        return Block(self.side, [(x, -y) for x, y in reversed(self.plan)], [(-y, z) for y, z in reversed(self.front)])


def outer(blocks):
    return union([b.solid() for b in blocks])


def shell(blocks, t, down=True):
    """A thin-walled body made of several blocks, open at the bottom (or closed, down=False)."""
    return outer(blocks).cut(union([b.inner(t, down) for b in blocks])).clean()


def skin(blocks, depth):
    """The outermost `depth` of a body: what a panel line or a pocket may cut into."""
    return outer(blocks).cut(union([b.inner(depth, True, 6.0) for b in blocks]))


def engrave(part, blocks, cutters, depth):
    return part.cut(union(cutters).intersect(skin(blocks, depth))).clean()


def slot_x(x, w=0.8):
    return box(x - w / 2, x + w / 2, -200, 200, -200, 200)


def slot_y(y, w=0.8):
    return box(-400, 400, y - w / 2, y + w / 2, -200, 200)


def prism(pts, n):
    """A polygon in the plane across axis n, as a prism along n: (x, z) for n along y, (x, y) for
    n along z, (y, z) for n along x."""
    i = [k for k, v in enumerate(n) if v][0]
    return {0: front, 1: side, 2: plan}[i](pts)


def hex_grille(c, n, rows, cols, af=3.2, web=1.2):
    """Hexagonal holes (across flats af, webs `web`) centred on c in the face's plane coordinates,
    as a cutter along n. The hexagons stand on a vertex along the second coordinate."""
    r = af / math.sqrt(3.0)
    pu, pv = af + web, (af + web) * math.sqrt(3.0) / 2
    cut = []
    for j in range(rows):
        for i in range(cols):
            u = c[0] + (i - (cols - 1) / 2) * pu + (pu / 2 if j % 2 else 0.0)
            v = c[1] + (j - (rows - 1) / 2) * pv
            cut.append(prism([(u + r * math.sin(math.radians(a)), v + r * math.cos(math.radians(a)))
                              for a in range(0, 360, 60)], n))
    return union(cut)


def rotated(shape, rot):
    """Apply a list of (axis, degrees) rotations about the origin."""
    for axis, deg in rot:
        shape = shape.rotate(cq.Vector(0, 0, 0), cq.Vector(*axis), deg)
    return shape
