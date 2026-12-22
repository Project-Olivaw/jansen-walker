"""Check one round-two concept against the real mechanism (round one's check.py, plus what the new
structural keel needs).

    python check2.py quick <out dir> <key>     mass, balance and a 1 mm voxel clearance (minutes)
    python check2.py full  <out dir> <key>     everything below, written to <out>/check_<key>.json

* Legs, swept through a full turn (check.swept: 120 crank angles, exact distances under 8 mm),
  against every armour part and the material the keel and deck add to the Fusion parts. What the
  keel keeps of the chassis is the Fusion geometry (its crank faces sit 0.5 mm from the cranks and
  its post seats hold the posts, by design) and is proven identical instead (hull.keep_proof).
* Chains: the smallest distance from either chain to any new material. The keel's kept chain
  reliefs are the Fusion ones (1.4 mm, by design) and are left out: only material that did not
  exist before is measured (the keel minus the chassis, the deck minus the deck, every armour part).
* Fixed parts (boards, switch, battery, motors, posts, tray) against the armour and the new
  material, as check.statics.
* Mass, centre of mass, torque margin (sim/report.py), the camera field of view, and the stance
  (also without the optional voice and with the buzzer only, see voice.py):
  the walker stands on two diagonal feet for most of the turn, so the centre of mass must stay
  within about 1 mm of the line between them (stance.py).
"""
import json
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import check  # noqa: E402
import pose  # noqa: E402
import stance  # noqa: E402

STRUCT = ("_keel", "_deck")


def load(out, key):
    info = json.load(open(os.path.join(out, "concept_%s.json" % key)))
    gone = tuple(info.get("replaces", {}))
    walker = {n: m for n, m in pose.load_walker(os.path.join(out, "mesh")).items()
              if not (gone and n.startswith(gone))}
    printed, bought = check.load_concept(os.path.join(out, "mesh_" + key), info)
    return info, walker, printed, bought


def new_material(out, printed):
    """The armour as it is, the keel and deck replaced by what they add to the Fusion parts."""
    res = {n: m for n, m in printed.items() if not n.split("/")[0].endswith(STRUCT)}
    p = os.path.join(out, "mesh_new")
    if os.path.isdir(p):
        res.update({"new:" + n: m for n, m in pose.load_walker(p).items()})
    return res


def voxel_gap(out, printed):
    """Smallest distance from any printed surface to the swept leg cells (1 mm cells, minus their
    half diagonal): a quick, slightly pessimistic stand-in for the exact sweep."""
    cells = np.load(os.path.join(out, "envelope.npz"))["cells"] + 0.5
    tree = cKDTree(cells)
    rows = []
    for n, m in printed.items():
        d, i = tree.query(check.sample(m, 1.0))
        j = int(np.argmin(d))
        rows.append((round(float(d[j]) - 0.87, 1), n, cells[i[j]].round(1).tolist()))
    return sorted(rows)[:6]


def chain_gap(walker, parts):
    chains = np.vstack([check.sample(m, 0.6) for n, m in walker.items() if n.startswith(("chain_link", "chain_pin"))])
    tree = cKDTree(chains)
    best = (np.inf, None)
    for n, m in parts.items():
        d, _ = tree.query(check.sample(m, 0.6))
        if d.min() < best[0]:
            best = (float(d.min()), n)
    return dict(gap=round(best[0], 1), part=best[1])


def variants(info, walker):
    """Mass, balance and the battery shift that centres the mass, without the optional voice, with
    the buzzer only and with the whole voice (buzzer, speaker box, amplifier)."""
    out = {}
    for name, drop in (("no_voice", "_voice_"), ("buzzer_only", ("_voice_box", "_voice_speaker", "_voice_amp")),
                       ("full_voice", None)):
        keep = [p for p in info["parts"] if drop is None or not any(d in p["name"] for d in
                                                                    ((drop,) if isinstance(drop, str) else drop))]
        m = check.mass(dict(info, parts=keep))
        bx = info.get("battery_x", 0.0) - m["com"][0] * m["total_g"] / 175.0
        out[name] = dict(net_g=round(m["added_g"] - m["removed_g"], 1), margin=m["margin_after"], com=m["com"],
                         stance_mm=stance.stance(walker, m["com"])["worst_margin_mm"],
                         battery_x_to_centre=round(bx, 1))
    return out


def main(mode, out, key):
    info, walker, printed, bought = load(out, key)
    res = dict(key=key, mass=check.mass(info))
    res["stance"] = stance.stance(walker, res["mass"]["com"])
    if any("_voice_" in p["name"] for p in info["parts"]):
        res["voice"] = variants(info, walker)
    if mode == "quick":
        res["voxel_gap"] = voxel_gap(out, printed)
        print(json.dumps(res, indent=1))
        return
    newm = new_material(out, printed) if info.get("replaces") else printed
    res["swept"] = check.swept(walker, newm)
    res["chain"] = chain_gap(walker, newm)
    res["statics"] = check.statics(walker, newm, bought)
    res["fov"] = check.fov(walker, printed, info.get("eye"))
    proof = os.path.join(out, "keep_proof.json")
    if info.get("replaces") and os.path.exists(proof):
        res["keep_proof_all_same"] = json.load(open(proof))["all_same"]
    json.dump(res, open(os.path.join(out, "check_%s.json" % key), "w"), indent=1)
    s, m = res["swept"], res["mass"]
    print("%s: legs %.2f mm at crank %d (%s to %s); chains %.1f mm (%s); margin %.3f -> %.3f; %+.0f g net; "
          "stance %.1f mm" % (key, s["gap"], s["crank_deg"], s["leg_part"], s["concept_part"], res["chain"]["gap"],
                               res["chain"]["part"], m["margin_before"], m["margin_after"],
                               m["added_g"] - m["removed_g"], res["stance"]["worst_margin_mm"]))


if __name__ == "__main__":
    main(*sys.argv[1:4])
