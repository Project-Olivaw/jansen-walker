"""The walker's real mechanism at any crank angle, as meshes in the robot frame.

Reads the Fusion assembly's meshes (made by docs/manual/tools/step2mesh.py from
hardware/cad/model/walker-assembly.step, crank angle 0) and moves every leg member rigidly to the
pose the linkage solver in sim/linkage.py gives for another crank angle. Nothing here changes the
mechanism: the solver, the link lengths and the meshes are the repository's own.

Frame: x forward, y left, z up, origin midway between the axles at axle height.
Crank angle t is the front-left crank's angle; the other legs follow hardware/params.toml
[phasing]: left and right cranks opposed, rear legs mirrored front to back.
"""
import json
import math
import os
import sys

import numpy as np
import pyvista as pv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "sim"))
sys.path.insert(0, os.path.join(ROOT, "docs", "manual", "tools"))
from linkage import Links, load_params, solve  # noqa: E402

PARAMS = load_params()
LINKS = Links.from_params(PARAMS)
AX = PARAMS["chassis"]["axle_spacing_mm"] / 2          # 32: axle x, front (+) and rear (-)

# leg number -> (front/rear sign, left/right sign); as docs/manual/tools/hardware.py
LEGS = {1: (1, 1), 2: (1, -1), 3: (-1, 1), 4: (-1, -1)}
# which two joints carry each member (the first two of its pivots)
MEMBER_JOINTS = {
    "crank": ("O", "A"), "bar_k": ("A", "E"), "bar_j": ("A", "C"), "bar_c": ("B", "E"),
    "bar_f": ("D", "F"), "upper_triangle": ("B", "C"), "lower_triangle": ("E", "F"),
    "foot_pad": ("E", "F"), "brg_623": ("A", "E"), "pin_spacer": ("O", "A"),
}
STATIC = ("chassis", "deck", "battery_tray", "motor_clamp", "tt_", "coupler", "pivot_post",
          "brg_627", "chain_")


def sim_angle(leg, t):
    """Angle to give sim/linkage.solve for leg `leg` when the front-left crank is at t degrees."""
    return {1: t, 2: t + 180.0, 3: 180.0 - t, 4: -t}[leg]


def joints(leg, t):
    """World (x, z) of every joint of a leg. The CAD's forward offset is minus the solver's x."""
    fr, _ = LEGS[leg]
    p = solve(LINKS, sim_angle(leg, t))
    return {n: (fr * (AX - q[0]), q[1]) for n, q in p.items()}


def table(leg, t):
    """Joint offsets from the axle as (forward, up), the form docs/manual/tools/hardware.py uses."""
    p = solve(LINKS, sim_angle(leg, t))
    return {n: (-q[0], q[1]) for n, q in p.items()}


def leg_of(mesh):
    c = mesh.center
    return {(True, True): 1, (True, False): 2, (False, True): 3, (False, False): 4}[(c[0] > 0, c[1] > 0)]


def member_of(name):
    for key in MEMBER_JOINTS:
        if name.startswith(key):
            return key
    return None


def _xz_matrix(p0, p1, q0, q1):
    """4x4 rigid motion in the x-z plane taking segment p0-p1 onto q0-q1."""
    a = math.atan2(q1[1] - q0[1], q1[0] - q0[0]) - math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    c, s = math.cos(a), math.sin(a)
    # rotation about y that turns +x towards +z by a: x' = c x - s z, z' = s x + c z
    R = np.array([[c, -s], [s, c]])
    tr = np.array(q0) - R @ np.array(p0)
    M = np.eye(4)
    M[0, 0], M[0, 2], M[2, 0], M[2, 2] = R[0, 0], R[0, 1], R[1, 0], R[1, 1]
    M[0, 3], M[2, 3] = tr
    return M


def load_walker(meshdir):
    parts = {}
    for e in json.load(open(os.path.join(meshdir, "index.json"))):
        parts[e["name"]] = pv.read(os.path.join(meshdir, e["file"]))
    return parts


def matrices(parts, t):
    """name -> 4x4 rigid motion from the assembly pose (crank 0) to crank t, for every leg member."""
    base = {leg: joints(leg, 0.0) for leg in LEGS}
    now = {leg: joints(leg, t) for leg in LEGS}
    out = {}
    for name, mesh in parts.items():
        key = member_of(name)
        if key is None:
            continue
        leg = leg_of(mesh)
        a, b = MEMBER_JOINTS[key]
        out[name] = _xz_matrix(base[leg][a], base[leg][b], now[leg][a], now[leg][b])
    return out


def leg_hardware(t):
    """Leg screws, washers and inserts of docs/manual/tools/hardware.py at crank t."""
    import hardware as hw
    saved = dict(hw.LEGS)
    out = {}
    try:
        for leg, (fr, s) in LEGS.items():
            hw.LEGS[leg] = (fr, s, table(leg, t))
        for leg in LEGS:
            out.update(hw.leg_hardware(leg))
    finally:
        hw.LEGS.clear()
        hw.LEGS.update(saved)
    return out


def posed(parts, t, hardware=True):
    """name -> mesh with the legs at crank angle t; static parts unchanged. With `hardware`, the
    leg screws, washers and inserts are added at the same pose."""
    M = matrices(parts, t)
    out = {n: (m.transform(M[n], inplace=False) if n in M else m) for n, m in parts.items()}
    if hardware:
        out.update(leg_hardware(t))
    return out


def is_leg(name):
    """Parts that move with the legs (the swept volume a shell must clear)."""
    return member_of(name) is not None or name.startswith(("scr", "wsh", "ins_"))
