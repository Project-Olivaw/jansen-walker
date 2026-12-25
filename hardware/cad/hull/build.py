"""Write the hull's print and CAD files. Run from the repository root:

    uv run --python 3.12 --with cadquery --with fonttools --with shapely python hardware/cad/hull/build.py

* hardware/cad/step/1-body/hull_<piece>.step: every printed piece in the robot frame.
* hardware/cad/stl/1-body/hull_<piece>.stl: the same piece in its print orientation, on the bed.
* hardware/cad/step/1-body/hull_assembly.step: every piece of the base hull in place, robot frame,
  one named body per piece (the optional voice pieces and the display are left out: nothing
  depends on them; the blank eye lens is in).
* hardware/cad/hull/replaces.txt: the Fusion bodies the hull replaces.
* hardware/cad/hull/pieces.json: spool, role, print orientation, size and grams of every piece.
* hardware/cad/model/walker-assembly-hull.step (with --manual): the Fusion assembly
  (model/walker-assembly.step) with the chassis and the deck taken out and the hull put in, for the
  manual's pictures until Fusion imports the hull itself.
* --only <piece>: write the STEP and STL of that piece alone, and the assembly (cad/seats.sh: the keel).
* --render <dir> [--with eye,buzzer,box,full]: robot-frame STLs of the walker and the hull with an
  index.json of colours, for the Blender renders, with the optional pieces named.
"""
import json
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402
import pieces as P  # noqa: E402

REPLACES = ("chassis", "deck")
# Parts of the Fusion assembly to drop: the bodies the hull replaces, and the hull itself once Fusion
# imports it (model/walker-assembly.step then holds hull_* bodies too; counting them twice is wrong).
DROP = REPLACES + ("hull",)
TOL, ANG = 0.02, 0.1
FINE = {"hull_keel": (0.005, 0.05)}     # its bearing seats: facets that take less than 0.01 mm off the hole


def rel(p):
    return os.path.relpath(p, K.ROOT)


def export(pcs, only=None):
    os.makedirs(K.STEP_OUT, exist_ok=True)
    os.makedirs(K.STL_OUT, exist_ok=True)
    rows = []
    for p in pcs:
        if p.bought:
            continue
        step = os.path.join(K.STEP_OUT, p.name + ".step")
        stl = os.path.join(K.STL_OUT, p.name + ".stl")
        pr = p.printed()
        if only in (None, p.name):
            tol, ang = FINE.get(p.name, (TOL, ANG))
            cq.exporters.export(p.shape, step, opt={"write_pcurves": False})      # a third of the size
            cq.exporters.export(pr, stl, tolerance=tol, angularTolerance=ang)
        b = pr.BoundingBox()
        rows.append(dict(name=p.name, spool=p.spool, material=K.SPOOLS[p.spool][0], colour=K.SPOOLS[p.spool][2],
                         role=p.role, orientation=p.orient, qty=p.qty, optional=p.optional, option=p.option,
                         group=p.group,
                         swap=p.swap, grams=round(p.mass_g(), 1),
                         print_size_mm=[round(b.xlen, 1), round(b.ylen, 1), round(b.zlen, 1)],
                         step=rel(step), stl=rel(stl)))
    for p in pcs:
        if p.bought:
            rows.append(dict(name=p.name, bought=True, role=p.role, grams=p.grams, optional=p.optional,
                             option=p.option))
    return rows


def assembly(pcs):
    a = cq.Assembly(name="hull")
    for p in pcs:
        if p.bought or p.optional:
            continue
        a.add(p.shape, name=p.name, color=cq.Color(*_rgb(p.spool)))
    path = os.path.join(K.STEP_OUT, "hull_assembly.step")
    a.export(path, "STEP", write_pcurves=False)
    return path


def _rgb(spool):
    return {"white": (0.95, 0.94, 0.91), "black": (0.12, 0.12, 0.12), "black_pla": (0.12, 0.12, 0.12),
            "orange": (0.94, 0.45, 0.13), "ice": (0.62, 0.83, 0.90), "yellow": (0.96, 0.77, 0.0),
            "tpu": (0.1, 0.1, 0.1)}[spool]


def fusion_parts():
    """The Fusion assembly's leaf parts: (name, shape, location), names as step2mesh gives them."""
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDF import TDF_Label
    from OCP.TDocStd import TDocStd_Document
    from OCP.TopLoc import TopLoc_Location
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    try:
        from OCP.TDF import TDF_LabelSequence
    except ImportError:                                    # newer OCP
        from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence

    def name(lab):
        n = TDataStd_Name()
        return n.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), n) else "?"

    doc = TDocStd_Document(TCollection_ExtendedString("x"))
    r = STEPCAFControl_Reader()
    r.SetNameMode(True)
    assert r.ReadFile(os.path.join(K.ROOT, "hardware/cad/model/walker-assembly.step")) == IFSelect_RetDone
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    out, shapes = [], {}

    def walk(label, loc, path):
        if st.IsReference_s(label):
            ref = TDF_Label()
            st.GetReferredShape_s(label, ref)
            nm = name(label)
            if nm in ("?", "") or nm.isdigit():
                nm = name(ref)
            walk_def(ref, loc.Multiplied(st.GetLocation_s(label)), path + [nm])
        else:
            walk_def(label, loc, path + [name(label)])

    def walk_def(label, loc, path):
        if st.IsAssembly_s(label):
            seq = TDF_LabelSequence()
            st.GetComponents_s(label, seq)
            for i in range(1, seq.Length() + 1):
                walk(seq.Value(i), loc, path)
        else:
            key = label.Tag()                               # one shape object per Fusion product: the
            if key not in shapes:                           # STEP writer shares it between instances
                shapes[key] = cq.Shape.cast(st.GetShape_s(label))
            out.append(("/".join(path[1:]).replace(":", "_"), shapes[key], cq.Location(loc)))

    roots = TDF_LabelSequence()
    st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location(), [])
    return out


def manual_step(pcs):
    a = cq.Assembly(name="walker")
    for n, s, loc in fusion_parts():
        if not n.startswith(DROP):
            a.add(s, name=n, loc=loc)
    for p in pcs:
        if not (p.bought or p.optional):
            a.add(p.shape, name=p.name)
    path = os.path.join(K.ROOT, "hardware/cad/model/walker-assembly-hull.step")
    a.export(path, "STEP", write_pcurves=False)
    return path


def render_meshes(pcs, out, options=()):
    """Robot-frame STLs and index.json (file -> colour key) for render_blender.py, with the optional
    pieces named in options (buzzer, box, full, eye)."""
    os.makedirs(out, exist_ok=True)
    idx = []
    for n, s0, loc in fusion_parts():
        if n.startswith(DROP):
            continue
        s = s0.moved(loc)
        key = ("orange" if n.startswith(("bar_", "upper_", "lower_", "crank")) else
               "tpu" if n.startswith("foot_pad") else "metal" if n.startswith(("brg_", "chain_", "tt_shaft", "pin_"))
               else "gold" if n.startswith("tt_motor") else "black")
        fn = n.replace("/", "__") + ".stl"
        cq.exporters.export(s, os.path.join(out, fn), tolerance=0.05, angularTolerance=0.2)
        idx.append(dict(name=n, file=fn, color=key))
    for p in pcs:
        if (p.optional and p.option not in options) or (p.option == "blank" and "eye" in options):
            continue
        for i, (s, spool) in enumerate(p.render):
            fn = "%s_%d.stl" % (p.name, i)
            cq.exporters.export(s, os.path.join(out, fn), tolerance=0.03, angularTolerance=0.15)
            idx.append(dict(name=p.name, file=fn, color=K.SPOOLS[spool][3] if spool in K.SPOOLS else spool))
    json.dump(idx, open(os.path.join(out, "index.json"), "w"), indent=1)
    return idx


def main(argv):
    pcs = P.build()
    if "--render" in argv:
        opts = argv[argv.index("--with") + 1].split(",") if "--with" in argv else ()
        render_meshes(pcs, argv[argv.index("--render") + 1], opts)
        return
    only = argv[argv.index("--only") + 1] if "--only" in argv else None
    if only and only not in [p.name for p in pcs]:
        sys.exit("no piece called " + only)
    rows = export(pcs, only)
    print("wrote", only or "%d pieces" % len([r for r in rows if not r.get("bought")]), "and", rel(assembly(pcs)))
    open(os.path.join(HERE, "replaces.txt"), "w").write("\n".join(REPLACES) + "\n")
    json.dump(dict(name=K.NAME, model=list(K.MODEL_ROWS), replaces=list(REPLACES), pieces=rows),
              open(os.path.join(HERE, "pieces.json"), "w"), indent=1)
    if "--manual" in argv:
        print("wrote", rel(manual_step(pcs)))


if __name__ == "__main__":
    main(sys.argv[1:])
