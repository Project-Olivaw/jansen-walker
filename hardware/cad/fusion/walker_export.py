"""Exports: one STEP and one print-oriented STL per printed part, grouped in folders, plus the
whole assembly and the Fusion archive."""
import math
import os

import adsk.core
import adsk.fusion

import walker_params

# folder -> [(component, quantity, material, print orientation)]
GROUPS = [
    ("1-body", [
        ("chassis", 1, "PETG", "floor down"),
        ("deck", 1, "PETG", "underside down"),
        ("battery_tray", 1, "PETG", "floor down"),
        ("motor_clamp", 2, "PETG", "flat"),
    ]),
    ("2-drive", [
        ("coupler", 4, "PETG", "bearing end down, motor socket up; supports under the sprocket only"),
        ("crank", 4, "PETG", "outer face (arrow) down, sleeve up"),
        ("pivot_post", 4, "PETG", "flange down"),
        ("pin_spacer", 12, "PETG", "flat"),
    ]),
    ("3-chain", [
        ("chain_link", 52, "PETG", "spine down"),
    ]),
    ("4-legs", [
        ("bar_k_L", 2, "PLA", "inner face down, boss up"),
        ("bar_k_R", 2, "PLA", "inner face down, boss up"),
        ("bar_j", 4, "PLA", "inner face down, boss up"),
        ("bar_f", 4, "PLA", "inner face down, bosses up"),
        ("bar_c", 4, "PLA", "outer face down, counterbore up"),
        ("upper_triangle_L", 2, "PLA", "outer face down"),
        ("upper_triangle_R", 2, "PLA", "outer face down"),
        ("lower_triangle_L", 2, "PLA", "outer face down, foot blade up"),
        ("lower_triangle_R", 2, "PLA", "outer face down, foot blade up"),
    ]),
    ("5-feet", [
        ("foot_pad", 4, "TPU", "standing on its closed end"),
    ]),
]


def replaced():
    """Components the CadQuery hull replaces: their print files are hull/'s, not Fusion's."""
    return walker_params.HULL_REPLACES if walker_params.USE_HULL else {}


FLIP = ("chain_link", "bar_c", "upper_triangle_L", "upper_triangle_R", "lower_triangle_L", "lower_triangle_R")
DENSITY = {"PETG": 1.27, "PLA": 1.24, "TPU": 1.21}


def _oriented(body, flip):
    """Temporary copy of a body in print orientation: lowest point at z = 0, centred in x and y."""
    tm = adsk.fusion.TemporaryBRepManager.get()
    b = tm.copy(body)
    if flip:
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.pi, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, 0, 0))
        tm.transform(b, m)
    bb = b.boundingBox
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2,
                                              -bb.minPoint.z)
    tm.transform(b, m)
    return b


def _stl(em, entity, path):
    o = em.createSTLExportOptions(entity, path)
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    o.isBinaryFormat = True
    em.execute(o)


def export_step(W, cad_dir, only=None):
    """STEP of each printed component, in its own frame."""
    em = W.d.exportManager
    done = []
    for folder, items in GROUPS:
        if only and folder not in only:
            continue
        out = os.path.join(cad_dir, "step", folder)
        os.makedirs(out, exist_ok=True)
        for name, qty, mat, orient in items:
            if name in replaced():
                continue
            em.execute(em.createSTEPExportOptions(os.path.join(out, name + ".step"), W.parts[name].c))
            done.append(name)
    return done


def export_stl(W, cad_dir):
    """Print-oriented STL of each printed part, plus a plate of 26 chain links."""
    app = adsk.core.Application.get()
    home = W.d.parentDocument
    bodies = []
    for folder, items in GROUPS:
        for name, qty, mat, orient in items:
            if name in replaced():
                continue
            bodies.append((folder, name, _oriented(W.parts[name].c.bRepBodies.item(0), name in FLIP)))
    link = _oriented(W.parts["chain_link"].c.bRepBodies.item(0), True)
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    pd = adsk.fusion.Design.cast(app.activeProduct)
    pd.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = pd.rootComponent
    report = []
    for folder, name, tb in bodies:
        out = os.path.join(cad_dir, "stl", folder)
        os.makedirs(out, exist_ok=True)
        b = root.bRepBodies.add(tb)
        b.name = name
        _stl(pd.exportManager, b, os.path.join(out, name + ".stl"))
        bb = b.boundingBox
        report.append((folder, name, [round((bb.maxPoint.asArray()[i] - bb.minPoint.asArray()[i]) * 10, 1) for i in range(3)]))
    # plate of 26 links (one chain), 7 columns
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = "chain_link_plate_x26"
    tm = adsk.fusion.TemporaryBRepManager.get()
    bb = link.boundingBox
    dx, dy = (bb.maxPoint.x - bb.minPoint.x) + 0.25, (bb.maxPoint.y - bb.minPoint.y) + 0.25     # 2.5 mm between links
    for i in range(26):
        c = tm.copy(link)
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create((i % 7) * dx, (i // 7) * dy, 0)
        tm.transform(c, m)
        occ.component.bRepBodies.add(c)
    _stl(pd.exportManager, occ.component, os.path.join(cad_dir, "stl", "3-chain", "chain_link_plate_x26.stl"))
    doc.close(False)
    home.activate()
    return report


def export_model(W, cad_dir):
    """The whole assembly as STEP and as a Fusion archive."""
    out = os.path.join(cad_dir, "model")
    os.makedirs(out, exist_ok=True)
    em = W.d.exportManager
    em.execute(em.createSTEPExportOptions(os.path.join(out, "walker-assembly.step"), W.root))
    em.execute(em.createFusionArchiveExportOptions(os.path.join(out, "jansen-walker.f3d")))
    return sorted(os.listdir(out))


def print_list(cad_dir):
    """Write stl/print-list.csv: what to print, how many, in what and which way up."""
    lines = ["folder,file,quantity,material,orientation"]
    lines.append("0-test-fits,fit_bearing.stl,1,PETG,as exported (hole on its side; a corner of the keel from seats.py)")
    lines.append("0-test-fits,fit_shaft.stl,1,PETG,as exported (shaft socket up)")
    lines.append("0-test-fits,fit_pivot.stl,1,PLA,as exported (two coupons)")
    for folder, items in GROUPS:
        for name, qty, mat, orient in items:
            if name in replaced():
                qty, orient = 0, "not printed: replaced by %s (hardware/print/)" % replaced()[name]
            lines.append("%s,%s.stl,%d,%s,%s" % (folder, name, qty, mat, orient.replace(",", ";")))
    lines.append("3-chain,chain_link_plate_x26.stl,2,PETG,spine down (26 links per plate; use instead of chain_link.stl)")
    path = os.path.join(cad_dir, "stl", "print-list.csv")
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


def export_all(W, cad_dir):
    export_step(W, cad_dir)
    report = export_stl(W, cad_dir)
    export_model(W, cad_dir)
    print_list(cad_dir)
    return report
