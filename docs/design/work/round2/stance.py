"""Static tip-over check: at every crank angle, the feet on the ground (pads within 1 mm of the
lowest), their support polygon (convex hull of the soles), and how far the centre of mass sits
inside it. The tilt angle is how far the floor could lean before the centre of mass leaves the
polygon: atan(margin / height of the centre of mass above the soles).

    python stance.py <walker mesh dir> [com_x com_y com_z ...]
"""
import math
import os
import sys

import numpy as np
from scipy.spatial import ConvexHull

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import pose  # noqa: E402

GROUND = -100.8


def support(walker, t):
    M = pose.matrices(walker, float(t))
    pads = [m.transform(M[n], inplace=False).points for n, m in walker.items() if n.startswith("foot_pad")]
    low = min(p[:, 2].min() for p in pads)
    soles = [p[p[:, 2] < low + 1.0][:, :2] for p in pads if p[:, 2].min() < low + 1.0]
    return np.vstack(soles), low, len(soles)


def margin(poly_pts, q):
    """Signed distance from q to the edge of the convex hull (positive inside)."""
    h = ConvexHull(poly_pts)
    return float(min(-(eq[:2] @ q + eq[2]) for eq in h.equations))


def stance(walker, com, step=3):
    rows = []
    for t in range(0, 360, step):
        pts, low, n = support(walker, t)
        m = margin(pts, np.array(com[:2]))
        h = com[2] - low
        rows.append((t, n, m, math.degrees(math.atan2(m, h))))
    worst = min(rows, key=lambda r: r[2])
    return dict(worst_margin_mm=round(worst[2], 1), at_crank=worst[0], feet=worst[1],
                tilt_deg=round(worst[3], 1), min_feet=min(r[1] for r in rows))


if __name__ == "__main__":
    walker = pose.load_walker(sys.argv[1])
    v = [float(a) for a in sys.argv[2:]] or [0.1, 0.0, -11.7]
    for i in range(0, len(v), 3):
        print(v[i:i + 3], stance(walker, v[i:i + 3]))
