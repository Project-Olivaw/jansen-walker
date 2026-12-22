"""The whole walker's print list by colour, and the hardware/print/ folder with the STLs grouped by
colour and bed plate. Run from the repository root after build.py (numpy only):

    uv run --python 3.12 --with numpy python hardware/cad/hull/printlist.py

Reads hardware/cad/stl/print-list.csv (the Fusion parts: drive, chain, legs, feet, test fits),
hardware/cad/hull/pieces.json (the hull) and the STLs themselves (for the grams: walls of 1.6 mm
solid, the rest at 40 % infill, as every estimate in this repository). Writes:

* hardware/print/<n>-<colour>/<plate>/<qty>x_<part>.stl and hardware/print/README.md: what goes on
  each 200 x 200 plate, which way up, the colour swaps, grams per spool;
* hardware/print/print-list.json: the same as data (read by docs and the video's card check).

The chassis and the deck rows of print-list.csv are not printed: hull_keel and hull_deck replace
them (hull/replaces.txt).
"""
import csv
import json
import os
import shutil
import struct

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STL = os.path.join(ROOT, "hardware", "cad", "stl")
OUT = os.path.join(ROOT, "hardware", "print")
BED, GAP, FILL = 200.0, 8.0, 0.62
DENSITY = {"PLA": 1.24, "PETG": 1.27, "TPU": 1.21}
COLOURS = [("white", "1-white", "White", "white ELEGOO PLA+"), ("orange", "2-orange", "Orange", "orange ELEGOO PLA+"),
           ("black", "3-black", "Black", "black PETG and black ELEGOO PLA+"),
           ("iceblue", "4-ice-blue", "Ice blue", "ice blue ELEGOO matte PLA"),
           ("yellow", "5-yellow", "Yellow", "yellow ELEGOO matte PLA"), ("tpu", "6-tpu", "TPU", "black TPU 95A")]
# the Fusion groups by colour (hardware/bom.md, "Printed parts")
FUSION_COLOUR = {"0-test-fits": "black", "1-body": "black", "2-drive": "black", "3-chain": "black", "4-legs": "orange",
                 "5-feet": "tpu"}


def read_stl(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[80:84])[0]
    if 84 + 50 * n == len(data):
        a = np.frombuffer(data[84:], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("c", "<u2")]), count=n)
        return a["v"].astype(float)
    tri, cur = [], []
    for line in data.decode("ascii", "ignore").splitlines():
        s = line.split()
        if s and s[0] == "vertex":
            cur.append([float(v) for v in s[1:4]])
            if len(cur) == 3:
                tri.append(cur)
                cur = []
    return np.array(tri)


def measure(path, material):
    t = read_stl(path)
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    vol = abs(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6.0
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1).sum()
    solid = min(vol, area * 0.8)
    lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
    return DENSITY[material] / 1000.0 * (solid + 0.4 * (vol - solid)), (hi - lo).round(1).tolist()


def rows():
    out = []
    for r in csv.DictReader(open(os.path.join(STL, "print-list.csv"))):
        name = r["file"][:-4]
        if r["folder"] == "1-body" and name in ("chassis", "deck"):
            continue                                            # replaced by the hull
        if name == "chain_link":
            continue                                            # printed as the two 26-link plates
        mat = r["material"].split()[0]
        g, size = measure(os.path.join(STL, r["folder"], r["file"]), mat)
        out.append(dict(part=name, qty=int(r["quantity"]), colour=FUSION_COLOUR[r["folder"]],
                        material=("Black " + mat if FUSION_COLOUR[r["folder"]] == "black" else
                                  "Orange ELEGOO PLA+" if mat == "PLA" else "Black TPU 95A"),
                        orientation=r["orientation"], swap="", grams_each=round(g, 1), size=size,
                        stl=os.path.join(STL, r["folder"], r["file"]), optional=False))
    hull = json.load(open(os.path.join(ROOT, "hardware", "cad", "hull", "pieces.json")))
    for p in hull["pieces"]:
        if p.get("bought"):
            continue
        swap = "at %.1f mm pause, swap to %s for the letters" % (p["swap"][1], p["swap"][0]) if p["swap"] else ""
        out.append(dict(part=p["name"], qty=p["qty"], colour=p["colour"], material=p["material"],
                        orientation=p["orientation"], swap=swap, grams_each=p["grams"], size=p["print_size_mm"],
                        stl=os.path.join(ROOT, p["stl"]), optional=p["optional"]))
    return out


def plates(items):
    """Shelf-free packing by footprint area onto 200 x 200 plates: every part keeps its copies on one
    plate when they fit, biggest first."""
    cap = FILL * BED * BED
    units = []
    for it in sorted(items, key=lambda u: -u["size"][0] * u["size"][1]):
        a = (it["size"][0] + GAP) * (it["size"][1] + GAP)
        n = it["qty"]
        per = max(1, int(cap // a))
        while n > 0:
            k = min(n, per)
            units.append((it, k, a * k))
            n -= k
    out = []
    for it, k, area in units:
        each = area / k
        for pl in out:                                   # the whole group on a plate with room for it
            if pl["area"] + area <= cap and it["material"] == pl["material"]:
                pl["area"] += area
                pl["parts"][it["part"]] = pl["parts"].get(it["part"], 0) + k
                k = 0
                break
        for pl in out:                                   # else fill the gaps copy by copy
            while k and pl["area"] + each <= cap and it["material"] == pl["material"]:
                pl["area"] += each
                pl["parts"][it["part"]] = pl["parts"].get(it["part"], 0) + 1
                k -= 1
        if k:
            out.append(dict(area=each * k, material=it["material"], parts={it["part"]: k}))
    return out


def _g(g):
    return "%.0f" % g if g >= 10 else "%.1f" % g if g >= 0.1 else "under 0.1"


def main():
    items = rows()
    if os.path.isdir(OUT):
        for d in os.listdir(OUT):
            if d[0].isdigit():
                shutil.rmtree(os.path.join(OUT, d))
    os.makedirs(OUT, exist_ok=True)
    by = {it["part"]: it for it in items}
    lines = ["# Print list, by colour and plate", "",
             "Generated by `hardware/cad/hull/printlist.py` from `hardware/cad/stl/print-list.csv` and",
             "`hardware/cad/hull/pieces.json`; do not edit by hand. Every STL is already in its print",
             "orientation. Grams are estimates (1.6 mm walls solid, 40 % infill), nothing here has been",
             "printed or weighed. Plates are a suggestion for a 200 x 200 bed; the slicer may pack them tighter.",
             "The Fusion `chassis` and `deck` are not printed: `hull_keel` and `hull_deck` replace them.", ""]
    data = []
    for key, folder, title, label in COLOURS:
        mine = [it for it in items if it["colour"] == key]
        if not mine:
            continue
        base = [it for it in mine if not it["optional"]]
        grams = sum(it["grams_each"] * it["qty"] for it in base)
        opt = sum(it["grams_each"] * it["qty"] for it in mine if it["optional"])
        lines += ["## %s (%s): %s%s g%s" % (title, label, "about " if grams >= 0.1 else "", _g(grams),
                                                  " (+ %.0f g optional voice)" % opt if opt else ""), ""]
        for i, pl in enumerate(plates(mine), 1):
            name = "plate-%d" % i
            d = os.path.join(OUT, folder, name)
            os.makedirs(d)
            lines += ["**%s/%s** (%s)" % (folder, name, pl["material"]), "",
                      "| Part | Qty | Orientation | Colour swap | g each |", "| --- | --- | --- | --- | --- |"]
            for part, n in pl["parts"].items():
                it = by[part]
                shutil.copyfile(it["stl"], os.path.join(d, "%dx_%s.stl" % (n, part)))
                lines.append("| %s%s | %d | %s | %s | %s |" % (part, " (optional)" if it["optional"] else "", n,
                                                             it["orientation"], it["swap"] or "-", _g(it["grams_each"])))
                data.append(dict(colour=key, plate="%s/%s" % (folder, name), part=part, qty=n, material=it["material"],
                                 orientation=it["orientation"], swap=it["swap"], grams_each=it["grams_each"],
                                 optional=it["optional"]))
            lines.append("")
    total = sum(it["grams_each"] * it["qty"] for it in items if not it["optional"])
    lines += ["Total printed: about %.0f g (%d pieces), without the optional voice." % (
        total, sum(it["qty"] for it in items if not it["optional"])), ""]
    open(os.path.join(OUT, "README.md"), "w").write("\n".join(lines))
    json.dump(dict(total_g=round(total), pieces=sum(it["qty"] for it in items if not it["optional"]), rows=data),
              open(os.path.join(OUT, "print-list.json"), "w"), indent=1)
    print("total %.0f g, %d pieces" % (total, sum(it["qty"] for it in items if not it["optional"])))


if __name__ == "__main__":
    main()
