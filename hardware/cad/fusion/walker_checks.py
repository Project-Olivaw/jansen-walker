"""Checks on the assembly: interference and smallest gaps at any crank angle, masses, centre of mass.

Everything here works on temporary copies of the part bodies placed with Walker.transforms(theta),
so the checks do not depend on the joint solver and do not touch the design.
"""
import json
import math
import os

import adsk.core
import adsk.fusion

import walker_kin as kin
import walker_params

TM = adsk.fusion.TemporaryBRepManager.get


def body_of(W, key):
    return W.parts[W.comp_of[key]].c.bRepBodies.item(0)


def placed(W, theta, keys=None):
    """key -> temporary body at its position for crank angle theta. The component "hull" has many
    bodies: each gets a key of its own, ("hull", body name)."""
    tm = TM()
    T = W.transforms(theta)
    out = {}
    for key in (keys or W.inst.keys()):
        for src in W.parts[W.comp_of[key]].c.bRepBodies:
            b = tm.copy(src)
            tm.transform(b, T[key])
            out[key + (src.name,) if key == ("hull",) else key] = b
    return out


def _bb(b):
    bb = b.boundingBox
    return (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)


def _overlap(a, b, pad=0.0):
    return all(a[i] <= b[i + 3] + pad and b[i] <= a[i + 3] + pad for i in range(3))


def interference(W, theta, keys=None, tol_mm3=0.01, bodies=None):
    """Pairs of instances whose solids overlap: [(key1, key2, volume mm3)]."""
    tm = TM()
    bodies = bodies or placed(W, theta, keys)
    ks = list(bodies.keys())
    boxes = {k: _bb(bodies[k]) for k in ks}
    hits = []
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a, b = ks[i], ks[j]
            if not _overlap(boxes[a], boxes[b]):
                continue
            x = tm.copy(bodies[a])
            try:
                tm.booleanOperation(x, bodies[b], adsk.fusion.BooleanTypes.IntersectionBooleanType)
            except RuntimeError:
                continue
            vol = x.volume * 1000.0
            if vol > tol_mm3:
                hits.append((a, b, vol))
    return hits


# overlaps that are meant: bearings pressed into their seats (none while the seats are larger than the bearings)
def intended(a, b):
    names = {a[-1] if a[0] in kin.LEGS else a[0], b[-1] if b[0] in kin.LEGS else b[0]}
    if names == {"brg627", "chassis"}:
        return "627ZZ press fit"
    if names in ({"brg623k", "k"}, {"brg623j", "j"}):
        return "623ZZ press fit"
    return None


def gap(W, bodies, a, b):
    """Smallest distance in mm between two placed bodies (0 if they touch or overlap)."""
    app = adsk.core.Application.get()
    r = app.measureManager.measureMinimumDistance(bodies[a], bodies[b])
    return r.value * 10.0


GAP_PAIRS = (
    ("bar k to post neck", "k", "post"),
    ("upper to lower triangle", "up", "lo"),
    ("bar c to bar f", "c", "f"),
    ("bar j to bar c", "j", "c"),
)


def leg_gaps(W, theta, bodies=None):
    """The gaps the prompt asks for, for every leg at one crank angle."""
    legs = list(kin.LEGS)
    keys = [(n, p) for n in legs for p in ("k", "j", "c", "f", "up", "lo", "pad", "post", "crank")] + [("chassis",), ("deck",), ("tray",)]
    bodies = bodies or placed(W, theta, keys)
    out = {}
    for label, p, q in GAP_PAIRS:
        out[label] = min(gap(W, bodies, (n, p), (n, q)) for n in legs)
    moving = ("k", "j", "c", "f", "up", "lo", "pad")
    for side, (fr, re) in (("left", ("FL", "RL")), ("right", ("FR", "RR"))):
        best = 1e9
        for p in moving + ("crank",):
            for q in moving + ("crank",):
                bf, br = _bb(bodies[(fr, p)]), _bb(bodies[(re, q)])
                if _overlap(bf, br, pad=best / 10.0):
                    best = min(best, gap(W, bodies, (fr, p), (re, q)))
        out["front leg to rear leg, " + side] = best
    best = 1e9
    for n in legs:
        for p in moving:
            for fixed in (("chassis",), ("deck",), ("tray",)):
                if _overlap(_bb(bodies[(n, p)]), _bb(bodies[fixed]), pad=best / 10.0):
                    best = min(best, gap(W, bodies, (n, p), fixed))
    out["leg member to chassis, deck or tray"] = best
    return out


LEG_MOVING = ("k", "j", "c", "f", "up", "lo", "pad", "crank", "brg623k", "brg623j", "sp1", "sp2", "sp3")


def hull_gaps(W, angles):
    """Smallest distance from the hull to the mechanism over the crank angles:
    {(hull part, mechanism part): (mm, crank angle, bodies)}. Hull parts: "armour" (every piece that
    replaces nothing), "keel" and "deck", whose inherited interfaces are close by design. Screws and
    washers count with the part they hold. The chain is only modelled at crank angle 0."""
    best = {}
    for theta in angles:
        keys = [("chassis",), ("deck",), ("hull",)] + [k for k in W.inst if k[0] in kin.LEGS]
        if theta == 0:
            keys += [k for k in W.inst if k[0] in ("link", "pin")]
        bodies = placed(W, theta, keys)
        bodies.update(hardware(W, theta))
        boxes = {k: _bb(b) for k, b in bodies.items()}
        fixed = {k: {"hull": "armour", "chassis": "keel", "deck": "deck"}[k[0]] for k in bodies if k[0] in ("hull", "chassis", "deck")}
        for m in bodies:
            if m in fixed:
                continue
            if m[0] == "hw":
                group = "leg" if m[2].startswith(("pivot", "pin")) else "crank" if m[2].startswith("axle") else "post"
            elif m[0] in ("link", "pin"):
                group = "chain"
            else:
                group = {"post": "post", "crank": "crank", "coupler": "coupler", "brg627": "axle bearing"}.get(m[1], "leg")
            for f, part in fixed.items():
                old = best.get((part, group), (1e9,))[0]
                if _overlap(boxes[f], boxes[m], pad=min(old, 60.0) / 10.0):
                    g = gap(W, bodies, f, m)
                    if g < old:
                        best[(part, group)] = (g, theta, "%s to %s" % (f[-1], " ".join(str(v) for v in m)))
    return best


# -- virtual fasteners: M3 button-head screws with a washer, placed as they would be fitted ----------
HEAD_D, HEAD_H, WASHER_D, WASHER_T, SHANK_D = 5.7, 1.65, 7.0, 0.5, 3.0


def _cyl(p0, p1, dia):
    P = adsk.core.Point3D.create
    return TM().createCylinderOrCone(P(p0[0] / 10, p0[1] / 10, p0[2] / 10), dia / 20.0, P(p1[0] / 10, p1[1] / 10, p1[2] / 10), dia / 20.0)


def _screw(x, z, side, wall_y, seat, length, washer=True):
    """Screw along y at (x, z): its washer sits on the face `seat` mm outside the wall, head outward,
    shank pointing at the wall. Returns one temporary body."""
    tm = TM()

    def y(off):
        return side * (wall_y + off)
    under = seat + (WASHER_T if washer else 0.0)
    b = _cyl((x, y(under), z), (x, y(under + HEAD_H), z), HEAD_D)
    tm.booleanOperation(b, _cyl((x, y(under - length), z), (x, y(under), z), SHANK_D), adsk.fusion.BooleanTypes.UnionBooleanType)
    if washer:
        tm.booleanOperation(b, _cyl((x, y(seat), z), (x, y(under), z), WASHER_D), adsk.fusion.BooleanTypes.UnionBooleanType)
    return b


def hardware(W, theta):
    """key -> temporary screw body for every leg fastener at crank angle theta."""
    v, um = W.v, W.d.unitsManager

    def mm(e):
        return um.evaluateExpression(e, "mm") * 10.0
    boss_top, boss_top_k, post_top = mm("boss_top"), mm("boss_top_k"), mm("post_top")
    out = {}
    for name, (kind, side, off, hand) in kin.LEGS.items():
        axx = v["ax"] if kind == "front" else -v["ax"]
        p = kin.leg_points(W.L, name, theta)

        def at(n, p=p, axx=axx):
            return axx + p[n][0], p[n][1]
        wy = v["wall_y"]
        out[("hw", name, "pin A M3x16")] = _screw(*at("A"), side, wy, v["lay_z"], 16)
        out[("hw", name, "axle M3x20")] = _screw(*at("O"), side, wy, v["crank_gap"] + v["crank_thk"] - mm("axle_cbore_depth"), 20, washer=False)
        for n in "CDF":
            out[("hw", name, "pivot %s M3x8" % n)] = _screw(*at(n), side, wy, v["lay_y"] + boss_top, 8)
        out[("hw", name, "pivot E M3x12")] = _screw(*at("E"), side, wy, v["lay_x"] + boss_top_k, 12)
        out[("hw", name, "post B M3x20")] = _screw(*at("B"), side, wy, post_top, 20)
        bx, bz = at("B")
        for sgn in (-1, 1):
            out[("hw", name, "flange M3x8 %+d" % sgn)] = _screw(bx + sgn * mm("post_hole_pitch / 2"), bz, side, wy, 0.0, 8, washer=False)
    return out


SWEEP_SKIP = ("link", "pin")


def sweep_step(W, theta):
    """Interference and gaps at one crank angle (chain excluded: it is only modelled at theta = 0)."""
    keys = [k for k in W.inst if k[0] not in SWEEP_SKIP]
    bodies = placed(W, theta, keys)
    hw = hardware(W, theta)
    allb = dict(bodies)
    allb.update(hw)
    hits = [(a, b, vol) for a, b, vol in interference(W, theta, bodies=allb) if not intended(a, b)]
    return hits, leg_gaps(W, theta, bodies)


# -- masses -------------------------------------------------------------------------------------------
MATERIAL = {
    "chassis": "PETG", "deck": "PETG", "battery_tray": "PETG", "motor_clamp": "PETG", "coupler": "PETG", "crank": "PETG",
    "pin_spacer": "PETG", "pivot_post": "PETG", "chain_link": "PETG",
    "bar_k_L": "PLA", "bar_k_R": "PLA", "bar_j": "PLA", "bar_c": "PLA", "bar_f": "PLA",
    "upper_triangle_L": "PLA", "upper_triangle_R": "PLA", "lower_triangle_L": "PLA", "lower_triangle_R": "PLA",
    "foot_pad": "TPU",
}
DENSITY = {"PETG": 1.27, "PLA": 1.24, "TPU": 1.21}     # g/cm3
SHELL_MM = 1.3      # 4 walls of 0.4 mm on the sides, 5 layers of 0.2 mm top and bottom, averaged
INFILL = 0.40
BOUGHT = {"tt_motor": 30.0, "brg_627": 12.0, "brg_623": 1.6}     # grams each (motor from the prompt; bearings catalogue)


def printed_mass(body, material):
    """(volume mm3, solid g, printed g) with 4 walls and 40 percent infill, estimated from volume and area."""
    vol = body.volume * 1000.0
    area = body.area * 100.0
    shell = min(vol, area * SHELL_MM)
    rho = DENSITY[material] / 1000.0
    return vol, vol * rho, (shell + INFILL * (vol - shell)) * rho


def mass_report(W, theta=0.0):
    """Per printed part: quantity, volume, masses. Then totals and the centre of mass at crank angle theta."""
    T = W.transforms(theta)
    count = {}
    for key, name in W.comp_of.items():
        count[name] = count.get(name, 0) + 1
    rows = []
    lumps = []      # (mass g, world centre mm, label)
    for name, material in MATERIAL.items():
        b = W.parts[name].c.bRepBodies.item(0)
        vol, solid, printed = printed_mass(b, material)
        rows.append((name, material, count[name], vol, solid, printed))
    if walker_params.USE_HULL:
        pieces = {p["name"]: p for p in json.load(open(os.path.join(walker_params.HULL_DIR, "pieces.json")))["pieces"] if "spool" in p}
        sums = {}
        for b in W.parts["hull"].c.bRepBodies:
            piece = max((n for n in pieces if b.name.startswith(n)), key=len)
            material = "PETG" if "PETG" in pieces[piece]["material"] else "PLA"
            m = printed_mass(b, material)
            old = sums.get(piece, (material, 0, 0.0, 0.0, 0.0))
            sums[piece] = (material, old[1] + 1) + tuple(old[i + 2] + m[i] for i in range(3))
            c = b.physicalProperties.centerOfMass
            lumps.append((m[2], (c.x * 10, c.y * 10, c.z * 10), "printed"))
        rows += [(n, q[0], 1) + q[2:] for n, q in sums.items()]
    for key, name in W.comp_of.items():
        b = W.parts[name].c.bRepBodies.item(0)
        c = b.physicalProperties.centerOfMass.copy()
        c.transformBy(T[key])
        centre = (c.x * 10, c.y * 10, c.z * 10)
        if name in MATERIAL:
            lumps.append((printed_mass(b, MATERIAL[name])[2], centre, "printed"))
        elif name in BOUGHT:
            lumps.append((BOUGHT[name], centre, "motors" if name == "tt_motor" else "bearings"))
    um = W.d.unitsManager

    def mm(e):
        return um.evaluateExpression(e, "mm") * 10.0
    lumps.append((175.0, (walker_params.HULL_PACK_X if walker_params.USE_HULL else 0.0, 0.0, mm("z_bot - tray_depth + batt_hgt / 2")), "battery"))
    lumps.append((55.0, (mm("(30 * l298n_x + 10 * esp32_x + 12 * buck_x + 3 * switch_x) / 55"), 0.0, mm("z_rim + deck_thk + 10 mm")),
                  "electronics"))

    def total(labels):
        sel = [l for l in lumps if l[2] in labels]
        m = sum(l[0] for l in sel)
        return m, tuple(sum(l[0] * l[1][i] for l in sel) / m for i in range(3))
    return rows, {
        "printed": total(("printed",)),
        "prompt basis (printed + motors + battery + electronics)": total(("printed", "motors", "battery", "electronics")),
        "with bearings": total(("printed", "motors", "battery", "electronics", "bearings")),
    }
