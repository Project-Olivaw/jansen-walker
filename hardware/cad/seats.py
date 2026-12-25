"""Cuts every bearing seat to the diameters in hardware/params.toml ([bearings] axle_seat_mm and
crank_pin_seat_mm), without Fusion. Run it through ./seats.sh, which also renews the hull and the print files.

    python seats.py            cut the seats, write STEP and STL, prove that nothing else moved
    python seats.py --check    only measure the seats in the files

* 627ZZ, hole on its side: the four seats of step/1-body/chassis.step. hull/keel.py copies them into the keel.
* 623ZZ, hole flat on the bed: bar_j, bar_k_L and bar_k_R in step/4-legs.
* stl/0-test-fits/fit_bearing: the front left bearing corner cut out of the chassis, standing as it does in
  the keel, so the same layer steps and walls make the hole. The 623ZZ is tested on the first real bar j.

The old seat is filled and cut again, so a seat can also get smaller, and the result does not depend on what was
there before. Fusion makes the same seats when the walker is rebuilt: fusion/walker_params.py reads the same numbers.
"""
import math
import pathlib
import sys
import tomllib

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
B = tomllib.loads((HERE.parent / "params.toml").read_text())["bearings"]
AXLE_X, FACE_Y = 32.0, 27.0                     # chassis: axle, and the boss face the bearing enters from
LEAD_627, LEAD_623 = 0.5, 0.3                   # 45 degree lead-in: at the mouth; on both faces of a bar
CUT, LAYER = 19, 0.28                          # fit_bearing: layers left out below the seat; the keel's layer height
FINE, COARSE = (0.005, 0.05), (0.02, 0.1)       # mesh; fine: the facets take less than 0.01 mm off a seat. chassis.stl is never printed


class Seat:
    """A seat from `at` along `n`. `plug` is the disc that is filled before the cut; nothing outside it may change."""

    def __init__(self, dia, depth, at, n, plug, lead, both):
        self.dia, self.depth, self.at, self.n, self.plug_d, self.lead, self.both = dia, depth, at, n, plug, lead, both

    def _on(self, d):
        return cq.Vector(*[a + d * k for a, k in zip(self.at, self.n)])

    def _cyl(self, d0, d1, dia):
        return cq.Solid.makeCylinder(dia / 2, d1 - d0, self._on(d0), cq.Vector(*self.n))

    def plug(self):
        return self._cyl(0, self.depth, self.plug_d)

    def cutter(self):
        r, c, n = self.dia / 2, self.lead, cq.Vector(*self.n)
        out = self._cyl(-1, self.depth + (1 if self.both else 0), self.dia)
        out = out.fuse(cq.Solid.makeCone(r + c + 1, r, c + 1, self._on(-1), n))
        if self.both:
            out = out.fuse(cq.Solid.makeCone(r, r + c + 1, c + 1, self._on(self.depth - c), n))
        return out

    def removed(self):
        """Volume of the seat inside the plug, worked out by hand."""
        r, c = self.dia / 2, self.lead
        return math.pi * (r * r * self.depth + (2 if self.both else 1) * (r * c * c + c ** 3 / 3))

    def cylinders(self, shape):
        """Diameters of the cylindrical faces on this axis, within the depth of the seat."""
        out = set()
        for f in shape.Faces():
            if f.geomType() != "CYLINDER":
                continue
            cy = f._geomAdaptor().Cylinder(); p, d = cy.Axis().Location(), cy.Axis().Direction()
            v = cq.Vector(p.X(), p.Y(), p.Z()) - cq.Vector(*self.at); n = cq.Vector(*self.n)
            along = f.Center().sub(cq.Vector(*self.at)).dot(n)
            if abs(cq.Vector(d.X(), d.Y(), d.Z()).dot(n)) > .999 and v.cross(n).Length < .01 and 0 < along < self.depth:
                out.add(round(2 * cy.Radius(), 3))
        return {d for d in out if d < self.plug_d}


PARTS = {
    "1-body/chassis": [Seat(B["axle_seat_mm"], B["axle_width_mm"], (sx * AXLE_X, sy * FACE_Y, 0), (0, sy, 0), 24.0, LEAD_627, False)
                       for sx in (1, -1) for sy in (1, -1)],
    **{"4-legs/" + n: [Seat(B["crank_pin_seat_mm"], B["crank_pin_width_mm"], (0, 0, 0), (0, 0, 1), 13.0, LEAD_623, True)]
       for n in ("bar_j", "bar_k_L", "bar_k_R")},
}


def load(name):
    return cq.importers.importStep(str(HERE / "step" / (name + ".step"))).val()


def reseat(old, seats):
    """The part with its seats cut again, and the proof that nothing outside the plugs changed."""
    new = old
    for s in seats:
        new = new.fuse(s.plug()).cut(s.cutter())
    new = new.clean()
    new = new.Solids()[0] if len(new.Solids()) == 1 else new
    rest_old, rest_new, want = old, new, 0.0
    for s in seats:
        rest_old, rest_new = rest_old.cut(s.plug()), rest_new.cut(s.plug()); want += s.plug().Volume() - s.removed()
    inside = new.Volume() - rest_new.Volume()
    dv, da = rest_new.Volume() - rest_old.Volume(), rest_new.Area() - rest_old.Area()
    ok = new.isValid() and new.ShapeType() == "Solid" and abs(dv) < .02 and abs(da) < .02 and abs(inside - want) < .1
    if not ok:
        sys.exit("seats.py: stopped, something else moved: outside the seats %+.3f mm3 and %+.3f mm2, seats off by %+.3f mm3" % (dv, da, inside - want))
    return new, dv, da


def write_stl(shape, name, mesh=FINE):
    b = shape.BoundingBox()
    flat = shape.translate(cq.Vector(-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin))
    cq.exporters.export(cq.Workplane(obj=flat), str(HERE / "stl" / (name + ".stl")), tolerance=mesh[0], angularTolerance=mesh[1])


def write_step(shape, name):
    cq.exporters.export(cq.Workplane(obj=shape), str(HERE / "step" / (name + ".step")), opt={"write_pcurves": False})


def corner(chassis):
    """The front left bearing corner of the chassis, standing as in the keel, on a foot of its own. Time goes with the
    height (each small layer takes 12 s), so it starts CUT layers higher than the keel: whole layers, so that the seat
    is cut into the same steps as in the keel."""
    def box(x0, x1, y0, y1, z0, z1):
        return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val()
    b = chassis.BoundingBox(); z0 = b.zmin + CUT * LAYER; r = B["axle_seat_mm"] / 2
    out = chassis.intersect(box(AXLE_X - 15, AXLE_X + 15, FACE_Y, b.ymax, z0, r + 1.6))
    out = out.fuse(box(AXLE_X - 15, AXLE_X + 15, FACE_Y - 8, b.ymax, z0, z0 + 1.4)).clean()
    assert len(out.Solids()) == 1 and out.isValid(), "the test corner is not one solid"
    return out.Solids()[0]


def main(check):
    for name, seats in PARTS.items():
        old = load(name)
        if check:
            print(name, [sorted(s.cylinders(old)) for s in seats]); continue
        was = [sorted(s.cylinders(old)) for s in seats]
        new, dv, da = reseat(old, seats)
        if abs(new.Volume() - old.Volume()) > .01:               # nothing to change: leave the STEP as it is
            write_step(new, name)
        write_stl(new, name, COARSE if name == "1-body/chassis" else FINE)
        print("%s: seats %s -> %s; the rest of the part %+.4f mm3, %+.4f mm2" % (name, was, [sorted(s.cylinders(load(name))) for s in seats], dv, da))
    if not check:
        c = corner(load("1-body/chassis")); write_step(c, "0-test-fits/fit_bearing"); write_stl(c, "0-test-fits/fit_bearing")
        print("0-test-fits/fit_bearing: %.1f cm3" % (c.Volume() / 1000))


if __name__ == "__main__":
    main("--check" in sys.argv)
