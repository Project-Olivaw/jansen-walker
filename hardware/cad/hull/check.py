"""Prove the Vanguard hull against the real walker. Run from the repository root:

    uv run --python 3.12 --with cadquery --with fonttools --with shapely --with pyvista --with scipy \\
        python hardware/cad/hull/check.py [--quick]

Writes hardware/cad/hull/check.json and prints a summary; exits 1 if a limit is broken.

* Keep zones: the 24 zones of the chassis and the deck zone are intersected with the Fusion parts
  (hardware/cad/step/1-body/chassis.step, deck.step) and with the keel and the hull deck; volume and
  area must agree to 0.01 (keel.keep_proof).
* Legs: every leg member, bearing, spacer, screw and washer swept through a full crank turn in
  3 degree steps (docs/design/work/check.py, pose.py: the repository's linkage solver) against
  every hull piece and the material the keel and the deck add; at least 4 mm. (--quick: the 1 mm
  voxel envelope instead, slightly pessimistic.)
* Chains: at least 6 mm from any new material (the keel keeps the Fusion chain reliefs).
* Fixed parts (boards, switch, battery, motors, posts, tray) against the new material.
* Bed: every piece in print orientation inside 200 x 200 x 220.
* Supports: on every piece in print orientation, the downward faces shallower than 45 degrees
  that are not on the bed. A point of such a face is held if the piece has material in the 45
  degree cone below it (the wall under a 0.6 mm ledge, the sides of a screw hole); a patch with
  less than 4 mm2 not held, or a flat patch up to 20 mm wide (a bridge), prints without supports;
  anything else is listed. On the keel and the deck, patches the
  Fusion chassis and deck have too, printed the same way, are inherited and not listed (the four
  bearing bores).
* Lettering: the thinnest stroke of every raised or inlaid text, at least 0.8 mm.
* Plates: the name and the model plate lie on the rear mass's flat faces over at least 95 % of their
  back (the hull's 0.2 to 0.5 mm deep panel lines run under the model plate's edge: 98 %), and stay at
  least 1 mm from the mast (the name plate is beside its socket).
* Battery spacer: the pack has 1 mm of play at each end of the tray; the spacer's thickness t puts
  it 1 - t mm forward of today's place, within -1 to +1.
* Mass, centre of mass, torque margin (sim/report.py torque_report) and the stance (round two's
  stance.py: the centre of mass within the feet at every crank angle) of every build: balance.py.
"""
import json
import math
import os
import subprocess
import sys
import tempfile

import cadquery as cq
import numpy as np
import pyvista as pv
from scipy.spatial import cKDTree
from shapely.geometry import MultiPoint, Point

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402
import keel  # noqa: E402
import pieces as P  # noqa: E402
import glyphs  # noqa: E402
import livery  # noqa: E402

WORK = os.path.join(K.ROOT, "docs", "design", "work")
sys.path[:0] = [WORK, os.path.join(WORK, "round2"), os.path.join(K.ROOT, "sim")]
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("walker_check_round1", os.path.join(WORK, "check.py"))
rc = importlib.util.module_from_spec(_spec)                 # round one's checks (this file is also check.py)
_spec.loader.exec_module(rc)
import pose  # noqa: E402
from balance import VARIANTS, mass_table, masses  # noqa: E402

CACHE = os.path.join(tempfile.gettempdir(), "potro-hull-check")
LIMITS = dict(legs=4.0, chains=6.0, stroke=0.8, margin=1.38, stance=0.0, backed=0.95, mast=1.0)
OVERHANG = 45.0
BRIDGE, CONE_R = 20.0, 8.0


def mesh(shape, tol=0.05):
    v, f = shape.tessellate(tol, 0.2)
    pts = np.array([(p.x, p.y, p.z) for p in v])
    faces = np.hstack([[3, *t] for t in f]) if f else np.zeros(0, int)
    return pv.PolyData(pts, faces)


def walker_meshes():
    """The Fusion assembly as meshes (docs/manual/tools/step2mesh.py), cached between runs in the
    system's temporary folder."""
    out = os.path.join(CACHE, "mesh")
    if not os.path.exists(os.path.join(out, "index.json")):
        os.makedirs(CACHE, exist_ok=True)
        # step2mesh needs a newer OCP than cadquery pins: its own environment, as the manual's build
        subprocess.run(["uv", "run", "--python", "3.12", "--with", "cadquery-ocp", "--with", "pyvista", "--with", "numpy",
                        "python", os.path.join(K.ROOT, "docs/manual/tools/step2mesh.py"),
                        os.path.join(K.ROOT, "hardware/cad/model/walker-assembly.step"), out],
                       check=True, stdout=subprocess.DEVNULL)
    return {n: m for n, m in pose.load_walker(out).items() if not n.startswith(("chassis", "deck", "hull"))}


# ---------------------------------------------------------------- geometry of the pieces
def keep(pcs):
    new = {p.name: p.shape for p in pcs}
    a = keel.keep_proof(new["hull_keel"], keel.load("chassis"), keel.keep_zones())
    a.update(keel.keep_proof(new["hull_deck"], keel.load("deck"), keel.deck_zones()))
    return dict(zones=len(a), all_same=all(z["same"] for z in a.values()),
                different=[k for k, z in a.items() if not z["same"]])


def new_material(pcs):
    """What can touch the mechanism: the hull pieces, and of the keel and the deck only what they
    add to the Fusion parts."""
    out = {}
    for p in pcs:
        if p.bought and p.name != "buy_cable":
            continue
        if p.name == "hull_keel":
            out["keel_added"], out["deck_added"] = keel.added()
        elif p.name == "hull_deck":
            pass
        else:
            out[p.name] = p.shape
    return {n: mesh(s) for n, s in out.items() if s.Volume() > 1e-3}


def chain_gap(walker, parts):
    """Smallest distance from either chain to any new material (as round two's check2.py)."""
    chains = np.vstack([rc.sample(m, 0.6) for n, m in walker.items() if n.startswith(("chain_link", "chain_pin"))])
    tree = cKDTree(chains)
    best = (np.inf, None)
    for n, m in parts.items():
        d, _ = tree.query(rc.sample(m, 0.6))
        if d.min() < best[0]:
            best = (float(d.min()), n)
    return dict(gap=round(best[0], 1), part=best[1])


def bed(pcs):
    rows, ok = [], True
    for p in pcs:
        if p.bought:
            continue
        b = p.printed().BoundingBox()
        fit = b.xlen <= K.BED[0] and b.ylen <= K.BED[1] and b.zlen <= K.BED[2]
        ok &= fit
        rows.append(dict(piece=p.name, size=[round(b.xlen, 1), round(b.ylen, 1), round(b.zlen, 1)], fits=fit))
    return dict(all_fit=ok, pieces=rows)


def _patches(m, sel):
    """Connected patches of the selected cells: area, width (2 x area / boundary length: the width
    of a strip, the side of a square), whether flat, and lowest z."""
    sub = m.extract_cells(np.flatnonzero(sel)).extract_surface(algorithm="dataset_surface")
    if sub.n_cells == 0:
        return []
    con = sub.connectivity("all")
    out = []
    for r in np.unique(con["RegionId"]):
        part = con.extract_cells(np.flatnonzero(con["RegionId"] == r)).extract_surface(algorithm="dataset_surface")
        part = part.clean()
        edges = part.extract_feature_edges(boundary_edges=True, feature_edges=False, manifold_edges=False,
                                           non_manifold_edges=False)
        perim = float(np.sum(edges.compute_cell_sizes(length=True, area=False, volume=False)["Length"])) or 1e-9
        n = part.compute_normals(cell_normals=True, point_normals=False)["Normals"]
        span = np.ptp(part.points[:, :2], axis=0)
        out.append(dict(area=float(part.area), width=2.0 * float(part.area) / perim, length=float(span.max()),
                        flat=bool(np.all(n[:, 2] < -0.99)), z=float(part.points[:, 2].min()),
                        rise=float(np.ptp(part.points[:, 2])),
                        centre=part.center, mesh=part))
    return out


def _held(p, pts, tree):
    """Is there material in the 45 degree cone under point p?"""
    nb = pts[tree.query_ball_point(p[:2], CONE_R)]
    drop = p[2] - nb[:, 2]
    dist = np.hypot(nb[:, 0] - p[0], nb[:, 1] - p[1])
    return bool(np.any((drop > 0.15) & (drop >= dist - 0.05)))


def _overhangs(shape):
    """Patches of downward faces shallower than 45 degrees, each with the share of it that has no
    material in the 45 degree cone below (a point on a 0.6 mm ledge has the wall under it; a point
    on the underside of a leaning thin rib has none)."""
    c = math.cos(math.radians(90.0 - OVERHANG))
    m = mesh(shape, 0.03).compute_normals(cell_normals=True, point_normals=False)
    nz = m["Normals"][:, 2]
    zc = m.cell_centers().points[:, 2]
    pts = rc.sample(m, 0.35)
    tree = cKDTree(pts[:, :2])
    out = []
    for q in _patches(m, (nz < -c - 1e-6) & (zc > 0.25)):
        probe = rc.sample(q["mesh"], 0.5)
        free = sum(not _held(p, pts, tree) for p in probe)
        q["unsupported"] = free / max(len(probe), 1)
        edge = q["mesh"].extract_feature_edges(boundary_edges=True, feature_edges=False, manifold_edges=False,
                                               non_manifold_edges=False).points
        q["held"] = [e[:2] for e in edge if _held(e, pts, tree)]
        q["probe"] = probe[:, :2]
        q.pop("mesh")
        q["unsupported_mm2"] = q["area"] * q["unsupported"]
        out.append(q)
    return out


def _ok(q):
    """A patch prints without supports if hardly any of it is unsupported, or it is a flat bridge:
    at most 20 mm wide and held round its edge so that the held edge points enclose it (a cantilever
    held along one edge does not count)."""
    if q["unsupported_mm2"] < 4.0:
        return True
    if not (q["flat"] and q["width"] <= BRIDGE) or len(q["held"]) < 3:
        return False
    hull = MultiPoint([tuple(p) for p in q["held"]]).convex_hull.buffer(0.6)
    inside = np.mean([hull.contains(Point(p[0], p[1])) for p in q["probe"]])
    return inside >= 0.9


def _inherited(q, old):
    return any(abs(q["area"] - o["area"]) < 2.0 and np.linalg.norm(np.array(q["centre"]) - o["centre"]) < 1.0
               for o in old)


INHERITED = {}


def supports(pcs):
    """Downward faces that would need support, per piece in print orientation."""
    for name, piece in (("chassis", "hull_keel"), ("deck", "hull_deck")):
        p = next(q for q in pcs if q.name == piece)
        INHERITED[piece] = _overhangs(P.Piece(name, keel.load(name), "black", "", "", p.rot).printed())
    rows = []
    for p in pcs:
        if p.bought:
            continue
        bad = [q for q in _overhangs(p.printed()) if not _ok(q)]
        if p.name in INHERITED:
            bad = [q for q in bad if not _inherited(q, INHERITED[p.name])]
        rows.append(dict(piece=p.name, needs_support=bool(bad),
                         where=[dict(area_mm2=round(q["area"], 1), unsupported_mm2=round(q["unsupported_mm2"], 1),
                                     width=round(q["width"], 1), z=round(q["z"], 1),
                                     centre=[round(v, 1) for v in q["centre"]]) for q in bad]))
    return dict(none_needed=not any(r["needs_support"] for r in rows),
                pieces_needing=[r["piece"] for r in rows if r["needs_support"]], pieces=rows)


def clashes(pcs):
    """Pairs of pieces that overlap (more than 0.5 mm3) in the assembly. The inlays sit in their
    pockets and are left out."""
    solid = [p for p in pcs if not p.bought and not p.name.startswith("hull_inlay")]
    out = []
    for i, a in enumerate(solid):
        ba = a.shape.BoundingBox()
        for b in solid[i + 1:]:
            bb = b.shape.BoundingBox()
            if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or \
                    ba.zmax < bb.zmin or bb.zmax < ba.zmin:
                continue
            v = a.shape.intersect(b.shape).Volume()
            if v > 0.5:
                out.append(dict(a=a.name, b=b.name, mm3=round(v, 1)))
    return out


def lettering():
    rows = []
    for text, cap in [(K.NAME, K.NAME_CAP)] + [(r, K.MODEL_CAP) for r in K.MODEL_ROWS]:
        rows.append(dict(text=text, cap_mm=cap, stroke_mm=round(livery.stroke_width(
            glyphs.outline(text, cap / 0.688, K.FONT)), 2)))
    s = livery.stencil("01", 8.0, (0, 0), 0)
    rows.append(dict(text="01 (stencil inlay)", cap_mm=8.0, stroke_mm=round(livery.stroke_width(s), 2)))
    return dict(min_stroke_mm=min(r["stroke_mm"] for r in rows), rows=rows)


def plates(pcs):
    """How much of each plate's back lies on the rear mass (the 0.5 mm under the plate that is
    inside the hull) and the gap from the plate to the mast."""
    by = {p.name: p.shape for p in pcs}
    r = math.sqrt(0.5)
    rows = []
    for name, n in (("hull_name_plate", (-r, 0.0, r)), ("hull_model_plate", (0.0, 0.0, 1.0))):
        s = by[name]
        under = s.translate(cq.Vector(*[-0.5 * v for v in n])).cut(s)
        rows.append(dict(plate=name, backed=round(under.intersect(by["hull_rear"]).Volume() / under.Volume(), 3),
                         mast_gap_mm=round(s.distance(by["hull_mast"]), 2)))
    return rows


def spacer(pcs):
    p = next(q for q in pcs if q.name == "hull_battery_spacer")
    b = p.shape.BoundingBox()
    t = b.xlen
    return dict(thickness_mm=round(t, 2), pack_x_mm=round(1.0 - t, 2), in_range=0.0 <= t <= 2.0,
                against_front_wall=abs(b.xmax - 54.0) < 0.01, spacer_choices_mm=K.SPACER_T,
                note="the tray's front wall (inner face x 54) and rear lip (x -54) leave 1 mm at each end "
                     "of the 106 mm pack: the spacer can move it back 1 mm at most")


# ---------------------------------------------------------------- main
def main(quick):
    pcs = P.build()
    res = dict(keep=keep(pcs), bed=bed(pcs), supports=supports(pcs), clashes=clashes(pcs), lettering=lettering(),
               plates=plates(pcs), spacer=spacer(pcs))
    walker = walker_meshes()
    rows = masses(pcs)
    res["mass"] = mass_table(rows, walker)
    res["pieces"] = rows
    newm = new_material(pcs)
    if quick:
        env = os.path.join(CACHE, "envelope.npz")
        if not os.path.exists(env):
            subprocess.run([sys.executable, os.path.join(WORK, "round2", "envelope.py"), os.path.join(CACHE, "mesh"), env],
                           check=True, stdout=subprocess.DEVNULL)
        cells = np.load(env)["cells"] + 0.5
        tree = cKDTree(cells)
        best = min(((float(tree.query(rc.sample(m, 1.0))[0].min()) - 0.87, n) for n, m in newm.items()))
        res["legs"] = dict(gap=round(best[0], 2), part=best[1], method="1 mm voxel envelope (quick)")
    else:
        s = rc.swept(walker, newm)
        s.pop("per_pose", None)
        res["legs"] = dict(s, method="exact sweep, 120 crank angles")
    res["chains"] = chain_gap(walker, newm)
    fixed = {n: m for n, m in newm.items() if n != "hull_battery_spacer"}      # it sits on the tray by design
    res["statics"] = [r for r in rc.statics(walker, fixed, {}) if r["gap"] is not None]
    fails = []
    if not res["keep"]["all_same"] or res["keep"]["zones"] != 25:
        fails.append("keep zones")
    if res["legs"]["gap"] < LIMITS["legs"]:
        fails.append("legs %.2f mm" % res["legs"]["gap"])
    if res["chains"]["gap"] < LIMITS["chains"]:
        fails.append("chains %.1f mm" % res["chains"]["gap"])
    if not res["supports"]["none_needed"]:
        fails.append("supports: " + ", ".join(res["supports"]["pieces_needing"]))
    if res["clashes"]:
        fails.append("pieces overlap")
    if not res["bed"]["all_fit"]:
        fails.append("bed")
    if res["lettering"]["min_stroke_mm"] < LIMITS["stroke"]:
        fails.append("lettering")
    if any(q["backed"] < LIMITS["backed"] or q["mast_gap_mm"] < LIMITS["mast"] for q in res["plates"]):
        fails.append("plates")
    if not res["spacer"]["in_range"]:
        fails.append("spacer")
    if res["mass"]["no_voice"]["margin"] < LIMITS["margin"]:
        fails.append("margin %.3f" % res["mass"]["no_voice"]["margin"])
    warnings = []
    for k in VARIANTS:
        sm = res["mass"][k]["stance_mm"]
        if sm < LIMITS["stance"] and k in ("eye", "eye_buzzer"):
            warnings.append("stance %s %.1f mm: the display needs the ballast in the tail (build %s_ballast)"
                            % (k, sm, k))
        elif sm < LIMITS["stance"]:
            (fails if k in ("no_voice", "buzzer") or k.endswith("ballast") else warnings).append(
                "stance %s %.1f mm" % (k, sm))
        elif sm < 0.2:
            warnings.append("stance %s only %.1f mm: check it on the bench" % (k, sm))
    res["warnings"] = warnings
    res["supports_note"] = ("no piece needs supports" if res["supports"]["none_needed"] else
                            "needs supports: " + ", ".join(res["supports"]["pieces_needing"]))
    res["fails"] = fails
    json.dump(res, open(os.path.join(HERE, "check.json"), "w"), indent=1)
    summary(res)
    return 1 if fails else 0


def summary(r):
    m = r["mass"]
    print("keep zones: %d, all identical: %s" % (r["keep"]["zones"], r["keep"]["all_same"]))
    print("legs: %.2f mm (%s, %s)" % (r["legs"]["gap"], r["legs"].get("concept_part", r["legs"].get("part")),
                                    r["legs"]["method"]))
    print("chains: %.1f mm (%s)" % (r["chains"]["gap"], r["chains"]["part"]))
    near = sorted(r["statics"], key=lambda q: q["gap"])[:4]
    print("fixed parts, nearest: " + "; ".join("%s to %s %.1f" % (q["part"], q["nearest"], q["gap"]) for q in near))
    print("bed: all fit %s" % r["bed"]["all_fit"])
    print("pieces overlapping: %s" % (r["clashes"] or "none"))
    print("supports: " + r["supports_note"])
    print("lettering: thinnest stroke %.2f mm" % r["lettering"]["min_stroke_mm"])
    print("plates: " + "; ".join("%s %.0f %% on its face, %.1f mm from the mast" % (
        q["plate"], 100 * q["backed"], q["mast_gap_mm"]) for q in r["plates"]))
    print("battery spacer: printed %.1f mm, pack x %+.1f mm (per build below)" % (r["spacer"]["thickness_mm"],
                                                                                 r["spacer"]["pack_x_mm"]))
    for k in VARIANTS:
        q = m[k]
        print("%-18s net %+6.1f g  total %6.1f g  margin %.3f  CoM %s  stance %s mm  spacer %.1f mm%s" % (
            k, q["net_g"], q["total_g"], q["margin"], q["com"], q["stance_mm"], q["spacer_mm"],
            "  ballast %.0f g" % q["ballast_g"] if q["ballast_g"] else ""))
    for k in ("full_vanguard_round2", "full_vanguard_plus_buzzer", "full_vanguard_plus_full_voice",
              "full_vanguard_plus_eye"):
        print("%-30s net %+6.1f g  margin %.3f" % (k, m[k]["net_g"], m[k]["margin"]))
    for w in r["warnings"]:
        print("warning: " + w)
    print("FAIL: " + ", ".join(r["fails"]) if r["fails"] else "all checks pass")


if __name__ == "__main__":
    sys.exit(main("--quick" in sys.argv))
