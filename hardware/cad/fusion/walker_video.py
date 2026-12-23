"""Turntable for screen recordings: the camera circles the walker while the legs walk.

In Fusion's Text Commands window (Python mode), with the walker built in this session:
    import walker_video
    walker_video.spin()                      # 20 s, one lap, legs walking
    walker_video.spin(seconds=30, laps=2, crank_turns=6, height=0.35)
Start your screen recorder first. The model is left where it started.
"""
import math
import time

import adsk
import adsk.core

import walker_state


def spin(seconds=20.0, laps=1.0, crank_turns=4.0, height=0.45, distance=None, start_deg=35.0):
    W = walker_state.W
    app = adsk.core.Application.get()
    vp = app.activeViewport
    y_up = getattr(W, "y_up", False)
    joint = W.joints["Crank front"]
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    # look at the middle of the robot, a little below the axles (cm)
    mid = -3.5
    target = adsk.core.Point3D.create(0, mid, 0) if y_up else adsk.core.Point3D.create(0, 0, mid)
    up = adsk.core.Vector3D.create(0, 1, 0) if y_up else adsk.core.Vector3D.create(0, 0, 1)
    dist = distance or 62.0
    t0 = time.time()
    last_crank = 0.0
    while True:
        f = (time.time() - t0) / seconds
        if f >= 1.0:
            break
        a = math.radians(start_deg + 360.0 * laps * f)
        r, h = dist * math.cos(math.atan(height)), dist * math.sin(math.atan(height))
        ex, ez = r * math.cos(a), r * math.sin(a)
        eye = adsk.core.Point3D.create(ex, mid + h, ez) if y_up else adsk.core.Point3D.create(ex, -ez, mid + h)
        cam.eye, cam.target, cam.upVector = eye, target, up
        vp.camera = cam
        # the joint solver follows the linkage only in small steps
        want = 360.0 * crank_turns * f
        while want - last_crank > 1e-6:
            last_crank = min(want, last_crank + 3.0)
            joint.jointMotion.rotationValue = math.radians(last_crank)
        vp.refresh()
        adsk.doEvents()
    # finish the turn in small steps, then call that position zero again
    end = math.ceil(last_crank / 360.0 - 1e-9) * 360.0
    while end - last_crank > 1e-6:
        last_crank = min(end, last_crank + 3.0)
        joint.jointMotion.rotationValue = math.radians(last_crank)
    joint.jointMotion.rotationValue = 0.0
    vp.refresh()
