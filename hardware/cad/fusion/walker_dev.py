"""Development helpers: build single parts side by side in a scratch design, set the camera.

Example, from Fusion's Text Commands window in Python mode:
    import walker_dev
    print(walker_dev.try_parts([("walker_parts_leg", "bar_k", ("L",), "bar_k_L")]))
"""
import importlib
import os
import sys
import traceback

import adsk.core
import adsk.fusion

HERE = os.path.dirname(os.path.abspath(__file__))
MODS = ["walker_lib", "walker_params", "walker_kin", "walker_parts_leg", "walker_parts_drive", "walker_parts_body",
        "walker_refs", "walker_tests", "walker_assembly", "walker_checks", "walker_export"]


def load():
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    out = {}
    for m in MODS:
        try:
            mod = importlib.import_module(m)
            out[m] = importlib.reload(mod)
        except ModuleNotFoundError:
            pass
    return out


def new_design(name=None):
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    return design


def close_scratch():
    """Close unsaved documents created by these scripts (they carry the wall_y parameter) and empty ones."""
    app = adsk.core.Application.get()
    for i in range(app.documents.count - 1, -1, -1):
        d = app.documents.item(i)
        if d.isSaved:
            continue
        p = adsk.fusion.Design.cast(d.products.itemByProductType("DesignProductType"))
        if p and (p.userParameters.itemByName("wall_y") or p.rootComponent.bRepBodies.count + p.rootComponent.occurrences.count == 0):
            if app.documents.count > 1:
                d.close(False)


def try_parts(specs, spacing=90.0):
    """Build parts side by side in a fresh design: specs = [(module, function, args, component name)]."""
    m = load()
    lib = m["walker_lib"]
    close_scratch()
    design = new_design()
    lib.set_params(design, m["walker_params"].table())
    root = design.rootComponent
    report = []
    for i, (mod, fn, args, name) in enumerate(specs):
        mat = adsk.core.Matrix3D.create()
        mat.translation = adsk.core.Vector3D.create(i * spacing / 10.0, 0, 0)
        occ = root.occurrences.addNewComponent(mat)
        occ.component.name = name
        part = lib.Part(design, occ)
        try:
            getattr(m[mod], fn)(part, *args)
            b = part.body
            bb = b.boundingBox
            report.append("%s: bodies %d, vol %.1f mm3, bbox %s .. %s, faces %d, skipped dims %d" % (
                name, occ.component.bRepBodies.count, b.volume * 1000,
                [round(v * 10, 2) for v in bb.minPoint.asArray()], [round(v * 10, 2) for v in bb.maxPoint.asArray()],
                b.faces.count, part.skipped))
        except Exception:
            report.append("%s FAILED\n%s" % (name, traceback.format_exc()))
    bad = []
    for occ in root.occurrences:
        for f in occ.component.features:
            if f.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
                bad.append((occ.component.name, f.name))
    report.append("unhealthy features: %s" % bad)
    view((1, -1.2, 0.9))
    return "\n".join(report)


def view(direction=(1, -1.2, 0.9), target=None, extent=None, up=(0, 0, 1)):
    """Point the camera along -direction at the model (mm) and fit."""
    vp = adsk.core.Application.get().activeViewport
    cam = vp.camera
    cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
    t = target or (0, 0, 0)
    n = sum(c * c for c in direction) ** 0.5
    cam.target = adsk.core.Point3D.create(t[0] / 10.0, t[1] / 10.0, t[2] / 10.0)
    cam.eye = adsk.core.Point3D.create(t[0] / 10.0 + direction[0] / n * 100, t[1] / 10.0 + direction[1] / n * 100,
                                       t[2] / 10.0 + direction[2] / n * 100)
    cam.upVector = adsk.core.Vector3D.create(*up)
    cam.isSmoothTransition = False
    vp.camera = cam
    if extent:
        cam = vp.camera
        cam.viewExtents = extent / 10.0
        vp.camera = cam
    else:
        vp.fit()
    vp.visualStyle = adsk.core.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
    vp.refresh()
