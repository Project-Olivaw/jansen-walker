"""Pose a render mesh folder (hardware/cad/hull/build.py --render) at a crank angle: the leg members
move with the repository's linkage solver (docs/design/work/pose.py), the rest stays.

    uv run --python 3.12 --with pyvista --with numpy --with scipy python pose_meshes.py <in> <out> <crank deg>
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), os.path.join(HERE, "..", "..", "..", "..", "sim")]
import pose  # noqa: E402


def main(src, dst, t):
    os.makedirs(dst, exist_ok=True)
    idx = json.load(open(os.path.join(src, "index.json")))
    parts = pose.load_walker(src)
    moved = pose.matrices(parts, t)
    for e in idx:
        if e["name"] in moved:
            parts[e["name"]].transform(moved[e["name"]], inplace=False).save(os.path.join(dst, e["file"]))
        else:
            shutil.copy(os.path.join(src, e["file"]), os.path.join(dst, e["file"]))
    json.dump(idx, open(os.path.join(dst, "index.json"), "w"), indent=1)
    print("posed %d of %d parts at crank %.0f deg" % (len(moved), len(idx), t))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]))
