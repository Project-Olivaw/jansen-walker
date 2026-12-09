"""Small helper layer over the Fusion API for the Jansen walker build.

Every sketch point is dimensioned from a fixed anchor point with an expression, so the model
stays driven by User Parameters. Sketches live on the three origin planes of a component;
features start at an expression offset from that plane.
"""
import math
import adsk.core
import adsk.fusion

VI = adsk.core.ValueInput.createByString
P3 = adsk.core.Point3D.create
V3 = adsk.core.Vector3D.create
FO = adsk.fusion.FeatureOperations
OPS = {'new': FO.NewBodyFeatureOperation, 'join': FO.JoinFeatureOperation, 'cut': FO.CutFeatureOperation,
       'intersect': FO.IntersectFeatureOperation}
AX = {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}
PL = {'XY': ('X', 'Y', 'Z'), 'XZ': ('X', 'Z', 'Y'), 'YZ': ('Y', 'Z', 'X')}
ANCHOR_CM = 100.0   # the anchor sits at (-1 m, -1 m) so every driving dimension stays positive


def _dot(v, ax):
    t = AX[ax]
    return v.x * t[0] + v.y * t[1] + v.z * t[2]


def _sgn(x):
    return 1 if x >= 0 else -1


class Sk:
    """A sketch on an origin plane. Coordinates are given as expression strings (a, b) along the
    plane's two world axes: XY -> (x, y), XZ -> (x, z), YZ -> (y, z)."""

    def __init__(self, part, base, name=None, offset=None, anchor_cm=ANCHOR_CM):
        self.part = part
        self.base = base
        comp = part.c
        plane = {'XY': comp.xYConstructionPlane, 'XZ': comp.xZConstructionPlane, 'YZ': comp.yZConstructionPlane}[base]
        if offset is not None:
            # a plane parallel to the origin plane, at the world coordinate `offset` along its normal axis
            s0 = _sgn(_dot(plane.geometry.normal, PL[base][2]))
            pin = comp.constructionPlanes.createInput()
            pin.setByOffset(plane, VI(offset if s0 > 0 else '-(%s)' % offset))
            plane = comp.constructionPlanes.add(pin)
            plane.isLightBulbOn = False
            if name:
                plane.name = name + ' plane'
        self.sk = comp.sketches.add(plane)
        if name:
            self.sk.name = name
        a_ax, b_ax, n_ax = PL[base]
        xd, yd = self.sk.xDirection, self.sk.yDirection
        if abs(_dot(xd, a_ax)) > 0.5:
            self.ma = (0, _sgn(_dot(xd, a_ax)))
            self.mb = (1, _sgn(_dot(yd, b_ax)))
        else:
            self.ma = (1, _sgn(_dot(yd, a_ax)))
            self.mb = (0, _sgn(_dot(xd, b_ax)))
        self.nsign = _sgn(_dot(plane.geometry.normal, n_ax))
        self.anchor_cm = anchor_cm
        self.anchor = self.sk.sketchPoints.add(P3(-anchor_cm, -anchor_cm, 0))
        self.anchor.isFixed = True
        self.skipped = 0
        self._n = 0
        self.sk.isComputeDeferred = True     # solve once, when the profiles are first needed

    def finish(self):
        if self.sk.isComputeDeferred:
            self.sk.isComputeDeferred = False

    # -- coordinates ---------------------------------------------------------------------
    def xy(self, a, b):
        """Numeric sketch-space coordinates (cm) of the expression pair (a, b)."""
        av, bv = self.part.mm(a) / 10.0, self.part.mm(b) / 10.0
        c = [0.0, 0.0]
        c[self.ma[0]] = self.ma[1] * av
        c[self.mb[0]] = self.mb[1] * bv
        return c

    def p(self, a, b):
        c = self.xy(a, b)
        return P3(c[0], c[1], 0)

    def pj(self, a, b):
        """Creation point for a free-standing point or a circle centre, deliberately a little off.
        Fusion infers hidden horizontal and vertical alignments between points created exactly in
        line, and those then fight the driving dimensions when a parameter changes. The two
        dimensions added right after pull the point to its exact place. (Line ends are created
        exactly: there the inferred constraints are the intended ones.)"""
        c = self.xy(a, b)
        self._n += 1
        fx, fy = (self._n * 0.6180339887) % 1.0, (self._n * 0.7548776662) % 1.0
        return P3(c[0] + 0.03 + 0.07 * fx, c[1] + 0.03 + 0.07 * fy, 0)

    def dim(self, pt, a, b):
        """Drive a sketch point with two expression dimensions measured from the anchor."""
        dims = self.sk.sketchDimensions
        g = pt.geometry
        per_axis = [None, None]
        per_axis[self.ma[0]] = (a, self.ma[1])
        per_axis[self.mb[0]] = (b, self.mb[1])
        for axis, ori in ((0, adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation),
                          (1, adsk.fusion.DimensionOrientations.VerticalDimensionOrientation)):
            expr, sign = per_axis[axis]
            try:
                d = dims.addDistanceDimension(self.anchor, pt, ori, P3(g.x - 0.3, g.y - 0.3, 0))
            except RuntimeError:
                self.skipped += 1      # already fixed by an implicit alignment Fusion keeps
                continue
            d.parameter.expression = '%g mm %s (%s)' % (self.anchor_cm * 10, '+' if sign > 0 else '-', expr)

    # -- geometry ------------------------------------------------------------------------
    def circle(self, a, b, dia):
        c = self.sk.sketchCurves.sketchCircles.addByCenterRadius(self.pj(a, b), self.part.mm(dia) / 20.0)
        self.dim(c.centerSketchPoint, a, b)
        g = c.centerSketchPoint.geometry
        self.sk.sketchDimensions.addDiameterDimension(c, P3(g.x + 0.2, g.y + 0.2, 0)).parameter.expression = dia
        return c

    def point(self, a, b):
        sp = self.sk.sketchPoints.add(self.pj(a, b))
        self.dim(sp, a, b)
        return sp

    def line(self, p0, p1):
        ln = self.sk.sketchCurves.sketchLines.addByTwoPoints(self.p(*p0), self.p(*p1))
        self.dim(ln.startSketchPoint, *p0)
        self.dim(ln.endSketchPoint, *p1)
        return ln

    def poly(self, pts):
        """Closed polygon through the expression pairs in pts."""
        lines = self.sk.sketchCurves.sketchLines
        n = len(pts)
        first = prev = None
        made = []
        for i in range(n):
            p0 = prev if prev is not None else self.p(*pts[i])
            p1 = first if i == n - 1 else self.p(*pts[i + 1])
            ln = lines.addByTwoPoints(p0, p1)
            if first is None:
                first = ln.startSketchPoint
            prev = ln.endSketchPoint
            made.append(ln)
        for ln, (a, b) in zip(made, pts):
            self.dim(ln.startSketchPoint, a, b)
        return made

    def rect(self, a0, a1, b0, b1):
        return self.poly([(a0, b0), (a1, b0), (a1, b1), (a0, b1)])

    def bar(self, p0, p1, half, ext0='0 mm', ext1='0 mm'):
        """Rectangle of half-width `half` around the segment p0 -> p1 (all expressions), optionally
        extended past each end. Returns nothing; use profile picking afterwards."""
        (a0, b0), (a1, b1) = p0, p1
        ln = '(sqrt((({a1}) - ({a0})) ^ 2 + (({b1}) - ({b0})) ^ 2))'.format(a0=a0, a1=a1, b0=b0, b1=b1)
        ua = '((({a1}) - ({a0})) / {ln})'.format(a0=a0, a1=a1, ln=ln)
        ub = '((({b1}) - ({b0})) / {ln})'.format(b0=b0, b1=b1, ln=ln)

        def pt(base_a, base_b, along, side):
            return ('({ba}) + ({al}) * {ua} - ({sd}) * {ub}'.format(ba=base_a, al=along, sd=side, ua=ua, ub=ub),
                    '({bb}) + ({al}) * {ub} + ({sd}) * {ua}'.format(bb=base_b, al=along, sd=side, ua=ua, ub=ub))
        h = '(%s)' % half
        return self.poly([pt(a0, b0, '-(%s)' % ext0, '-' + h), pt(a1, b1, ext1, '-' + h),
                          pt(a1, b1, ext1, h), pt(a0, b0, '-(%s)' % ext0, h)])

    # -- profiles ------------------------------------------------------------------------
    def _contains(self, prof, x, y):
        y += 1.37e-5        # keep the test ray off stroke points that sit exactly on it
        hits = 0
        for loop in prof.profileLoops:
            for pc in loop.profileCurves:
                ev = pc.geometry.evaluator
                ok, t0, t1 = ev.getParameterExtents()
                ok, pts = ev.getStrokes(t0, t1, 0.0005)
                for i in range(len(pts) - 1):
                    x0, y0, x1, y1 = pts[i].x, pts[i].y, pts[i + 1].x, pts[i + 1].y
                    if (y0 > y) != (y1 > y):
                        if x0 + (y - y0) * (x1 - x0) / (y1 - y0) > x:
                            hits += 1
        return hits % 2 == 1

    def profiles(self, at=None):
        """All profiles, or those containing any of the expression points in `at`."""
        self.finish()
        coll = adsk.core.ObjectCollection.create()
        profs = self.sk.profiles
        if at is None:
            for i in range(profs.count):
                coll.add(profs.item(i))
            return coll
        targets = [self.xy(a, b) for a, b in at]
        for i in range(profs.count):
            pr = profs.item(i)
            if any(self._contains(pr, t[0], t[1]) for t in targets):
                coll.add(pr)
        if coll.count == 0:
            raise RuntimeError('no profile found at %s in sketch %s' % (at, self.sk.name))
        return coll


class Part:
    """One component (through its first occurrence) plus feature helpers."""

    def __init__(self, design, occ):
        self.d = design
        self.um = design.unitsManager
        self.occ = occ
        self.c = occ.component
        self.body = None
        self.skipped = 0

    def mm(self, expr):
        return self.um.evaluateExpression(expr, 'mm') * 10.0

    def num(self, expr):
        return self.um.evaluateExpression(expr, '')

    def sketch(self, base, name=None, offset=None, anchor_cm=ANCHOR_CM):
        return Sk(self, base, name, offset, anchor_cm)

    # -- features ------------------------------------------------------------------------
    def extrude(self, sk, dist, direction=1, op='join', start=None, at=None, body=None, taper=None, name=None,
                profiles=None):
        """Extrude profiles of `sk` by `dist` along +/- the plane's world normal axis, starting at
        the world coordinate `start` along that axis."""
        sk.finish()
        coll = profiles if profiles is not None else sk.profiles(at)
        inp = self.c.features.extrudeFeatures.createInput(coll, OPS[op])
        d = (adsk.fusion.ExtentDirections.PositiveExtentDirection if sk.nsign * direction > 0
             else adsk.fusion.ExtentDirections.NegativeExtentDirection)
        ext = adsk.fusion.DistanceExtentDefinition.create(VI(dist))
        if taper:
            inp.setOneSideExtent(ext, d, VI(taper))
        else:
            inp.setOneSideExtent(ext, d)
        if start is not None:
            inp.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(start if sk.nsign > 0 else '-(%s)' % start))
        target = body or self.body
        if op != 'new' and target is not None:
            inp.participantBodies = [target]
        f = self.c.features.extrudeFeatures.add(inp)
        if name:
            f.name = name
        sk.sk.isVisible = False
        self.skipped += sk.skipped
        if op == 'new' and self.body is None:
            self.body = f.bodies.item(0)
        return f

    def cyl(self, base, a, b, dia, dist, direction=1, op='join', start=None, name=None, body=None, taper=None):
        sk = self.sketch(base, name)
        sk.circle(a, b, dia)
        return self.extrude(sk, dist, direction, op, start, body=body, name=name, taper=taper)

    def box(self, base, a0, a1, b0, b1, dist, direction=1, op='join', start=None, name=None, body=None):
        sk = self.sketch(base, name)
        sk.rect(a0, a1, b0, b1)
        return self.extrude(sk, dist, direction, op, start, body=body, name=name)

    def edges(self, pred, body=None):
        coll = adsk.core.ObjectCollection.create()
        for e in (body or self.body).edges:
            if pred(e):
                coll.add(e)
        return coll

    def fillet(self, edges, radius, name=None, chain=False):
        if edges.count == 0:
            raise RuntimeError('fillet %s: no edges' % name)
        inp = self.c.features.filletFeatures.createInput()
        inp.edgeSetInputs.addConstantRadiusEdgeSet(edges, VI(radius), chain)
        f = self.c.features.filletFeatures.add(inp)
        if name:
            f.name = name
        return f

    def chamfer(self, edges, d1, d2=None, name=None, chain=False, flip=False):
        if edges.count == 0:
            raise RuntimeError('chamfer %s: no edges' % name)
        inp = self.c.features.chamferFeatures.createInput2()
        if d2 is None:
            inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, VI(d1), chain)
        else:
            inp.chamferEdgeSets.addTwoDistancesChamferEdgeSet(edges, VI(d1), VI(d2), flip, chain)
        f = self.c.features.chamferFeatures.add(inp)
        if name:
            f.name = name
        return f

    def combine(self, target, tools, op='join', name=None):
        coll = adsk.core.ObjectCollection.create()
        for t in tools:
            coll.add(t)
        inp = self.c.features.combineFeatures.createInput(target, coll)
        inp.operation = OPS[op]
        inp.isKeepToolBodies = False
        f = self.c.features.combineFeatures.add(inp)
        if name:
            f.name = name
        return f

    def pattern(self, entities, axis, count, name=None):
        coll = adsk.core.ObjectCollection.create()
        for e in entities:
            coll.add(e)
        ax = {'X': self.c.xConstructionAxis, 'Y': self.c.yConstructionAxis, 'Z': self.c.zConstructionAxis}[axis]
        inp = self.c.features.circularPatternFeatures.createInput(coll, ax)
        inp.quantity = VI(count)
        inp.totalAngle = VI('360 deg')
        inp.isSymmetric = False
        f = self.c.features.circularPatternFeatures.add(inp)
        if name:
            f.name = name
        return f

    def pivots(self, pts):
        """Sketch points on the XY plane used as joint origins: {name: (x_expr, y_expr)}."""
        sk = self.sketch('XY', 'pivots')
        out = {}
        for n, (a, b) in pts.items():
            out[n] = sk.point(a, b)
        sk.finish()
        sk.sk.isVisible = False
        self.skipped += sk.skipped
        self.pivot_pts = out
        return out


# -- edge predicates (component coordinates, mm) ------------------------------------------
def bbox_mm(e):
    b = e.boundingBox
    return (b.minPoint.x * 10, b.minPoint.y * 10, b.minPoint.z * 10, b.maxPoint.x * 10, b.maxPoint.y * 10, b.maxPoint.z * 10)


def is_line(e):
    return isinstance(e.geometry, adsk.core.Line3D)


def is_circ(e):
    return isinstance(e.geometry, (adsk.core.Circle3D, adsk.core.Arc3D))


def line_along(e, axis, tol=1e-3):
    """True for a straight edge parallel to a world axis; returns its fixed coordinates."""
    if not is_line(e):
        return False
    b = bbox_mm(e)
    spans = [b[3] - b[0], b[4] - b[1], b[5] - b[2]]
    i = 'XYZ'.index(axis)
    return spans[i] > tol and all(spans[j] < tol for j in range(3) if j != i)


def near(a, b, tol=1e-2):
    return abs(a - b) < tol


def matrix(origin, xaxis, yaxis, zaxis):
    """Matrix3D from a frame given in mm."""
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(P3(origin[0] / 10.0, origin[1] / 10.0, origin[2] / 10.0), V3(*xaxis), V3(*yaxis), V3(*zaxis))
    return m


def set_params(design, table):
    """Create or update User Parameters from (name, expression, unit, comment) rows."""
    up = design.userParameters
    for name, expr, unit, comment in table:
        p = up.itemByName(name)
        if p:
            p.expression = expr
            p.comment = comment
        else:
            up.add(name, VI(expr), unit, comment)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    n = math.sqrt(sum(c * c for c in a))
    return (a[0] / n, a[1] / n, a[2] / n)


def frame(origin, xaxis, zaxis):
    """Right-handed Matrix3D from an origin (mm), an x direction and a z direction."""
    x, z = unit(xaxis), unit(zaxis)
    return matrix(origin, x, cross(z, x), z)


def apply(m, p_mm):
    """Transform a local point (mm) by a Matrix3D, returning mm."""
    p = P3(p_mm[0] / 10.0, p_mm[1] / 10.0, p_mm[2] / 10.0)
    p.transformBy(m)
    return (p.x * 10, p.y * 10, p.z * 10)
