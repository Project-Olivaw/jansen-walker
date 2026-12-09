"""Draws every picture of the manual: render_all.py <mesh dir> <picture dir> <stl dir>."""
import sys
import scene, shots_a, shots_b

mesh, out, stl = sys.argv[1:4]
P = scene.load(mesh)
shots_a.render(P, out, stl)
shots_b.render(P, out, stl)
