"""Stands in for docs/manual/tools/project.py when the manual's renderer (scene.py) draws the
concepts: the manual's own settings, plus one colour entry per concept part, read from the
concept_<x>.json files that build.py wrote into $JW_OUT."""
import glob
import importlib.util
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "manual_project", os.path.join(_HERE, "..", "..", "manual", "tools", "project.py"))
_manual = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_manual)

for _k in dir(_manual):
    if not _k.startswith("__") and _k not in ("COLORS", "extra_parts"):
        globals()[_k] = getattr(_manual, _k)

_concept = []
for _f in sorted(glob.glob(os.path.join(os.environ.get("JW_OUT", "."), "concept_*.json"))):
    for _p in json.load(open(_f))["parts"]:
        _concept.append((_p["name"], _p["colour"]))
# Longer names first, so a_eye_lens is not painted by an a_eye entry.
COLORS = sorted(_concept, key=lambda c: -len(c[0])) + list(_manual.COLORS)
