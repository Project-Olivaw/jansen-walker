"""Turns the rear axle of the assembly to where the chains put it.

The CAD is drawn with front and rear in step. The robot is built with both chains one tooth back
(hardware/params.toml, rear_chain_teeth_back), so its rear cranks, couplers and legs stand 36 degrees
behind. This moves those meshes, rigidly, to the pose sim/linkage.py gives; nothing is redrawn.
"""
import math
import os
import sys

import numpy as np

import hardware

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "sim"))
from linkage import Links, load_params  # noqa: E402
from scrub import leg as leg_joints  # noqa: E402

PARAMS = load_params()
LINKS = Links.from_params(PARAMS)
TEETH = PARAMS["phasing"]["rear_chain_teeth_back"]
REAR = {3: "RL", 4: "RR"}
# which two joints carry each member
MEMBERS = {
    "crank": "OA", "bar_k": "AE", "bar_j": "AC", "bar_c": "BE", "bar_f": "DF", "upper_triangle": "BC",
    "lower_triangle": "EF", "foot_pad": "EF", "brg_623": "AE", "pin_spacer": "OA",
}
AXLE = ("coupler", "tt_shaft")          # what turns with the rear motor


def _move(p0, p1, q0, q1):
    """4x4 rigid motion in the x-z plane that takes the segment p0-p1 onto q0-q1."""
    a = math.atan2(q1[1] - q0[1], q1[0] - q0[0]) - math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, -s, s, c
    m[0, 3], m[2, 3] = np.array(q0) - np.array([[c, -s], [s, c]]) @ np.array(p0)
    return m


def apply(parts, teeth=TEETH):
    """Moves the rear legs and the rear axle in `parts` (in place) and in hardware.LEGS."""
    drawn = {n: leg_joints(LINKS, PARAMS, tag, 0.0, 0) for n, tag in REAR.items()}
    built = {n: leg_joints(LINKS, PARAMS, tag, 0.0, teeth) for n, tag in REAR.items()}
    turned = _move(drawn[3]["O"], drawn[3]["A"], built[3]["O"], built[3]["A"])
    for name, mesh in list(parts.items()):
        x, y, _ = mesh.center
        if x > 0:
            continue
        if name.startswith(AXLE):
            parts[name] = mesh.transform(turned, inplace=False)
            continue
        key = next((m for m in MEMBERS if name.startswith(m)), None)
        if key:
            leg = 3 if y > 0 else 4
            a, b = MEMBERS[key]
            parts[name] = mesh.transform(_move(drawn[leg][a], drawn[leg][b], built[leg][a], built[leg][b]), inplace=False)
    for leg, j in built.items():
        fore, side, _ = hardware.LEGS[leg]
        hardware.LEGS[leg] = (fore, side, {n: (fore * p[0] - hardware.AX, p[1]) for n, p in j.items()})
