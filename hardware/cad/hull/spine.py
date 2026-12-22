"""The exposed middle: D Hauler's spine between E Vanguard's two masses (the owner's mix).

E's long top cover is opened between the masses. What is left there is one black piece:

* a box beam on the centre line that carries on the hull's roof line (its top is a plane 2 mm under
  both roofs) and runs into each mass through a slot in its end wall;
* a hatch with a hex grille over the L298N and its heat sink;
* six rib frames from the beam down to the flanks (the end ones carry the flank lips), and two
  hexagonal rams along the top, from mass to mass;
* the flanks: the slab sides of the hull carried through the middle, with the same recessed bands
  and orange pinstripe as the masses, so from the side it is still one long Vanguard hull.

The motor driver, its heat sink and the wiring show between the ribs as mechanical detail; the
grille and the ribs keep fingers and loose wires off the board. One M3 x 8 through each roof into
an insert in the beam holds it. Printed top down (the top plane on the bed): ribs, walls and
flanks grow up from it; the flank lips are 50 degrees and the rams lie on a flat, so nothing needs
a support.
"""
import math

import cadquery as cq

import config as K
from geom import box, cyl, front as front_prism, hex_grille, plan, side, union

SCREW_X = (58.0, -50.0)        # spine screws: through the front roof, through the rear roof
X0, X1 = -54.0, 56.0           # beam ends (inside the masses)
BEAM_Y, BEAM_D, TOP_T, WALL = 7.0, 6.0, 1.6, 1.2
HATCH = (-22.0, 24.0, 21.0)    # grille hatch over the L298N: x from, x to, half width
RIBS = tuple(K.REAR_IN + 1.2 + i * (K.FRONT_IN - K.REAR_IN - 2.4) / 5 for i in range(6))   # end ribs carry the lips
RIB_T, LEG_W = 1.6, 3.2
FLANK_X = (K.REAR_IN + 0.4, K.FRONT_IN - 0.4)
FLANK_T = 1.2
RAM_Y, RAM_R, ROD_R = 36.0, 2.6, 1.5
INSERT_D, INSERT_DEPTH, BOSS_D = 4.0, 6.5, 9.2


def _roof_under(x):
    return (K.z_top(x) if x > 0 else K.TOP_DECK) - K.SKIN


_A = (SCREW_X[0], _roof_under(SCREW_X[0]) - 0.4)
_B = (SCREW_X[1], _roof_under(SCREW_X[1]) - 0.4)
SLOPE = (_B[1] - _A[1]) / (_B[0] - _A[0])          # negative: the spine rises towards the rear


def top(x):
    """The spine's top plane: 0.4 mm under the roof at both screws."""
    return _A[1] + (x - _A[0]) * SLOPE


def flank_top(x):
    """Upper edge of the flanks: from the rear mass's slab top to the front mass's."""
    from masses import ZS_FRONT, ZS_REAR
    t = (x - K.REAR_IN) / (K.FRONT_IN - K.REAR_IN)
    return ZS_REAR + t * (ZS_FRONT - ZS_REAR)


def _under(pts, depth):
    """A prism over the plan outline from the spine's top plane down by `depth`."""
    body = plan(pts)
    band = side([(-200.0, top(-200.0)), (200.0, top(200.0)), (200.0, top(200.0) - depth), (-200.0, top(-200.0) - depth)])
    return body.intersect(band)


def _octa(x0, x1, hy, c):
    return [(x0, -hy + c), (x0 + c, -hy), (x1 - c, -hy), (x1, -hy + c), (x1, hy - c), (x1 - c, hy), (x0 + c, hy), (x0, hy - c)]


def beam():
    outline = [(X0, -BEAM_Y), (X1, -BEAM_Y), (X1, BEAM_Y), (X0, BEAM_Y)]
    hx0, hx1, hy = HATCH
    hatch = _octa(hx0, hx1, hy, 6.0)
    solid = _under(outline, BEAM_D).fuse(_under(hatch, BEAM_D - 1.0))
    hollow = _under([(X0 + WALL, -BEAM_Y + WALL), (X1 - WALL, -BEAM_Y + WALL), (X1 - WALL, BEAM_Y - WALL),
                     (X0 + WALL, BEAM_Y - WALL)], BEAM_D + 5).cut(_under(outline, TOP_T))
    hollow = hollow.fuse(_under(_octa(hx0 + WALL, hx1 - WALL, hy - WALL, 6.0 - WALL * 0.4), BEAM_D + 5).cut(
        _under(hatch, TOP_T)))
    b = solid.cut(hollow)
    g = hex_grille(((hx0 + hx1) / 2, 0.0), (0, 0, 1), 8, 10, af=3.4, web=1.3)
    return b.cut(g.intersect(_under(_octa(hx0 + 3.5, hx1 - 3.5, hy - 3.5, 4.0), TOP_T + 1)))


def ribs():
    """Rib frames 1.6 mm thick across x, echoing the masses' section: flush with the top plane over
    the middle, then down at 45 degrees to the flank lip, 4.5 mm deep. Printed top down, every edge
    is either on the bed or at 45 degrees."""
    out = []
    d = LEG_W * 1.4
    for x in RIBS:
        zt, zo = top(x), flank_top(x) + 4.6           # up to the lip's top edge: the lip starts on a rib
        for sy in (1, -1):
            y0, yo = BEAM_Y - 2.0, K.YO - 2.4
            yk = yo - (zt - zo)
            pts = [(sy * y0, zt), (sy * yk, zt), (sy * yo, zo), (sy * yo, zo - d), (sy * yk, zt - d), (sy * y0, zt - d)]
            out.append(front_prism(pts).intersect(box(x - RIB_T / 2, x + RIB_T / 2, -200, 200, -200, 200)))
    return union(out)


def ram_z(x, r):
    """Axis height of a ram part of radius r: its top flat flush with the top plane, so the rams
    print flat on the bed and sit under the ribs' flat tops."""
    return top(x) - r * math.cos(math.radians(30.0))


def _hex_prism(y, x0, x1, r, z0, z1):
    """A hexagonal prism from x0 to x1, its axis rising from z0 to z1, a flat on top."""
    pts = [(r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a in range(30, 390, 60)]
    length = math.hypot(x1 - x0, z1 - z0)
    w = cq.Workplane(cq.Plane((x0, y, z0), (0, 1, 0), (1, 0, 0))).polyline(pts).close().extrude(length).val()
    ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
    return w.rotate(cq.Vector(x0, y, z0), cq.Vector(x0, y + 1, z0), -ang)


def oblique(pts_yz, x0, x1, a, b):
    """A prism of the (y, z) section from x0 to x1 whose section rises as z + a + b * x: all faces
    planar (a sheared prism, made as an oblique extrusion)."""
    w = cq.Wire.makePolygon([cq.Vector(x0, y, z + a + b * x0) for y, z in pts_yz], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(x1 - x0, 0, b * (x1 - x0)))


def rams():
    """A hydraulic ram on each side: cylinder from the rear mass, rod into the front mass, a gland
    collar between; tops flush with the top plane."""
    out = []
    for sy in (1, -1):
        y = sy * RAM_Y
        xa, xm, xb = K.REAR_IN + 0.4, -2.0, K.FRONT_IN - 0.4          # from face to face of the masses
        for x0, x1, r in ((xa, xm, RAM_R), (xm - 1.0, xb, ROD_R), (xm - 3.0, xm, RAM_R + 0.7)):
            out.append(_hex_prism(y, x0, x1, r, ram_z(x0, r), ram_z(x1, r)))
    return union(out)


def flanks():
    """The slab sides carried through the middle (black), and a 50 degree lip along their upper edge
    that the ribs land on."""
    from masses import SLAB_BOT
    x0, x1 = FLANK_X
    b = (flank_top(x1) - flank_top(x0)) / (x1 - x0)
    a = flank_top(x0) - b * x0
    out = []
    for sy in (1, -1):
        y_out, y_in = sy * K.YO, sy * (K.YO - FLANK_T)
        sd = [(x0, SLAB_BOT), (x1, SLAB_BOT), (x1, flank_top(x1) + 1.2), (x0, flank_top(x0) + 1.2)]
        plate = side(sd).intersect(box(x0, x1, min(y_out, y_in), max(y_out, y_in), -200, 200))
        lip = [(sy * K.YO, 0.0), (sy * (K.YO - 2.6), 3.1), (sy * (K.YO - 2.6), 4.3), (sy * K.YO, 1.2)]   # 50 degrees
        lip = oblique(lip, x0, x1, a, b)
        out += [plate, lip]
    return union(out)


def bosses():
    out, holes = [], []
    for x in SCREW_X:
        z = top(x)
        out.append(cyl((x, 0, z - BEAM_D), (0, 0, 1), BEAM_D + 2.0, BOSS_D).intersect(
            _under([(x - 6, -6), (x + 6, -6), (x + 6, 6), (x - 6, 6)], BEAM_D)))
        holes.append(cyl((x, 0, z + 0.1), (0, 0, -1), INSERT_DEPTH + 0.1, INSERT_D))
    return union(out), union(holes)


def spine(band_cut=None):
    b, h = bosses()
    s = beam().fuse(ribs()).fuse(rams()).fuse(flanks()).fuse(b).cut(h)
    if band_cut is not None:
        s = s.cut(band_cut)
    return s.clean()


def print_rot():
    """Top plane on the bed: turn about y by the slope, then over."""
    return [((0, 1, 0), math.degrees(math.atan(SLOPE))), ((1, 0, 0), 180)]
