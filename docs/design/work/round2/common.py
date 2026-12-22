"""What the three round-two concepts share: the keel and deck (hull.py), mounting tubes on the deck
screws, the head's sensor face, and the part list conventions."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import armour as ar  # noqa: E402
from armour import Block  # noqa: E402
import hull  # noqa: E402
from geo import Part, box, cyl, DECK_SCREWS, SWITCH  # noqa: E402

Z0 = hull.Z_DECK                    # 21: deck top, where the armour stands
ROOF_DOWN = [((1, 0, 0), 180)]      # print orientation: turned over, roof on the bed
FLAT = []


def sorted_ccw(pts):
    """The convex hull of the points, anticlockwise (outlines are written for the front half and
    mirrored to the rear by flipping x; the hull puts them back in order)."""
    p = sorted(set((round(x, 4), round(y, 4)) for x, y in pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 1e-9:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 1e-9:
            hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]


def base_parts(key):
    """The structure every concept stands on: the faceted keel and the deck with matching corners."""
    return [
        Part(key + "_keel", hull.keel(), "print_black", "structure: replaces the Fusion chassis (keep zones copied)",
             "as the chassis today: open top up, floor on the bed; the 45 degree chin needs no support", FLAT),
        Part(key + "_deck", hull.deck(), "print_black", "structure: the Fusion deck with faceted corners",
             "as the deck today", FLAT),
    ]


def tubes(shell_outer, xs, dia=8.0):
    """Tubes from the deck screws up to the armour's roof (`shell_outer`: the armour's outer solid),
    with a 6.6 mm hole down through the roof for the screwdriver: the armour is held by the deck
    screws (M3 x 12 through a 4 mm foot), as in round one. Returns (tubes, holes to cut)."""
    out, holes = [], []
    for x, y in DECK_SCREWS:
        if x not in xs:
            continue
        t = cyl((x, y, Z0), (0, 0, 1), 120.0, dia)
        if x < 0 and y > 0:                                   # 0.5 mm off the rocker switch bezel
            flat = SWITCH["x"] - SWITCH["along_x"] / 2 - 0.5
            t = t.cut(box(flat, flat + 20, y - 10, y + 10, Z0 - 1, 150.0))
        t = t.cut(cyl((x, y, Z0 - 1), (0, 0, 1), 6, 3.4))
        out.append(t.intersect(shell_outer))
        holes.append(cyl((x, y, Z0 + 4), (0, 0, 1), 120.0, 6.6))
    return ar.union(out), ar.union(holes)


def armour_on_screws(shell_part, blocks, xs):
    """Fuse the screw tubes into an armour shell and open the screwdriver holes."""
    t, h = tubes(ar.outer(blocks), xs)
    return shell_part.fuse(t).cut(h).clean()


def sensor_face(key, x, centre_z, main=(7.0, 0.0), w=20.0, h=13.0, plate_t=1.6, cluster=True):
    """The face: a black plate standing on the plane x, an ice-blue main lens in a black bezel, two
    small black sensor lenses and one yellow status light (asymmetric, as a sensor cluster).
    Returns parts and the main lens centre (the camera eye for the field-of-view check)."""
    my, mz = main[0], centre_z + main[1]
    n = (1, 0, 0)
    face = box(x, x + plate_t, -w, w, centre_z - h, centre_z + h)
    face = face.fuse(ar.ring((x + plate_t, my, mz), n, 19.0, 2.6, 2.4))
    parts = []
    lenses = ar.lens((x + plate_t, my, mz), n, 14.0, 1.8)
    small = []
    if cluster:
        for (sy, sz, d) in ((-9.5, 5.0, 6.5), (-9.5, -5.0, 5.0)):
            face = face.fuse(ar.ring((x + plate_t, sy, centre_z + sz), n, d + 3.0, 1.5, 1.8))
            small.append(ar.lens((x + plate_t, sy, centre_z + sz), n, d, 1.2))
    parts.append(Part(key + "_head_face", face, "print_black_pla", "the face: sensor plate and bezels",
                      "flat, back face down", [((0, 1, 0), 90)]))
    parts.append(Part(key + "_head_lens", lenses, "print_iceblue", "main lens (a camera window later)",
                      "flat", [((0, 1, 0), 90)]))
    if small:
        parts.append(Part(key + "_head_sensors", ar.union(small), "print_black_pla", "two small sensor lenses",
                          "flat", [((0, 1, 0), 90)]))
    status = ar.lens((x + plate_t, w - 4.0, centre_z - h + 4.0), n, 3.4, 1.2)
    parts.append(Part(key + "_head_status", status, "print_yellow", "status light window", "flat",
                      [((0, 1, 0), 90)]))
    return parts, (x + plate_t + 1.8, my, mz)


def plates(key, name_at, name_along, model_at, model_along, name_cap=8.0, name_size=None,
           model_rows=("PROJECT", "OLIVAW", "JW-1"), model_caps=(6.0, 6.0, 7.0), model_size=None, name_tilt=0.0,
           model_tilt=0.0):
    """The JANSEN name plate and the PROJECT OLIVAW / JW-1 model plate, each printed flat in white
    with raised letters swapped to orange (`_letters` parts)."""
    w, _ = ar.text_size("JANSEN", name_cap)
    n_plate, n_let = ar.name_plate(["JANSEN"], [name_cap], name_at, name_along, name_size or (w + 9.0, name_cap + 8.0),
                                   tilt=name_tilt)
    widths = [ar.text_size(r, c)[0] for r, c in zip(model_rows, model_caps)]
    ms = model_size or (max(widths) + 9.0, sum(model_caps) + 2.6 * (len(model_caps) - 1) + 8.0)
    m_plate, m_let = ar.name_plate(list(model_rows), list(model_caps), model_at, model_along, ms, tilt=model_tilt)
    how = "flat; pause at 2.0 mm (start of layer 11 at 0.2 mm) and swap to orange"
    return [
        Part(key + "_name_plate", n_plate, "print_white", "JANSEN name plate", how, FLAT),
        Part(key + "_name_letters", n_let, "print_orange", "JANSEN, raised 0.6 mm (same print, orange layers)", how, FLAT),
        Part(key + "_model_plate", m_plate, "print_white", "PROJECT OLIVAW / JW-1 plate", how, FLAT),
        Part(key + "_model_letters", m_let, "print_orange", "PROJECT OLIVAW / JW-1, raised 0.6 mm", how, FLAT),
    ]


SKIRT_Y = 63.0      # inside face of a skirt: the legs reach |y| 59 (screw heads), 4 mm clear
UNDER = 46.0        # armour underside over the legs: they reach z 40 (cells), 4 mm clear above 44 + 2


def carapace(sx, a, b, ridge, crest, shoulder_z, edge_z, skirt_z, sy=34.0, step=1.6, chest_z=None,
             chest_w=26.0, nose=8.0, waist=None, flare=0.0):
    """An armour mass over one pair of legs (sx = 1 front, -1 rear), from |x| = a to b:
    a core between the legs (|y| <= sy) rising to a crest `ridge` high at the nose (b) and `waist`
    high at the waist end (a), `crest` wide; two pauldrons over the legs that stand `step` proud of
    the core at its edge (the layered look) and slope down to `edge_z` at the outside; two skirt
    plates (solid, 1.6 mm) that drop from there to `skirt_z` outside the legs, leaning out by
    `flare` at the bottom; with `chest_z`, a chest plate that closes the nose between the legs.
    Returns (blocks to shell, solid plates to add)."""
    def S(pts):
        return sorted_ccw([(sx * u, z) for u, z in pts])

    def P(pts):
        return sorted_ccw([(sx * u, y) for u, y in pts])
    waist = ridge if waist is None else waist
    drop = ridge - waist                           # how much higher the nose is than the waist end
    yo = SKIRT_Y + 1.6
    core = Block(S([(a, UNDER), (b - 4, UNDER), (b, UNDER + 4), (b, ridge - nose), (b - nose, ridge), (a + 6, waist),
                    (a, waist - 6)]),
                 P([(a, -sy), (b, -sy), (b, sy), (a, sy)]),
                 [(-sy, UNDER), (sy, UNDER), (sy, shoulder_z + max(drop, 0)), (crest, max(ridge, waist)),
                  (-crest, max(ridge, waist)), (-sy, shoulder_z + max(drop, 0))])
    top = shoulder_z + step
    t_nose, t_waist = top + max(drop, 0) * 0 + max(drop, 0), top + max(-drop, 0)
    hi = max(t_nose, t_waist)
    paul = Block(S([(a + 4, UNDER), (b - 4, UNDER), (b - 2, UNDER + 2), (b - 2, edge_z), (b - 2 - (t_nose - edge_z), t_nose + 0.01),
                    (a + 4 + 0.6 * (t_waist - edge_z), t_waist + 0.01), (a + 4, edge_z)]),
                 P([(a + 4, sy - 4), (b - 2, sy - 4), (b - 2, yo - 8), (b - 10, yo), (a + 12, yo), (a + 4, yo - 8)]),
                 [(sy - 4, UNDER), (yo, UNDER), (yo, edge_z + (hi - top)), (sy, hi), (sy - 4, hi)])
    sk = Block(S([(a + 12, skirt_z + 8), (a + 20, skirt_z), (b - 14, skirt_z), (b - 6, skirt_z + 8), (b - 6, UNDER + 2),
                  (a + 12, UNDER + 2)]),
               P([(a + 12, SKIRT_Y), (b - 6, SKIRT_Y), (b - 6, yo + flare), (a + 12, yo + flare)]),
               [(SKIRT_Y + flare, skirt_z), (yo + flare, skirt_z), (yo, UNDER + 2), (SKIRT_Y, UNDER + 2)])
    blocks = [core, paul, paul.mirror()]
    if chest_z is not None:
        blocks.append(Block(S([(b - 10, chest_z), (b - 5, chest_z), (b, chest_z + 5), (b, ridge - nose), (b - 10, ridge - nose)]),
                            P([(b - 10, -chest_w), (b, -chest_w), (b, chest_w), (b - 10, chest_w)]),
                            [(-chest_w, chest_z + 5), (-chest_w + 5, chest_z), (chest_w - 5, chest_z), (chest_w, chest_z + 5),
                             (chest_w, ridge - 6), (-chest_w, ridge - 6)]))
    return blocks, [sk.solid(), sk.mirror().solid()]


def shear(shape, k, z0, x_from=None):
    """Lean a shape: x moves by k * (z - z0). Planes stay planes, so every facet stays flat."""
    import cadquery as cq
    m = cq.Matrix([[1.0, 0.0, k, -k * z0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]])
    return shape.transformGeometry(m)
