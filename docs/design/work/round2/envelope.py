"""The space the legs sweep through a full crank turn, as a 1 mm voxel set, and the outlines a
hull must keep out of. Written once, read by the concept builders to shape the hull and by
check.py's exact test afterwards (this one is only a design aid: 1 mm cells).

    python envelope.py <walker mesh dir> <out.npz>

Saves the occupied cells (every leg member, bearing, spacer, screw, washer and insert at 120
crank angles), and prints the profiles the hull outlines are drawn from.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import pose  # noqa: E402
from check import sample  # noqa: E402

STEP = 3


def swept_cells(walker):
    legs = {n: m for n, m in walker.items() if pose.member_of(n)}
    base = {n: sample(m, 0.7) for n, m in legs.items()}
    cells = set()
    for t in range(0, 360, STEP):
        M = pose.matrices(walker, float(t))
        pts = [base[n] @ M[n][:3, :3].T + M[n][:3, 3] for n in base]
        for n, m in pose.leg_hardware(float(t)).items():
            pts.append(sample(m, 0.7))
        q = np.floor(np.vstack(pts)).astype(np.int32)
        cells.update(map(tuple, np.unique(q, axis=0)))
    return np.array(sorted(cells), dtype=np.int32)


def profiles(c):
    """Print the outlines: top of the legs along x, their inner edge ahead of and behind the
    tub, and how high the feet come under it."""
    x, y, z = c[:, 0], c[:, 1], c[:, 2]
    side = np.abs(y) > 30
    print("leg top z (cell top) by x, |y| > 30:")
    for x0 in range(-150, 151, 10):
        s = side & (x >= x0) & (x < x0 + 10)
        print("  x %4d..%4d  top %6s  |y| %s..%s" % (x0, x0 + 10, z[s].max() + 1 if s.any() else "-",
                                                    np.abs(y[s]).min() if s.any() else "-",
                                                    np.abs(y[s]).max() + 1 if s.any() else "-"))
    print("nearest leg cell to the centre line by z, |x| > 97:")
    for z0 in range(-100, 45, 10):
        s = (np.abs(x) > 97) & (z >= z0) & (z < z0 + 10)
        print("  z %4d..%4d  min |y| %s" % (z0, z0 + 10, np.abs(y[s]).min() if s.any() else "-"))
    print("highest leg cell under the tub by |y|, |x| < 97:")
    for y0 in range(0, 40, 4):
        s = (np.abs(x) < 97) & (np.abs(y) >= y0) & (np.abs(y) < y0 + 4) & (z < -21)
        print("  |y| %3d..%3d  top %s" % (y0, y0 + 4, z[s].max() + 1 if s.any() else "-"))


if __name__ == "__main__":
    walker = pose.load_walker(sys.argv[1])
    c = swept_cells(walker)
    np.savez_compressed(sys.argv[2], cells=c)
    print(len(c), "cells")
    profiles(c)
