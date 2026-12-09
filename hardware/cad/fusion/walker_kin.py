"""Planar Jansen leg kinematics (same solution branches as sim/linkage.py), standard library only.

Coordinates are offsets from a leg's own axle, written (forward, up) in the robot frame.
"""
import math

LINKS = ("ja", "jl", "jm", "jj", "jk", "jb", "jd", "je", "jc", "jf", "jg", "ji", "jh")


def _ci(p0, r0, p1, r1, side):
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    dist = math.hypot(dx, dz)
    if dist == 0 or dist > r0 + r1 or dist < abs(r0 - r1):
        raise ValueError("linkage cannot close")
    along = (r0 * r0 - r1 * r1 + dist * dist) / (2 * dist)
    off = math.sqrt(max(r0 * r0 - along * along, 0.0))
    ux, uz = dx / dist, dz / dist
    return (p0[0] + along * ux - side * off * uz, p0[1] + along * uz + side * off * ux)


def front(L, crank_deg):
    """Front leg (reaches forward). crank_deg is measured from the rearward horizontal, positive
    when the top of the crank moves forward."""
    t = math.radians(crank_deg)
    a = (L["jm"] * math.cos(t), L["jm"] * math.sin(t))
    b = (-L["ja"], -L["jl"])
    c = _ci(a, L["jj"], b, L["jb"], -1)
    e = _ci(a, L["jk"], b, L["jc"], +1)
    d = _ci(b, L["jd"], c, L["je"], +1)
    f = _ci(d, L["jf"], e, L["jg"], -1)
    g = _ci(e, L["ji"], f, L["jh"], +1)
    pts = dict(O=(0.0, 0.0), A=a, B=b, C=c, D=d, E=e, F=f, G=g)
    return {k: (-v[0], v[1]) for k, v in pts.items()}


def rear(L, crank_deg):
    """Rear leg: mirror image of the front leg, its crank parallel to the front crank."""
    return {k: (-v[0], v[1]) for k, v in front(L, 180.0 - crank_deg).items()}


# name: (front or rear, side +1 = left, crank offset in degrees, hand of its parts)
LEGS = {
    "FL": ("front", +1, 0.0, "L"),
    "FR": ("front", -1, 180.0, "R"),
    "RL": ("rear", +1, 0.0, "R"),
    "RR": ("rear", -1, 180.0, "L"),
}


def leg_points(L, leg, crank_deg):
    kind, side, offset, hand = LEGS[leg]
    return (front if kind == "front" else rear)(L, crank_deg + offset)
