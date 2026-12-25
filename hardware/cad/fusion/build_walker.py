"""Build the Jansen walker in Autodesk Fusion.

Run this file as a Fusion script (Utilities > Add-Ins > Scripts and Add-Ins > + > pick this
folder), or call run() through the Fusion connector. It creates a new design, writes the User
Parameters, builds the skeleton, every part, the assembly and its joints.

Change a parameter in walker_params.py (or in Fusion's Change Parameters dialog) and run it again
to rebuild. Fits, bores and thicknesses also update live in Fusion; linkage lengths and layer
positions move the parts, so those need a rebuild.
"""
import importlib
import math
import os
import sys
import time
import traceback

import adsk.core
import adsk.fusion

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
MODS = ["walker_lib", "walker_params", "walker_kin", "walker_parts_leg", "walker_parts_drive", "walker_parts_body",
        "walker_refs", "walker_tests", "walker_assembly", "walker_checks", "walker_export"]


def load(here=None):
    here = here or HERE
    if here not in sys.path:
        sys.path.insert(0, here)
    out = {}
    for name in MODS:
        try:
            out[name] = importlib.reload(importlib.import_module(name))
        except ModuleNotFoundError:
            pass
    return out


def new_design():
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    return design


def start(here=None):
    """New design, parameters, skeleton. Returns (walker, log lines)."""
    m = load(here)
    lib, kin = m["walker_lib"], m["walker_kin"]
    design = new_design()
    lib.set_params(design, m["walker_params"].table())
    W = m["walker_assembly"].Walker(design)
    W.read()
    p0 = kin.front(W.L, 0.0)
    ref = math.degrees(math.atan2(p0["F"][1] - p0["E"][1], p0["F"][0] - p0["E"][0]))
    design.userParameters.itemByName("foot_ref_angle").expression = "%.6f deg" % ref
    W.read()
    log = ["parameters: %d, foot_ref_angle %.4f deg" % (design.userParameters.count, ref)]
    W.build_skeleton()
    worst = 0.0
    for name, pts in W.read_skeleton().items():
        want = kin.leg_points(W.L, name, W.v["theta"])
        worst = max(worst, max(math.hypot(pts[n][0] - want[n][0], pts[n][1] - want[n][1]) for n in want))
    log.append("skeleton against the solved linkage at crank_angle %.0f: worst error %.4f mm" % (W.v["theta"], worst))
    import walker_state
    walker_state.W = W
    return W, log


def parts(W, only=None):
    t = time.time()
    W.build_parts(only)
    log = ["instances: %d, components: %d, %.0f s" % (len(W.inst), len(W.parts), time.time() - t)]
    log.append("pivots against the solved linkage: worst error %.5f mm" % W.check_fit())
    multi = [(n, p.c.bRepBodies.count) for n, p in W.parts.items() if p.c.bRepBodies.count != 1 and n != "hull"]
    log.append("components that are not exactly one body: %s" % multi)
    bad = []
    for n, p in W.parts.items():
        for f in p.c.features:
            if f.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
                bad.append((n, f.name))
    log.append("unhealthy features: %s" % bad)
    W.colour()
    return log


def joints(W):
    t = time.time()
    W.build_joints()
    return ["joints: %d as-built, %d rigid groups, %d motion links, %.0f s" % (
        W.root.asBuiltJoints.count, W.root.rigidGroups.count, W.root.motionLinks.count, time.time() - t)]


def tests(cad_dir, here=None):
    """Build two of the fit-test pieces in their own design and export them (hardware/cad/seats.py makes
    fit_bearing). Returns log lines."""
    if "walker_lib" not in sys.modules:
        load(here)
    lib, wt, ex, pm = (sys.modules[n] for n in ("walker_lib", "walker_tests", "walker_export", "walker_params"))
    app = adsk.core.Application.get()
    home = app.activeDocument
    design = new_design()
    lib.set_params(design, pm.table())
    root = design.rootComponent
    log = []
    stl_dir, step_dir = os.path.join(cad_dir, "stl", "0-test-fits"), os.path.join(cad_dir, "step", "0-test-fits")
    os.makedirs(stl_dir, exist_ok=True)
    os.makedirs(step_dir, exist_ok=True)
    em = design.exportManager
    for i, name in enumerate(("fit_shaft", "fit_pivot")):
        mat = adsk.core.Matrix3D.create()
        mat.translation = adsk.core.Vector3D.create(i * 6.0, 0, 0)
        occ = root.occurrences.addNewComponent(mat)
        occ.component.name = name
        part = lib.Part(design, occ)
        getattr(wt, name)(part)
        ex._stl(em, occ.component, os.path.join(stl_dir, name + ".stl"))
        em.execute(em.createSTEPExportOptions(os.path.join(step_dir, name + ".step"), occ.component))
        sizes = []
        for b in occ.component.bRepBodies:
            bb = b.boundingBox
            sizes.append([round((bb.maxPoint.asArray()[k] - bb.minPoint.asArray()[k]) * 10, 1) for k in range(3)])
        log.append("%s: %d bodies, sizes %s, lowest z %.2f" % (
            name, occ.component.bRepBodies.count, sizes, min(b.boundingBox.minPoint.z for b in occ.component.bRepBodies) * 10))
    em.execute(em.createFusionArchiveExportOptions(os.path.join(cad_dir, "model", "fit-tests.f3d")))
    app.activeDocument.close(False)
    home.activate()
    return log


def checks(W, step=10, save=True):
    """Interference through a full crank turn, smallest gaps, masses and centre of mass.
    The log is also written to checks.txt next to the CAD report."""
    ck = sys.modules["walker_checks"]
    t0 = time.time()
    log = []
    worst = {}
    hits = []
    angles = list(range(0, 360, step)) + list(range(181, 205)) + list(range(1, 25))
    for th in sorted(set(angles)):
        h, gaps = ck.sweep_step(W, float(th))
        hits += [(th, a, b, round(v, 2)) for a, b, v in h]
        for label, g in gaps.items():
            if label not in worst or g < worst[label][0]:
                worst[label] = (g, th)
    fixed = sorted({(a[1], b[1], v) for th, a, b, v in hits if a[0] == b[0] == "hull"})     # same at every angle
    hits = [h for h in hits if not h[1][0] == h[2][0] == "hull"]
    log.append("interference over %d crank angles: %s" % (len(set(angles)), hits if hits else "none"))
    if fixed:
        log.append("  hull pieces that overlap each other (mm3): %s" % fixed)
    for label, (g, th) in worst.items():
        log.append("  smallest gap, %s: %.2f mm at %d deg" % (label, g, th))
    if ("hull",) in W.inst:
        for (part, group), (g, th, what) in sorted(ck.hull_gaps(W, range(0, 360, 45)).items()):
            log.append("  smallest gap, hull %s to %s: %.2f mm at %d deg (%s)" % (part, group, g, th, what))
    rows, totals = ck.mass_report(W, W.v["theta"])
    for name, mat, qty, vol, solid, printed in rows:
        log.append("  %-18s %-4s x%-2d %8.0f mm3  solid %6.2f g  printed %6.2f g" % (name, mat, qty, vol, solid, printed))
    for label, (mass, com) in totals.items():
        log.append("  %s: %.0f g, centre of mass (%.1f, %.1f, %.1f)" % (label, mass, com[0], com[1], com[2]))
    log.append("checks took %.0f s" % (time.time() - t0))
    if save and HERE:
        with open(os.path.join(os.path.dirname(HERE), "checks.txt"), "w") as fh:
            fh.write("\n".join(log) + "\n")
    return log


def export(W, cad_dir=None):
    """STEP and STL of every printed part, the assembly, the archive and the test pieces."""
    cad_dir = cad_dir or os.path.dirname(HERE)
    ex = sys.modules["walker_export"]
    report = ex.export_all(W, cad_dir)
    return ["%s/%s.stl  %s mm" % (folder, name, size) for folder, name, size in report] + tests(cad_dir)


def run(_context=None):
    """Everything in one go: design, skeleton, parts, joints. Takes a few minutes."""
    try:
        W, log = start()
        log += parts(W)
        log += joints(W)
        W.show_joints(False)
        adsk.core.Application.get().activeViewport.fit()
        print("\n".join(log))
        adsk.core.Application.get().userInterface.messageBox("\n".join(log), "Jansen walker built")
    except Exception:
        msg = traceback.format_exc()
        print(msg)
        try:
            adsk.core.Application.get().userInterface.messageBox(msg, "Jansen walker: build failed")
        except Exception:
            pass
