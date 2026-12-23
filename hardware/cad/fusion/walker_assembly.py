"""Assembly of the walker: every instance, its position for any crank angle, joints and skeleton.

`Walker.transforms(theta)` is the single source of truth for where each part sits at crank angle
theta (degrees, front-left crank). The build uses it at the current crank_angle parameter, the
interference sweep uses it for every step of a full turn.
"""
import math

import adsk.core
import adsk.fusion

import walker_kin as kin
import walker_lib as lib
import walker_params
import walker_parts_body as body
import walker_parts_drive as drv
import walker_parts_leg as leg
import walker_refs as refs

NUM = ("wall_y", "lay_x", "lay_y", "lay_z", "layer_thk", "layer_gap", "crank_gap", "crank_thk", "brg_face", "ax",
       "sprocket_y", "pitch_rad", "chain_pitch", "pad_wid", "lt_gx", "lt_gy", "jm")

# key suffix -> (component name without hand, builder, takes a hand)
LEG_PARTS = {
    "crank": ("crank", drv.crank, False),
    "coupler": ("coupler", drv.coupler, False),
    "post": ("pivot_post", drv.pivot_post, False),
    "brg627": ("brg_627", refs.brg_627, False),
    "k": ("bar_k", leg.bar_k, True),
    "j": ("bar_j", leg.bar_j, False),
    "c": ("bar_c", leg.bar_c, False),
    "f": ("bar_f", leg.bar_f, False),
    "up": ("upper_triangle", leg.upper_triangle, True),
    "lo": ("lower_triangle", leg.lower_triangle, True),
    "pad": ("foot_pad", leg.foot_pad, False),
    "brg623k": ("brg_623", refs.brg_623, False),
    "brg623j": ("brg_623", refs.brg_623, False),
    "sp1": ("pin_spacer", drv.pin_spacer, False),
    "sp2": ("pin_spacer", drv.pin_spacer, False),
    "sp3": ("pin_spacer", drv.pin_spacer, False),
}
LEG_ORDER = ("crank", "coupler", "post", "brg627", "k", "j", "c", "f", "up", "lo", "pad", "brg623k", "brg623j",
             "sp1", "sp2", "sp3")
PRINTED = ("chassis", "deck", "battery_tray", "motor_clamp", "coupler", "crank", "pin_spacer", "pivot_post", "chain_link",
           "bar_k_L", "bar_k_R", "bar_j", "bar_c", "bar_f", "upper_triangle_L", "upper_triangle_R",
           "lower_triangle_L", "lower_triangle_R", "foot_pad")


def _ident():
    return adsk.core.Matrix3D.create()


def _rz180():
    return lib.matrix((0, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1))


class Walker:
    def __init__(self, design):
        self.d = design
        self.root = design.rootComponent
        self.inst = {}       # key -> occurrence
        self.parts = {}      # component name -> lib.Part of its first occurrence
        self.comp_of = {}    # key -> component name
        self.joints = {}
        self.v = {}
        self.L = {}

    # -- numbers ---------------------------------------------------------------------------
    def read(self):
        um = self.d.unitsManager
        self.v = {n: um.evaluateExpression(n, "mm") * 10.0 for n in NUM}
        self.L = {n: um.evaluateExpression(n, "mm") * 10.0 for n in kin.LINKS}
        self.v["alpha"] = um.evaluateExpression("foot_ref_angle", "deg")
        self.v["theta"] = math.degrees(um.evaluateExpression("crank_angle", "deg"))
        self.v["links"] = int(round(um.evaluateExpression("chain_links", "")))
        self.v["teeth"] = int(round(um.evaluateExpression("sprocket_teeth", "")))

    def chain_hinges(self):
        """Hinge centres (x, z) of one chain, in order, for sprockets with a barrel seat at the top."""
        v = self.v
        r, p, ax = v["pitch_rad"], v["chain_pitch"], v["ax"]
        n_run = int(round(2 * ax / p))
        step = 2 * math.pi / v["teeth"]
        n_wrap = v["teeth"] // 2
        pts = [(-ax + p * k, r) for k in range(n_run + 1)]
        pts += [(ax + r * math.sin(step * i), r * math.cos(step * i)) for i in range(1, n_wrap)]
        pts += [(ax - p * k, -r) for k in range(n_run + 1)]
        pts += [(-ax - r * math.sin(step * i), -r * math.cos(step * i)) for i in range(1, n_wrap)]
        return pts

    # -- positions -------------------------------------------------------------------------
    def transforms(self, theta):
        v, L = self.v, self.L
        T = {("chassis",): _ident(), ("deck",): _ident(), ("hull",): _ident(), ("tray",): _ident(),
             ("clamp", "F"): _ident(), ("clamp", "R"): _rz180(), ("motor", "F"): _ident(), ("motor", "R"): _rz180()}
        t = math.radians(theta)
        c, s = math.cos(t), math.sin(t)
        for tag, sgn in (("F", 1), ("R", -1)):
            T[("shaft", tag)] = lib.matrix((sgn * v["ax"], 0, 0), (c, 0, -s), (0, 1, 0), (s, 0, c))
        for name, (kind, side, off, hand) in kin.LEGS.items():
            axx = v["ax"] if kind == "front" else -v["ax"]
            p = kin.leg_points(L, name, theta)
            out = (0, side, 0)

            def R(n, yoff, p=p, axx=axx, side=side):
                return (axx + p[n][0], side * (v["wall_y"] + yoff), p[n][1])

            def plate(n1, n2, lay, R=R, out=out):
                a, b = R(n1, lay), R(n2, lay)
                return lib.frame(a, (b[0] - a[0], 0, b[2] - a[2]), out)
            T[(name, "c")] = plate("B", "E", v["lay_y"])
            T[(name, "j")] = plate("A", "C", v["lay_y"])
            T[(name, "f")] = plate("D", "F", v["lay_y"])
            T[(name, "k")] = plate("A", "E", v["lay_x"])
            T[(name, "up")] = plate("B", "C", v["lay_z"])
            T[(name, "lo")] = plate("E", "F", v["lay_z"])
            hs = -1 if hand == "L" else 1
            ca, sa = math.cos(v["alpha"]), math.sin(v["alpha"])
            fx = (ca * hs, -sa, 0)          # L: -f = (-ca, -sa); R: +f = (ca, -sa)
            rel = lib.frame((v["lt_gx"], -hs * v["lt_gy"], v["layer_thk"] - v["pad_wid"]), fx, (0, 0, 1))
            rel.transformBy(T[(name, "lo")])
            T[(name, "pad")] = rel
            arm = (p["A"][0] - p["O"][0], 0, p["A"][1] - p["O"][1])
            T[(name, "crank")] = lib.frame((axx, side * (v["wall_y"] + v["crank_gap"] + v["crank_thk"]), 0), arm, (0, -side, 0))
            T[(name, "coupler")] = lib.frame((axx, side * v["brg_face"], 0), (s, 0, c), (0, -side, 0))
            T[(name, "brg627")] = lib.frame((axx, side * v["brg_face"], 0), (1, 0, 0), out)
            T[(name, "post")] = lib.frame(R("B", 0.0), (1, 0, 0), out)
            T[(name, "brg623k")] = lib.frame(R("A", v["lay_x"]), (1, 0, 0), out)
            T[(name, "brg623j")] = lib.frame(R("A", v["lay_y"]), (1, 0, 0), out)
            T[(name, "sp1")] = lib.frame(R("A", v["crank_gap"] + v["crank_thk"]), (1, 0, 0), out)
            T[(name, "sp2")] = lib.frame(R("A", v["lay_x"] + v["layer_thk"]), (1, 0, 0), out)
            T[(name, "sp3")] = lib.frame(R("A", v["lay_y"] + v["layer_thk"]), (1, 0, 0), out)
        H = self.chain_hinges()
        for tag, side in (("L", 1), ("R", -1)):
            y = side * v["sprocket_y"]
            for i, h in enumerate(H):
                h1 = H[(i + 1) % len(H)]
                u = (h1[0] - h[0], 0, h1[1] - h[1])
                T[("link", tag, i)] = lib.frame((h[0], y, h[1]), u, (-u[2], 0, u[0]))
                T[("pin", tag, i)] = lib.frame((h[0], y, h[1]), (1, 0, 0), (0, 0, 1))
        return T

    def component_name(self, key):
        if key[0] in kin.LEGS:
            base, fn, handed = LEG_PARTS[key[1]]
            return base + ("_" + kin.LEGS[key[0]][3] if handed else "")
        return {"chassis": "chassis", "deck": "deck", "hull": "hull", "tray": "battery_tray", "clamp": "motor_clamp", "motor": "tt_motor",
                "shaft": "tt_shaft", "link": "chain_link", "pin": "chain_pin"}[key[0]]


BUILDERS = {
    "chassis": (body.chassis, ()), "deck": (body.deck, ()), "hull": (body.hull, ()), "battery_tray": (body.battery_tray, ()),
    "motor_clamp": (body.motor_clamp, ()), "tt_motor": (refs.tt_motor, ()), "tt_shaft": (refs.tt_shaft, ()),
    "chain_link": (drv.chain_link, ()), "chain_pin": (drv.chain_pin, ()),
}


def _builder(name):
    if name in BUILDERS:
        return BUILDERS[name]
    for base, fn, handed in LEG_PARTS.values():
        if handed and name in (base + "_L", base + "_R"):
            return fn, (name[-1],)
        if not handed and name == base:
            return fn, ()
    raise KeyError(name)


def _add(self, key, matrix):
    name = self.component_name(key)
    occs = self.root.occurrences
    if name in self.parts:
        occ = occs.addExistingComponent(self.parts[name].c, matrix)
    else:
        occ = occs.addNewComponent(matrix)
        occ.component.name = name
        part = lib.Part(self.d, occ)
        fn, args = _builder(name)
        fn(part, *args)
        self.parts[name] = part
    self.inst[key] = occ
    self.comp_of[key] = name
    return occ


def _keys(self):
    keys = [("chassis",), ("deck",), ("tray",), ("clamp", "F"), ("clamp", "R"), ("motor", "F"), ("motor", "R"),
            ("shaft", "F"), ("shaft", "R")]
    if walker_params.USE_HULL:
        keys.append(("hull",))
    for name in kin.LEGS:
        keys += [(name, part) for part in LEG_ORDER]
    for tag in ("L", "R"):
        keys += [("link", tag, i) for i in range(self.v["links"])]
        keys += [("pin", tag, i) for i in range(self.v["links"])]
    return keys


def build_parts(self, only=None):
    """Create every instance at the pose of the current crank_angle."""
    self.read()
    T = self.transforms(self.v["theta"])
    for key in _keys(self):
        if only and not only(key):
            continue
        _add(self, key, T[key])
    return T


def check_fit(self):
    """The pivots of each plate must land on the solved linkage: returns the largest error in mm."""
    worst = 0.0
    T = self.transforms(self.v["theta"])
    v = self.v
    for name, (kind, side, off, hand) in kin.LEGS.items():
        p = kin.leg_points(self.L, name, self.v["theta"])
        axx = v["ax"] if kind == "front" else -v["ax"]
        hs = -1 if hand == "L" else 1
        local = {
            "c": {"B": (0, 0), "E": (self.L["jc"], 0)},
            "j": {"A": (0, 0), "C": (self.L["jj"], 0)},
            "f": {"D": (0, 0), "F": (self.L["jf"], 0)},
            "k": {"A": (0, 0), "E": (self.L["jk"], 0)},
            "up": {"B": (0, 0), "C": (self.L["jb"], 0)},
            "lo": {"E": (0, 0), "F": (self.L["jg"], 0), "G": (v["lt_gx"], -hs * v["lt_gy"])},
        }
        um = self.d.unitsManager
        local["up"]["D"] = (um.evaluateExpression("ut_dx", "mm") * 10, -hs * um.evaluateExpression("ut_dy", "mm") * 10)
        for part, pts in local.items():
            for n, (lx, ly) in pts.items():
                w = lib.apply(T[(name, part)], (lx, ly, 0))
                err = math.hypot(w[0] - (axx + p[n][0]), w[2] - p[n][1])
                worst = max(worst, err)
    return worst


Walker.build_parts = build_parts
Walker.check_fit = check_fit


def _point(self, key, pivot):
    part = self.parts[self.comp_of[key]]
    return part.pivot_pts[pivot].createForAssemblyContext(self.inst[key])


def _revolute(self, name, k1, k2, pivot_key, pivot):
    geo = adsk.fusion.JointGeometry.createByPoint(_point(self, pivot_key, pivot))
    ji = self.root.asBuiltJoints.createInput(self.inst[k1], self.inst[k2], geo)
    axis = self.root.zConstructionAxis if getattr(self, "y_up", False) else self.root.yConstructionAxis
    ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.CustomJointDirection, axis)
    j = self.root.asBuiltJoints.add(ji)
    j.name = name
    self.joints[name] = j
    return j


def _rigid(self, name, keys):
    coll = adsk.core.ObjectCollection.create()
    for k in keys:
        coll.add(self.inst[k])
    rg = self.root.rigidGroups.add(coll, False)
    rg.name = name
    return rg


def joints_static(self):
    """Ground the chassis, group what never moves, and give each axle one revolute joint."""
    self.inst[("chassis",)].isGrounded = True
    static = [("chassis",), ("deck",), ("tray",), ("clamp", "F"), ("clamp", "R"), ("motor", "F"), ("motor", "R")]
    for name in kin.LEGS:
        static += [(name, "post"), (name, "brg627")]
    static += [k for k in self.inst if k[0] in ("link", "pin", "hull")]
    _rigid(self, "Static parts", static)
    for axle, tag, legs in (("front", "F", ("FL", "FR")), ("rear", "R", ("RL", "RR"))):
        keys = [("shaft", tag)]
        for name in legs:
            keys += [(name, "crank"), (name, "coupler"), (name, "sp1"), (name, "sp2"), (name, "sp3")]
        _rigid(self, "Axle " + axle, keys)
        # chassis first, so that a positive joint value is a positive crank_angle (walking forward)
        _revolute(self, "Crank " + axle, ("chassis",), (legs[0], "crank"), (legs[0], "crank"), "O")


def joints_leg(self, name):
    """A revolute joint at every pivot of one leg."""
    _rigid(self, name + " bar k + bearing", [(name, "k"), (name, "brg623k")])
    _rigid(self, name + " bar j + bearing", [(name, "j"), (name, "brg623j")])
    _rigid(self, name + " foot", [(name, "lo"), (name, "pad")])
    _revolute(self, name + " A (k)", (name, "k"), (name, "crank"), (name, "k"), "A")
    _revolute(self, name + " A (j)", (name, "j"), (name, "crank"), (name, "j"), "A")
    _revolute(self, name + " B (c)", (name, "c"), ("chassis",), (name, "c"), "B")
    _revolute(self, name + " B (upper)", (name, "up"), ("chassis",), (name, "up"), "B")
    _revolute(self, name + " C", (name, "j"), (name, "up"), (name, "j"), "C")
    _revolute(self, name + " D", (name, "f"), (name, "up"), (name, "f"), "D")
    _revolute(self, name + " E (c)", (name, "c"), (name, "k"), (name, "k"), "E")
    _revolute(self, name + " E (lower)", (name, "lo"), (name, "k"), (name, "k"), "E")
    _revolute(self, name + " F", (name, "lo"), (name, "f"), (name, "f"), "F")


def joints_link(self):
    """The chains: front and rear cranks turn together."""
    inp = self.root.motionLinks.createInput(self.joints["Crank front"], self.joints["Crank rear"])
    ml = self.root.motionLinks.add(inp)
    ml.name = "Chains (front and rear cranks turn together)"
    self.motion_link = ml
    return ml


def build_joints(self):
    joints_static(self)
    for name in kin.LEGS:
        joints_leg(self, name)
    joints_link(self)


def build_skeleton(self):
    """Component 'skeleton': one constrained sketch per leg, driven by the linkage parameters and
    crank_angle. No bodies."""
    occ = self.root.occurrences.addNewComponent(_ident())
    occ.component.name = "skeleton"
    P = lib.Part(self.d, occ)
    self.skel = {}
    for name, (kind, side, off, hand) in kin.LEGS.items():
        plane_y = "wall_y + lay_y + layer_thk / 2"
        sk = P.sketch("XZ", "skeleton " + name, offset=plane_y if side > 0 else "-(%s)" % plane_y, anchor_cm=25.0)
        axx = "ax" if kind == "front" else "-ax"
        fwd = "+" if kind == "front" else "-"
        ang = "(crank_angle + %g deg)" % off
        pts = kin.leg_points(self.L, name, self.v["theta"])
        ax_mm = self.v["ax"] if kind == "front" else -self.v["ax"]
        sp = {"O": sk.point(axx, "0 mm"),
              "B": sk.point("%s %s ja" % (axx, fwd), "-jl"),
              "A": sk.point("%s - jm * cos(%s)" % (axx, ang), "jm * sin(%s)" % ang)}
        for n in "CDEFG":
            c = sk.xy("%.9f mm" % (ax_mm + pts[n][0]), "%.9f mm" % pts[n][1])
            sp[n] = sk.sk.sketchPoints.add(adsk.core.Point3D.create(c[0], c[1], 0))
        lines = sk.sk.sketchCurves.sketchLines
        dims = sk.sk.sketchDimensions
        lines.addByTwoPoints(sp["O"], sp["A"])
        lines.addByTwoPoints(sp["O"], sp["B"]).isConstruction = True
        for a, b, length in (("A", "C", "jj"), ("B", "C", "jb"), ("B", "D", "jd"), ("C", "D", "je"), ("A", "E", "jk"),
                             ("B", "E", "jc"), ("D", "F", "jf"), ("E", "F", "jg"), ("E", "G", "ji"), ("F", "G", "jh")):
            lines.addByTwoPoints(sp[a], sp[b])
            ga, gb = sp[a].geometry, sp[b].geometry
            d = dims.addDistanceDimension(sp[a], sp[b], adsk.fusion.DimensionOrientations.AlignedDimensionOrientation,
                                          adsk.core.Point3D.create((ga.x + gb.x) / 2 + 0.2, (ga.y + gb.y) / 2 + 0.2, 0))
            d.parameter.expression = length
        sk.finish()
        self.skel[name] = (sk, sp)
    occ.isLightBulbOn = False      # switch the skeleton on in the browser to see it
    return occ


def read_skeleton(self):
    """Skeleton points as offsets from each leg's axle, (forward, up) in mm."""
    out = {}
    for name, (sk, sp) in self.skel.items():
        kind = kin.LEGS[name][0]
        ax_mm = self.v["ax"] if kind == "front" else -self.v["ax"]
        pts = {}
        for n, p in sp.items():
            w = p.worldGeometry
            pts[n] = (w.x * 10 - ax_mm, w.z * 10)
        out[name] = pts
    return out


COLOURS = {
    "black": (62, 65, 70), "orange": (238, 118, 28), "grey": (36, 37, 40), "yellow": (240, 204, 40),
    "steel": (190, 194, 200), "white": (235, 235, 230),
}
PART_COLOUR = {
    "chassis": "black", "deck": "black", "battery_tray": "black", "motor_clamp": "black", "pivot_post": "black",
    "crank": "orange", "coupler": "orange", "chain_link": "orange", "pin_spacer": "black",
    "bar_k_L": "black", "bar_k_R": "black", "bar_j": "black", "bar_c": "black", "bar_f": "black",
    "upper_triangle_L": "orange", "upper_triangle_R": "orange", "lower_triangle_L": "orange", "lower_triangle_R": "orange",
    "foot_pad": "grey", "tt_motor": "yellow", "tt_shaft": "white", "brg_627": "steel", "brg_623": "steel", "chain_pin": "white",
}


def colour(self):
    app = adsk.core.Application.get()
    base = None
    for libr in app.materialLibraries:
        try:
            base = libr.appearances.itemByName("Plastic - Matte (White)")
        except Exception:
            base = None
        if base:
            break
    if not base:
        return

    def paint(nm, rgb):
        a = self.d.appearances.itemByName(nm) or self.d.appearances.addByCopy(base, nm)
        for i in range(a.appearanceProperties.count):
            pr = a.appearanceProperties.item(i)
            if isinstance(pr, adsk.core.ColorProperty) and pr.id in ("opaque_albedo", "generic_diffuse"):
                pr.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
        return a
    made = {cname: paint("Walker " + cname, rgb) for cname, rgb in COLOURS.items()}
    for name, part in self.parts.items():
        if name in PART_COLOUR:
            for b in part.c.bRepBodies:
                b.appearance = made[PART_COLOUR[name]]
    if walker_params.USE_HULL:          # the hull in the colours of its STEP file, all of the legs orange
        for name in ("chassis", "deck", "hull"):
            for b in (self.parts[name].c.bRepBodies if name in self.parts else ()):
                b.appearance = paint("Hull %02X%02X%02X" % body.hull_colour[b.name], body.hull_colour[b.name])
        for name, part in self.parts.items():
            if name.startswith("bar_"):
                for b in part.c.bRepBodies:
                    b.appearance = made["orange"]


def show_joints(self, on):
    """Show or hide the joint glyphs (the joints work either way)."""
    for j in self.root.asBuiltJoints:
        j.isLightBulbOn = on


def clear_joints(self):
    """Remove the motion link, joints and rigid groups (the parts stay where they are)."""
    for coll in (self.root.motionLinks, self.root.asBuiltJoints, self.root.rigidGroups):
        for i in range(coll.count - 1, -1, -1):
            coll.item(i).deleteMe()
    self.joints = {}


def _world(self):
    """Robot frame to document frame: identity, or robot +z turned onto the document's +y."""
    if getattr(self, "y_up", False):
        return lib.matrix((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    return _ident()


def place(self, theta):
    """Put every instance at its position for crank angle theta (only valid without joints)."""
    T = self.transforms(theta)
    world = _world(self)
    for key, occ in self.inst.items():
        m = T[key].copy()
        m.transformBy(world)
        occ.transform2 = m
    for occ in self.root.occurrences:
        if occ.component.name == "skeleton":
            occ.transform2 = world
    if self.d.snapshots.hasPendingSnapshot:
        self.d.snapshots.add()


def set_up(self, y_up):
    """Stand the assembly up for a document whose view cube has Y up (Fusion's default), or put
    it back in the robot frame (Z up). Rebuilds the joints. Parts, checks and exports are unaffected:
    they always use the robot frame."""
    clear_joints(self)
    self.inst[("chassis",)].isGrounded = False
    self.y_up = bool(y_up)
    place(self, self.v["theta"])
    build_joints(self)
    show_joints(self, False)


def crank_value(self):
    return math.degrees(self.joints["Crank front"].jointMotion.rotationValue)


def drive(self, theta, step=5.0):
    """Turn the cranks to theta degrees (relative to the built pose) in small steps, so that the
    joint solver follows the linkage instead of jumping to its mirrored solution."""
    j = self.joints["Crank front"]
    cur = math.degrees(j.jointMotion.rotationValue)
    n = max(1, int(math.ceil(abs(theta - cur) / step)))
    for i in range(1, n + 1):
        j.jointMotion.rotationValue = math.radians(cur + (theta - cur) * i / n)


Walker.build_joints = build_joints
Walker.clear_joints = clear_joints
Walker.show_joints = show_joints
Walker.place = place
Walker.set_up = set_up
Walker.crank_value = crank_value
Walker.drive = drive
Walker.joints_static = joints_static
Walker.joints_leg = joints_leg
Walker.joints_link = joints_link
Walker.build_skeleton = build_skeleton
Walker.read_skeleton = read_skeleton
Walker.colour = colour
