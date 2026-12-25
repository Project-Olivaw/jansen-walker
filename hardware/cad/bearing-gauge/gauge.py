"""Bearing gauge: three seats per bearing, each printed the way the robot prints it.

gauge_627: axis lying down, like the keel walls. Black PETG, fast preset.
gauge_623: axis up, like bars j and k. Orange PLA+, fit preset.
The dots next to a seat are its number. Seats go right through, so a bearing can be pushed out from behind.
Push it in from the side with the dots: that side has the lead-in.

Result, 25 December 2026, a real 627ZZ: 22.10 does not go in, 22.25 fits, 22.40 starts very hard and then fits.
A real 623ZZ, the same day: 10.10 does not go in, 10.25 goes in but tight, 10.40 is good but loose.
What follows from both: ../CAD_REPORT.md, "Bearing seats".
Run: uv run --python 3.12 --with cadquery python gauge.py
"""
from pathlib import Path

import cadquery as cq

SIZES_627 = (22.1, 22.25, 22.4)     # hole in the model, mm; the robot has 22.25 since the result
SIZES_623 = (10.1, 10.25, 10.4)             # the robot has 10.30, between the last two
HERE = Path(__file__).parent


def dots(n, x, pitch):
    return [(x + (i - (n - 1) / 2) * pitch, 0) for i in range(n)]


def g627(t=3.5, wall=2.4, base=1.2, foot=12.0):
    r0 = max(SIZES_627) / 2 + wall; pitch = 2 * r0 - wall; zc = base + r0 - 1
    n = len(SIZES_627)
    length = pitch * (n - 1) + 2 * r0
    body = cq.Workplane("XY").box(length, foot, base, centered=(True, True, False))
    for i in range(n):                                  # rings that share a wall, so little plastic and little time
        x = (i - (n - 1) / 2) * pitch
        body = body.union(cq.Workplane("XZ").center(x, zc).circle(r0).extrude(t / 2, both=True))
        body = body.union(cq.Workplane("XY").center(x, 0).box(12, t, 4, centered=(True, True, False)))
    for i, d in enumerate(SIZES_627):
        x, z = (i - (n - 1) / 2) * pitch, zc
        hole = cq.Workplane("XZ").center(x, z).circle(d / 2).extrude(t, both=True)
        lead = cq.Workplane("XZ", origin=(0, -t / 2, 0)).center(x, z).circle(d / 2 + .5).workplane(offset=-.5).circle(d / 2).loft()
        body = body.cut(hole).cut(lead)
        marks = cq.Workplane("XY", origin=(0, -foot / 2 + 1.6, base)).pushPoints(dots(i + 1, x, 3.2)).circle(.9).extrude(.9)
        body = body.union(marks)
    return body


def g623():
    pitch, t, n = 15.0, 4.0, len(SIZES_623)
    body = cq.Workplane("XY").box(pitch * n, 18, t, centered=(True, True, False)).edges("|Z").fillet(3)
    for i, d in enumerate(SIZES_623):
        x = (i - (n - 1) / 2) * pitch
        body = body.cut(cq.Workplane("XY").center(x, 1).circle(d / 2).extrude(t))
        for z0, a, b in ((0, d / 2 + .3, d / 2), (t - .3, d / 2, d / 2 + .3)):
            body = body.cut(cq.Workplane("XY", origin=(0, 0, z0)).center(x, 1).circle(a).workplane(offset=.3).circle(b).loft())
        body = body.union(cq.Workplane("XY", origin=(0, -6, t)).pushPoints(dots(i + 1, x, 2.5)).circle(.75).extrude(.8))
    return body


for name, part in (("gauge_627", g627()), ("gauge_623", g623())):
    s = part.val()
    assert s.isValid() and len(part.solids().vals()) == 1, name
    cq.exporters.export(part, str(HERE / (name + ".stl")), tolerance=.01, angularTolerance=.05)
    b = s.BoundingBox()
    print(name, round(b.xlen, 1), round(b.ylen, 1), round(b.zlen, 1), "mm", round(s.Volume() / 1000, 1), "cm3")
