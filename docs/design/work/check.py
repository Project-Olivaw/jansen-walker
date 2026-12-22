"""Check one concept against the real mechanism.

    python check.py <walker mesh dir> <concept mesh dir> <concept json> <out json>

* Swept clearance: the legs (every member, bearing, spacer, screw and washer) are moved through a
  full crank turn in 3 degree steps (pose.py, sim/linkage.py) and the smallest distance from any
  leg surface to any concept part is found. Both surfaces are sampled at 0.8 mm; every pair closer
  than 8 mm is measured again exactly (point to triangle), so the error is under about 0.4 mm.
* Static parts: tray, motors, chains, posts and the bought boards, switch and battery.
* Camera field of view: a 70 x 55 degree frustum from the concept's eye, looking forward.
* Mass, centre of mass and the torque margin from sim/report.py with the added mass.
"""
import copy
import json
import math
import sys

import numpy as np
import pyvista as pv
from scipy.spatial import cKDTree

import pose
from linkage import analyse
from report import torque_report

STEP_DEG, SPACING, NEAR = 3, 0.8, 8.0
FOV_H, FOV_V = 35.0, 27.5
BASE_G, BASE_COM = 824.0, np.array([0.1, 0.0, -11.7])    # hardware/cad/CAD_REPORT.md, sim/report.py
OLD_BATTERY_Z = -47.0 + 10.5                                # centre of the pack in the tray


def sample(mesh, spacing=SPACING, seed=1):
    """Points on a surface, about one per spacing^2, plus every vertex."""
    m = mesh.extract_surface().triangulate()
    tri = m.faces.reshape(-1, 4)[:, 1:]
    p = m.points
    a, b, c = p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = np.maximum(1, np.round(area / spacing ** 2)).astype(int)
    idx = np.repeat(np.arange(len(tri)), n)
    r = np.random.default_rng(seed).random((len(idx), 2))
    flip = r.sum(1) > 1
    r[flip] = 1 - r[flip]
    pts = a[idx] + r[:, :1] * (b[idx] - a[idx]) + r[:, 1:] * (c[idx] - a[idx])
    return np.vstack([pts, p])


def exact(points, mesh):
    """Unsigned distance from points to a closed surface."""
    cloud = pv.PolyData(points)
    return np.abs(cloud.compute_implicit_distance(mesh.extract_surface().triangulate())["implicit_distance"])


def load_concept(meshdir, info):
    names = {p["name"] for p in info["parts"]}
    allm = pose.load_walker(meshdir)
    printed = {n: m for n, m in allm.items() if n.split("/")[0] in names}
    bought = {n: m for n, m in allm.items() if n not in printed}
    return printed, bought


def swept(walker, printed):
    legs = {n: m for n, m in walker.items() if pose.member_of(n)}
    base = {n: sample(m) for n, m in legs.items()}
    cnames = list(printed)
    cpts = [sample(printed[n]) for n in cnames]
    owner = np.concatenate([np.full(len(p), i) for i, p in enumerate(cpts)])
    cpts = np.vstack(cpts)
    tree = cKDTree(cpts)
    lo, hi = cpts.min(0) - NEAR, cpts.max(0) + NEAR
    best = dict(gap=math.inf)
    per_pose, coarse = [], (math.inf, None)
    for t in range(0, 360, STEP_DEG):
        M = pose.matrices(walker, float(t))
        meshes = {n: legs[n].transform(M[n], inplace=False) for n in legs}
        meshes.update(pose.leg_hardware(float(t)))
        pts, tags = [], []
        for n, m in meshes.items():
            q = base[n] @ M[n][:3, :3].T + M[n][:3, 3] if n in base else sample(m)
            pts.append(q)
            tags += [n] * len(q)
        pts, tags = np.vstack(pts), np.array(tags)
        keep = np.all((pts > lo) & (pts < hi), axis=1)
        gap_t = math.inf
        if keep.any():
            d, i = tree.query(pts[keep])
            j0 = int(np.argmin(d))
            if d[j0] < coarse[0]:
                coarse = (float(d[j0]), dict(gap=round(float(d[j0]), 1), crank_deg=t, leg_part=tags[keep][j0],
                                             concept_part=cnames[owner[i[j0]]],
                                             at=[round(v, 1) for v in pts[keep][j0]], exact=False))
            near = d < NEAR
            lp, lt, own = pts[keep][near], tags[keep][near], owner[i[near]]
            for k in np.unique(own):                       # leg points to the concept surfaces
                sel = own == k
                e = exact(lp[sel], printed[cnames[k]])
                j = int(np.argmin(e))
                if e[j] < gap_t:
                    gap_t = float(e[j])
                    hit = (lt[sel][j], cnames[k], lp[sel][j])
            ltree = cKDTree(pts)                            # concept points to the leg surfaces
            d2, i2 = ltree.query(cpts)
            near2 = d2 < NEAR
            for n in np.unique(tags[i2[near2]]):
                sel = near2.copy()
                sel[near2] = tags[i2[near2]] == n
                e = exact(cpts[sel], meshes[n])
                j = int(np.argmin(e))
                if e[j] < gap_t:
                    gap_t = float(e[j])
                    hit = (n, cnames[owner[np.flatnonzero(sel)[j]]], cpts[sel][j])
        per_pose.append(round(gap_t, 2) if gap_t < math.inf else None)
        if gap_t < best["gap"]:
            best = dict(gap=round(gap_t, 2), crank_deg=t, leg_part=hit[0], concept_part=hit[1],
                        at=[round(v, 1) for v in hit[2]])
    if best["gap"] == math.inf:              # nothing within NEAR: report the sampled distance
        best = coarse[1] if coarse[1] else dict(gap=999.0, crank_deg=0, leg_part="-", concept_part="-",
                                                 at=[0, 0, 0], exact=False)
    best["per_pose"] = per_pose
    return best


def statics(walker, printed, bought, skip=("deck_", "chassis_")):
    """Nearest fixed part to every concept part. The deck and the tub are left out: the concepts
    stand on them, so their gap is zero by design."""
    others = {n: m for n, m in walker.items() if not pose.member_of(n) and not n.startswith(skip)}
    others.update(bought)
    trees = {n: (cKDTree(sample(m, 1.0)), m) for n, m in others.items()}
    rows = []
    for cn, cm in printed.items():
        cp = sample(cm, 1.0)
        best = (math.inf, None)
        for n, (tr, m) in trees.items():
            d, _ = tr.query(cp, distance_upper_bound=NEAR)
            if np.isfinite(d).any():
                e = exact(cp[np.isfinite(d)], m).min()
                if e < best[0]:
                    best = (float(e), n)
        rows.append(dict(part=cn, nearest=best[1], gap=None if best[1] is None else round(best[0], 2)))
    return rows


def fov(walker, printed, eye):
    if not eye:
        return None
    eye = np.array(eye)
    legs = {n: m for n, m in walker.items() if pose.member_of(n)}
    base = {n: sample(m, 1.5) for n, m in legs.items()}
    others = np.vstack([sample(m, 1.5) for n, m in printed.items()
                        if not any(k in n for k in ("eye", "lens", "bezel", "head", "pod"))] or [np.zeros((0, 3))])
    worst = dict(inside=0, nearest_h=180.0, nearest_v=180.0)
    for t in range(0, 360, 6):
        M = pose.matrices(walker, float(t))
        pts = np.vstack([base[n] @ M[n][:3, :3].T + M[n][:3, 3] for n in base] + [others])
        d = pts - eye
        ahead = d[:, 0] > 2.0
        h = np.degrees(np.arctan2(np.abs(d[ahead, 1]), d[ahead, 0]))
        v = np.degrees(np.arctan2(np.abs(d[ahead, 2]), d[ahead, 0]))
        inside = int(((h < FOV_H) & (v < FOV_V)).sum())
        worst["inside"] = max(worst["inside"], inside)
        if (v < FOV_V).any():
            worst["nearest_h"] = min(worst["nearest_h"], float(h[v < FOV_V].min()))
        if (h < FOV_H).any():
            worst["nearest_v"] = min(worst["nearest_v"], float(v[h < FOV_H].min()))
    worst.update(fov_deg=[2 * FOV_H, 2 * FOV_V], eye=eye.round(1).tolist())
    return {k: (round(v, 1) if isinstance(v, float) else v) for k, v in worst.items()}


def mass(info):
    added = sum(p["mass_g"] for p in info["parts"])
    moment = sum(p["mass_g"] * np.array(p["com"]) for p in info["parts"])
    removed = 0.0
    for name, (g, com) in info.get("replaces", {}).items():
        removed += g
        moment = moment - g * np.array(com)
    total = BASE_G + added - removed
    com = (BASE_G * BASE_COM + moment) / total
    bz = info.get("battery_z", -47.0) + 10.5                    # library pack is 21 mm tall
    bx = info.get("battery_x", 0.0)                             # pack moved along the tray
    com = com + np.array([175.0 * bx / total, 0, 175.0 * (bz - OLD_BATTERY_Z) / total])
    params = pose.load_params()
    p2 = copy.deepcopy(params)
    p2["mass"]["printed_g"] += added - removed
    slope = analyse(pose.LINKS, 180.0).peak_lift_slope_mm_per_rad
    before = torque_report(params, slope)["margin"]
    after = torque_report(p2, slope)["margin"]
    ground = 100.8                                                # axle above the ground
    return dict(added_g=round(added, 1), removed_g=round(removed, 1), total_g=round(total, 1),
                com=com.round(1).tolist(), com_shift=(com - BASE_COM).round(1).tolist(),
                com_height_mm=round(ground + com[2], 1), margin_before=round(before, 3),
                margin_after=round(after, 3), max_added_for_1_3=round(BASE_G * before / 1.3 - BASE_G, 0))


if __name__ == "__main__":
    wdir, cdir, cjson, out = sys.argv[1:5]
    info = json.load(open(cjson))
    gone = tuple(info.get("replaces", {}))
    walker = {n: m for n, m in pose.load_walker(wdir).items() if not (gone and n.startswith(gone))}
    printed, bought = load_concept(cdir, info)
    if "--statics" in sys.argv:                 # only the static check, printed
        for r in statics(walker, printed, bought):
            print(r)
        sys.exit(0)
    res = dict(key=info["key"], mass=mass(info), swept=swept(walker, printed),
               statics=statics(walker, printed, bought), fov=fov(walker, printed, info.get("eye")))
    json.dump(res, open(out, "w"), indent=1)
    s = res["swept"]
    print("%s: swept gap %.2f mm at crank %d (%s to %s); margin %.3f -> %.3f; +%.0f g" % (
        info["key"], s["gap"], s["crank_deg"], s["leg_part"], s["concept_part"],
        res["mass"]["margin_before"], res["mass"]["margin_after"], res["mass"]["added_g"]))
