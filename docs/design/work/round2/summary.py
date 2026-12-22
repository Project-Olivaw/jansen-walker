"""One markdown table of the round-two checks, from the files run.sh leaves in its scratch folder.

    python summary.py <out dir> d e f            the checks, one row per concept
    python summary.py <out dir> parts d          the parts of one concept: spool, orientation, size, mass
"""
import json
import os
import sys


def row(out, key):
    info = json.load(open(os.path.join(out, "concept_%s.json" % key)))
    c = json.load(open(os.path.join(out, "check_%s.json" % key)))
    m, s = c["mass"], c["swept"]
    statics = c.get("statics") or []
    worst = min((r["gap"] for r in statics if r.get("gap") is not None), default=None)
    fits = all(p["fits_bed"] for p in info["parts"])
    return ("| %s %s | %+.1f | %.3f | (%.1f, %.1f, %.1f) | %.1f | %.2f | %.1f | %s | %s | %s | %s |" % (
        key.upper(), info["title"], m["added_g"] - m["removed_g"], m["margin_after"], *m["com"],
        c["stance"]["worst_margin_mm"], s["gap"], c["chain"]["gap"],
        "-" if worst is None else "%.1f" % worst, c["fov"].get("inside", "-"),
        "yes" if fits else "NO", c.get("keep_proof_all_same", "-")))


def parts(out, key):
    info = json.load(open(os.path.join(out, "concept_%s.json" % key)))
    print("| Part | Spool | What it is | Prints | Size (mm) | Mass (g) |")
    print("|---|---|---|---|---|---|")
    for p in info["parts"]:
        size = " x ".join("%.0f" % v for v in p["print_box"])
        print("| `%s` | %s | %s | %s | %s%s | %.1f |" % (p["name"], p["spool_label"], p["role"], p["orient"], size,
                                                       "" if p["fits_bed"] else " (does not fit)", p["mass_g"]))


def voice(out, keys):
    print("| Concept | Variant | Net g | Torque margin | CoM x (mm) | Stance mm | Battery x that centres it |")
    print("|---|---|---|---|---|---|---|")
    for k in keys:
        c = json.load(open(os.path.join(out, "check_%s.json" % k)))
        for name, v in c.get("voice", {}).items():
            print("| %s | %s | %+.1f | %.3f | %.1f | %.1f | %.1f |" % (k.upper(), name.replace("_", " "), v["net_g"],
                                                                     v["margin"], v["com"][0], v["stance_mm"],
                                                                     v["battery_x_to_centre"]))


if __name__ == "__main__":
    out = sys.argv[1]
    if sys.argv[2] == "voice":
        voice(out, sys.argv[3:])
        sys.exit(0)
    if sys.argv[2] == "parts":
        parts(out, sys.argv[3])
        sys.exit(0)
    print("| Concept | Net g | Torque margin | CoM (mm) | Stance mm | Legs mm | Chains mm | Fixed parts mm |"
          " FOV hits | Bed | Keep proof |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for k in sys.argv[2:]:
        print(row(out, k))
