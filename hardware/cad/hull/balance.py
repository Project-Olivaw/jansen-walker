"""Mass, centre of mass, torque margin and stance of every build of the hull (the base hull, the
voice options, the display with or without its ballast), for check.py.

The margin is sim/report.py torque_report() with the printed grams changed; the stance is round
two's stance.py (the centre of mass within the feet at every crank angle). The removed Fusion
chassis and deck come off at their own centres of mass. Each build gets the battery spacer (0, 1
or 2 mm: the pack has 1 mm of play at each end of the tray) that stands it best, and a build with
the ballast gets the smallest that stands it at least STANCE_OK.
"""
import copy
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402
import keel  # noqa: E402
import pieces as P  # noqa: E402

WORK = os.path.join(K.ROOT, "docs", "design", "work")
sys.path[:0] = [WORK, os.path.join(WORK, "round2"), os.path.join(K.ROOT, "sim")]
import pose  # noqa: E402
import stance as st  # noqa: E402
from linkage import analyse  # noqa: E402
from report import torque_report  # noqa: E402

E_VANGUARD = dict(net_g=97.8, margin=1.356, source="docs/design/2026-12-redesign.md, round two, concept E")


def masses(pcs):
    rows = []
    for p in pcs:
        g = p.mass_g()
        c = p.shape.Center() if p.bought else cqcentre(p.shape)
        rows.append(dict(name=p.name, spool=p.spool, g=round(g, 2), com=[round(v, 1) for v in c],
                         option=P.option_class(p)))
    return rows


def cqcentre(s):
    import cadquery as cq
    c = cq.Shape.centerOfMass(s)
    return (c.x, c.y, c.z)


def balance(rows, replaced, extra, battery_x):
    """Total mass, centre of mass and margin for a list of added parts."""
    params = pose.load_params()
    added = sum(r["g"] for r in rows) + sum(g for g, _ in extra)
    moment = sum(r["g"] * np.array(r["com"]) for r in rows) + sum(g * np.array(c) for g, c in extra)
    removed = sum(g for g, _ in replaced.values())
    moment = moment - sum(g * np.array(c) for g, c in replaced.values())
    total = K.BASE_G + added - removed
    com = (K.BASE_G * np.array(K.BASE_COM) + moment) / total + np.array([K.BATTERY_G * battery_x / total, 0, 0])
    p2 = copy.deepcopy(params)
    p2["mass"]["printed_g"] += added - removed
    slope = analyse(pose.LINKS, 180.0).peak_lift_slope_mm_per_rad
    return dict(net_g=round(added - removed, 1), total_g=round(total, 1), com=com.round(2).tolist(),
                margin=round(torque_report(p2, slope)["margin"], 3),
                margin_today=round(torque_report(params, slope)["margin"], 3))


VARIANTS = {"no_voice": (), "buzzer": ("buzzer",), "full_voice": ("buzzer", "box", "full"),
            "speaker_only": ("box", "full"), "eye": ("eye",), "eye_buzzer": ("eye", "buzzer"),
            "eye_ballast": ("eye", "box", "ballast"), "eye_buzzer_ballast": ("eye", "buzzer", "box", "ballast"),
            "eye_full_voice": ("eye", "buzzer", "box", "full")}
STANCE_OK = 0.2     # mm: what a ballast is sized for


def _build(sel, replaced, extra, sp, t, walker):
    spacer = [(sp["g"] * t / 2.0, (54.0 - t / 2.0, 0.0, sp["com"][2]))] if t else []
    b = balance(sel, replaced, extra + spacer, 1.0 - t)
    b["stance_mm"] = st.stance(walker, b["com"])["worst_margin_mm"] if walker else 0.0
    b.update(spacer_mm=t, pack_x_mm=1.0 - t)
    return b


def mass_table(rows, walker):
    """Every build (the base hull, with the voice options, with the display), each with the battery
    spacer (0, 1 or 2 mm) that gives it the best stance."""
    replaced = {}
    for name in ("chassis", "deck"):
        s = keel.load(name)
        replaced[name] = (P.Piece(name, s, "black", "", "").mass_g(), cqcentre(s))
    sp = next(r for r in rows if r["name"] == "hull_battery_spacer")           # built 2 mm thick
    out = {}
    for key, opts in VARIANTS.items():
        sel = [r for r in rows if r["name"] != "hull_battery_spacer" and
               (r["option"] is None or r["option"] in opts or (r["option"] == "blank" and "eye" not in opts))]
        extra = [(K.HARDWARE_G, K.HARDWARE_AT)] + [(K.LEADS_G[o], K.LEADS_AT[o]) for o in opts if o in K.LEADS_G]
        best = None
        grams = [K.BALLAST_STEP_G * i for i in range(1, int(K.BALLAST_MAX_G / K.BALLAST_STEP_G) + 1)] \
            if "ballast" in opts else [0.0]
        for bg in grams:
            best = None
            for t in K.SPACER_T:
                b = _build(sel, replaced, extra + ([(bg, K.BALLAST_AT)] if bg else []), sp, t, walker)
                b.update(options=list(opts), ballast_g=bg)
                if best is None or (b["stance_mm"], -abs(b["com"][0])) > (best["stance_mm"], -abs(best["com"][0])):
                    best = b
            if best["stance_mm"] >= STANCE_OK:
                break
        out[key] = best
    m0 = out["no_voice"]["margin_today"]
    v = E_VANGUARD
    out["full_vanguard_round2"] = dict(net_g=v["net_g"], margin=v["margin"], source=v["source"])
    for k, extra in (("full_vanguard_plus_buzzer", 4.0), ("full_vanguard_plus_full_voice", 21.0),
                     ("full_vanguard_plus_eye", 9.0)):
        out[k] = dict(net_g=v["net_g"] + extra, margin=round(m0 * 824.0 / (824.0 + v["net_g"] + extra), 3),
                      note="margin scaled as 1/mass from round two's figure")
    out["replaced"] = {k: dict(g=round(g, 1), com=[round(c, 1) for c in cc]) for k, (g, cc) in replaced.items()}
    return out
