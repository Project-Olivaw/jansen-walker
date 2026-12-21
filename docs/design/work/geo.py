"""Shared geometry for the shell concepts (CadQuery). Robot frame as everywhere in this repository:
x forward, y left, z up, origin midway between the axles at axle height.

Everything the concepts must clear or bolt to is read from hardware/params.toml, or copied from
docs/manual/tools/hardware.py (screw and board positions) where params.toml has no key for it.
"""
import os
import tomllib

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
P = tomllib.load(open(os.path.join(ROOT, "hardware", "params.toml"), "rb"))
FONT = os.path.join(ROOT, "docs", "manual", "latex", "fonts", "SairaExpanded-ExtraBold.ttf")

C = P["chassis"]
AX = C["axle_spacing_mm"] / 2                                   # 32
HALF_LEN = AX + C["front_overhang_mm"] + C["wall_mm"]           # 97: outer end of the tub
WALL_Y = C["inner_width_mm"] / 2 + C["wall_mm"]                 # 35: outer face of a side wall
DECK_TOP = C["inner_depth_mm"] - C["axle_above_floor_mm"] + 3.0  # 21: tub rim 18 + 3 mm deck
TUB_BOTTOM = -C["axle_above_floor_mm"] - C["floor_mm"]          # -21
# docs/manual/tools/hardware.py, body_hardware(): deck screws and tray screws
DECK_SCREWS = [(sx * 88.0, sy * 26.0) for sx in (1, -1) for sy in (1, -1)]
TRAY_SCREWS = [(sx * 58.0, sy * 20.0) for sx in (1, -1) for sy in (1, -1)]
SWITCH = dict(x=-76.0, y=19.0, along_x=15.0, along_y=21.0)      # rocker bezel, [measure]
# What the legs sweep through a full crank turn (docs/design/work/pose.py, 120 poses):
LEG_TOP_Z = 39.8          # highest leg point anywhere; at |x| < 40 the legs stay below z 23
LEG_MIN_Y_FRONT = 42.0    # nearest leg point to the centre line ahead of x = 90, above z = -40

PLA, PETG, TPU = 1.24, 1.27, 1.21      # g/cm3, as hardware/cad/CAD_REPORT.md
SPOOLS = {
    "print_white": ("White ELEGOO PLA+ (shells)", PLA),
    "print_white_petg": ("White ELEGOO Rapid PETG (structure)", PETG),
    "print_black": ("Black PETG", PETG),
    "print_black_pla": ("Black ELEGOO PLA+", PLA),
    "print_orange": ("Orange ELEGOO PLA+", PLA),
    "print_iceblue": ("Ice blue ELEGOO matte PLA", PLA),
    "print_yellow": ("Yellow ELEGOO matte PLA", PLA),
}
RENDER = {"print_white_petg": "print_white", "print_black_pla": "print_black"}


def _extrude(pts, plane, length):
    return cq.Workplane(plane).polyline(pts).close().extrude(length).val()


def side(pts, half=400.0):
    """A side-view outline (x, z), extruded right through the robot along y."""
    return _extrude(pts, cq.Plane((0, half, 0), (1, 0, 0), (0, -1, 0)), 2 * half)


def plan(pts, half=400.0):
    """A top-view outline (x, y), extruded right through along z."""
    return _extrude(pts, cq.Plane((0, 0, -half), (1, 0, 0), (0, 0, 1)), 2 * half)


def front(pts, half=400.0):
    """A front-view outline (y, z), extruded right through along x."""
    return _extrude(pts, cq.Plane((-half, 0, 0), (0, 1, 0), (1, 0, 0)), 2 * half)


def three_view(s, p, f):
    """The solid whose side, plan and front views are the three outlines: how a faceted shell is
    massed here (every chamfer is a straight cut, so it prints as a flat face)."""
    return side(s).intersect(plan(p)).intersect(front(f))


def shell_open(solid, t, open_dir="-Z"):
    """Hollow a solid to wall t, leaving the faces that look along open_dir open."""
    r = cq.Workplane().add(solid).faces(open_dir).shell(-t).val()
    return max(r.Solids(), key=lambda q: q.Volume()) if r.ShapeType() == "Compound" else r


def inset(poly, t, open_low=False, reach=6.0, open_high=False):
    """A convex outline moved inwards by t on every edge. With open_low (open_high), the edge along
    the lowest (highest) second coordinate moves outwards by `reach` instead, so the hollow opens
    that way."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    low = min(q[1] for q in poly) if open_low else max(q[1] for q in poly)
    open_low = open_low or open_high
    lines_ = []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        ln = (dx * dx + dy * dy) ** 0.5
        nx, ny = -sgn * dy / ln, sgn * dx / ln                  # inward normal
        d = -reach if (open_low and abs(y0 - low) < 1e-6 and abs(y1 - low) < 1e-6) else t
        lines_.append(((x0 + nx * d, y0 + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p0, d0), (p1, d1) = lines_[i - 1], lines_[i]
        den = d0[0] * d1[1] - d0[1] * d1[0]
        k = ((p1[0] - p0[0]) * d1[1] - (p1[1] - p0[1]) * d1[0]) / den
        out.append((p0[0] + k * d0[0], p0[1] + k * d0[1]))
    return out


def hollow(views, t, up=False):
    """A thin-walled body open at the bottom (or the top, with `up`): the union of several
    three-view solids, each given as (side, plan, front) convex outlines, minus their insets."""
    outer = inner = None
    for s, p, f in views:
        o = three_view(s, p, f)
        i = three_view(inset(s, t, not up, open_high=up), inset(p, t), inset(f, t, not up, open_high=up))
        outer = o if outer is None else outer.fuse(o)
        inner = i if inner is None else inner.fuse(i)
    return outer.cut(inner).clean()


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val()


def cyl(p0, axis, length, dia):
    return cq.Solid.makeCylinder(dia / 2, length, cq.Vector(*p0), cq.Vector(*axis))


def bar(points, w, h, y0):
    """A flat frame member: the polyline (x, z) in the plane y = y0, w wide in the plane and h thick
    along y. Ends are square; joints get a disc so corners are closed."""
    out = None
    for (xa, za), (xb, zb) in zip(points, points[1:]):
        v = cq.Vector(xb - xa, 0, zb - za)
        n = cq.Vector(-v.z, 0, v.x).normalized() * (w / 2)
        q = [(xa + n.x, za + n.z), (xb + n.x, zb + n.z), (xb - n.x, zb - n.z), (xa - n.x, za - n.z)]
        seg = _extrude(q, cq.Plane((0, y0 + h / 2, 0), (1, 0, 0), (0, -1, 0)), h)
        out = seg if out is None else out.fuse(seg)
    for x, z in points[1:-1]:
        out = out.fuse(cyl((x, y0 - h / 2, z), (0, 1, 0), h, w))
    return out.clean()


def text(s, cap, origin, xdir, normal, depth, halign="center"):
    """Saira Expanded ExtraBold lettering, cap height `cap` mm, on the face through `origin` with
    outward `normal`, reading along `xdir`. depth > 0 stands proud, depth < 0 is a deboss cut."""
    plane = cq.Plane(origin, xdir, normal)
    return cq.Workplane(plane).text(s, cap / 0.688, depth, fontPath=FONT, halign=halign,
                                    valign="center").val()


def lines(rows, cap, gap, origin, xdir, normal, depth):
    """Several centred lines of text stacked downwards on one face."""
    o, x, n = cq.Vector(*origin), cq.Vector(*xdir), cq.Vector(*normal)
    up = n.cross(x).normalized()
    out = None
    for i, s in enumerate(rows):
        off = ((len(rows) - 1) / 2 - i) * (cap + gap)
        t = text(s, cap, (o + up * off).toTuple(), xdir, normal, depth)
        out = t if out is None else out.fuse(t)
    return out


def screw_boss(x, y, z0, z1, dia=9.0, bore=3.4, flat_x=None):
    """A boss round a screw from z0 to z1 with a clearance bore; `flat_x` shaves it flat on the
    side of that x (the rear-left deck screw sits 0.5 mm from the rocker switch bezel)."""
    b = cyl((x, y, z0), (0, 0, 1), z1 - z0, dia)
    if flat_x is not None:
        sgn = 1 if flat_x > x else -1
        b = b.cut(box(flat_x, flat_x + sgn * 20, y - 10, y + 10, z0 - 1, z1 + 1) if sgn > 0 else
                  box(flat_x - 20, flat_x, y - 10, y + 10, z0 - 1, z1 + 1))
    return b.cut(cyl((x, y, z0 - 1), (0, 0, 1), z1 - z0 + 2, bore))


class Part:
    """One printed part of a concept: its shape in the robot frame, spool, role and how it prints.

    print_rot: (axis, degrees) list that turns the part from the robot frame into its print
    orientation (the bed is z = min)."""

    def __init__(self, name, shape, spool, role, orient, print_rot=(), fill=None, note=""):
        self.name, self.shape, self.spool, self.role = name, shape, spool, role
        self.orient, self.print_rot, self.note = orient, list(print_rot), note
        self.fill = fill

    def mass_g(self):
        """Printed mass. Thin walls print solid; thicker parts as the CAD report: four walls
        (1.6 mm on every face) and 40 % infill."""
        v, a = self.shape.Volume(), self.shape.Area()
        dens = SPOOLS[self.spool][1] / 1000.0
        solid = min(v, a * 0.8)
        fill = 0.4 if self.fill is None else self.fill
        return dens * (solid + fill * (v - solid))

    def print_box(self):
        s = self.shape
        for axis, deg in self.print_rot:
            s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(*axis), deg)
        bb = s.BoundingBox()
        return round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)

    def render_colour(self):
        return RENDER.get(self.spool, self.spool)
