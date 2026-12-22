"""Build the round-two concepts with round one's builder (../build.py), plus what round two adds:
the keep-zone proof of the keel and deck, and the "new material only" solids the static checks use.

    uv run --python 3.12 --with cadquery --with fonttools --with shapely python build2.py <out> d e f
"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)                     # round two's concept_<x>.py before round one's

import cadquery as cq  # noqa: E402

import build  # noqa: E402
import hull  # noqa: E402
from geo import Part  # noqa: E402


def replaced():
    """The Fusion parts the keel and deck replace: printed mass by the same estimate as every
    concept part (four walls, 40 % infill), and centre of mass."""
    out = {}
    for name in ("chassis", "deck"):
        s = hull.load(name)
        p = Part(name, s, "print_white_petg", "", "")
        out[name] = [round(p.mass_g(), 1), [round(v, 1) for v in cq.Shape.centerOfMass(s).toTuple()]]
    return out


def proof(out):
    keel, deck = hull.keel(), hull.deck()
    res = dict(keel=hull.keep_proof(keel, hull.load("chassis"), hull.keep_zones()),
               deck=hull.keep_proof(deck, hull.load("deck"), hull.deck_zones()))
    res["all_same"] = all(v["same"] for part in ("keel", "deck") for v in res[part].values())
    json.dump(res, open(os.path.join(out, "keep_proof.json"), "w"), indent=1)
    keel_new, deck_new = hull.added()
    new = cq.Assembly(name="new_material")
    new.add(cq.Workplane().add(keel_new), name="keel_new")
    new.add(cq.Workplane().add(deck_new), name="deck_new")
    new.save(os.path.join(out, "new_material.step"))
    print("keep proof: %d zones, all identical: %s" % (len(res["keel"]) + len(res["deck"]), res["all_same"]))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    rep = replaced()
    print("replaced:", rep)
    for k in sys.argv[2:]:
        if k == "proof":
            proof(out)
            continue
        mod = importlib.import_module("concept_" + k)
        if k in "def":
            mod.REPLACES = rep
        build.build(k, out)
