"""Build the shell concepts as CadQuery massing models.

    uv run --python 3.12 --with cadquery python build.py <out dir> a b c

For each concept: <out>/concept_<x>.step (its printed parts plus the bought parts from the
olivaw-makerkit library, placed as docs/manual/tools/hardware.py places the boards) and
<out>/concept_<x>.json (mass, centre of mass, print size, spool and orientation of every part).
Nothing in hardware/ is read for writing or changed.
"""
import importlib
import json
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
KIT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "olivaw-makerkit", "kit", "cad"))
sys.path.insert(0, KIT)
import olivaw_parts as op  # noqa: E402

import geo  # noqa: E402

BED = (200.0, 200.0, 220.0)


def bought(battery_z=-47.0, battery_x=0.0):
    """Boards, switch and battery where the walker carries them (docs/manual/tools/hardware.py)."""
    return [
        ("pcb_l298n_1", op.get("l298n"), op.loc(2.0, 0.0, 25.0)),
        ("pcb_esp32_1", op.get("esp32_devkit_v1"), op.loc(53.5, 0.0, 28.6, rx=180)),
        ("pcb_buck_1", op.get("mp1584en"), op.loc(-45.5, 0.0, 24.0)),
        ("ref_switch_1", op.get("rocker_switch"), op.loc(geo.SWITCH["x"], geo.SWITCH["y"], geo.DECK_TOP, rz=90)),
        ("bat_pack_1", op.get("lipo_3s_2200"), op.loc(battery_x, 0.0, battery_z, rz=180)),
    ]


def fits(box):
    a, b, c = sorted(box[:2], reverse=True) + [box[2]]
    return a <= BED[0] and b <= BED[1] and c <= BED[2]


def build(key, out):
    mod = importlib.import_module("concept_" + key)
    parts = mod.build()
    assy = cq.Assembly(name="concept_" + key)
    rows = []
    for p in parts:
        assy.add(cq.Workplane().add(p.shape), name=p.name)
        com = cq.Shape.centerOfMass(p.shape)
        pb = p.print_box()
        rows.append(dict(name=p.name, spool=p.spool, colour=p.render_colour(),
                         spool_label=geo.SPOOLS[p.spool][0], role=p.role, orient=p.orient,
                         note=p.note, mass_g=round(p.mass_g(), 1),
                         volume_cm3=round(p.shape.Volume() / 1000, 2),
                         com=[round(v, 1) for v in com.toTuple()], print_box=pb, fits_bed=fits(pb)))
    battery_z = getattr(mod, "BATTERY_Z", -47.0)
    battery_x = getattr(mod, "BATTERY_X", 0.0)          # a spacer at the tray's front wall moves it back
    for name, part, at in bought(battery_z, battery_x):
        assy.add(part.assembly(name, at))
    step = os.path.join(out, "concept_%s.step" % key)
    assy.save(step)
    info = dict(key=key, title=mod.TITLE, idea=mod.IDEA, eye=list(getattr(mod, "EYE", ())),
                replaces=getattr(mod, "REPLACES", {}), battery_z=battery_z, battery_x=battery_x, parts=rows,
                added_g=round(sum(r["mass_g"] for r in rows), 1))
    json.dump(info, open(os.path.join(out, "concept_%s.json" % key), "w"), indent=1)
    print("%s  %d parts  %.1f g printed" % (key, len(rows), info["added_g"]))
    for r in rows:
        print("   %-18s %6.1f g  print %s %s" % (r["name"], r["mass_g"], r["print_box"],
                                                "" if r["fits_bed"] else "DOES NOT FIT"))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in sys.argv[2:]:
        build(k, out)
