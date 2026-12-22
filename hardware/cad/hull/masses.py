"""The two armoured masses of the Vanguard hull: the front mass over the front legs (the pointed,
rising nose of concept E) and the rear mass over the rear legs (E's flat rear deck, with the switch
well and the mast). Between them E's top cover is opened into D's spine (spine.py).

Both masses print roof down without supports, so their shape follows one rule: a single top plane
(the front mass's is the sloped wedge, the rear's is flat), and every other face that looks up is at
least 45 degrees steep. A slab side can only be as tall as the 45 degree bevel from the roof edge
allows, which is why the roof is wide and the bevels are big.

Each mass stands on two deck screws through vertical tubes (M3 x 12 through a 4 mm foot), as every
round-two concept did, and holds one end of the spine with one more screw through its roof.
"""
import config as K
from geom import Block, box, cyl, engrave, outer, plan, shell, side, skin, slot_x, slot_y, union

ZS_FRONT, ZS_REAR = 46.0, 47.0         # where the 45 degree bevel meets the slab side (at y = YO)
SLAB_BOT = 33.0                        # bottom of the slab sides (outside the legs, |y| 63)
BANDS = [(34.4, 35.6), (38.2, 39.4)]   # recessed bands along every slab side; the pinstripe between
PIN = (35.9, 37.9)
TUBE_D, TUBE_FOOT, DRIVER_D = 8.0, 4.0, 6.6
MAST_AT, MAST_AF = (-100.0, 37.0), 5.4        # clear of the name plate on the tail
WELL = 8.0                             # depth of the collar round the switch port


def _section(zs):
    """Section of a mass: 45 degree bevels from the slab tops (YO, zs) up to the roof, open below."""
    if zs >= K.UNDER:
        return [(-K.YO, K.UNDER), (K.YO, K.UNDER), (K.YO, zs), (0.0, zs + K.YO), (-K.YO, zs)]
    y_u = K.YO - (K.UNDER - zs)
    return [(-y_u, K.UNDER), (y_u, K.UNDER), (0.0, zs + K.YO)]


def front_blocks():
    """One block: E's pointed nose in plan, the wedge roof, the 45 degree section."""
    i, n, crest = K.FRONT_IN, K.NOSE_X, 99.5          # crest face steeper than 45 degrees to the roof
    sd = [(i, K.UNDER), (n, K.UNDER), (n, 50.0), (crest, K.z_top(crest)), (i + 8.0, K.z_top(i + 8.0)),
          (i, K.z_top(i + 8.0) - 8.0)]
    pl = [(n, -16.0), (n, 16.0), (84.0, 50.0), (76.0, K.YO), (i, K.YO), (i, -K.YO), (76.0, -K.YO), (84.0, -50.0)]
    return [Block(sd, pl, _section(ZS_FRONT))]


def rear_blocks():
    i, t = K.REAR_IN, K.TAIL_X
    sd = [(i, K.UNDER), (i, K.TOP_DECK - 8.0), (i - 8.0, K.TOP_DECK), (t + 14.0, K.TOP_DECK), (t, K.TOP_DECK - 14.0),
          (t, K.UNDER)]
    pl = [(i, -K.YO), (i, K.YO), (t + 10.0, K.YO), (t, K.YO - 10.0), (t, -K.YO + 10.0), (t + 10.0, -K.YO)]
    return [Block(sd, pl, _section(ZS_REAR))]


def slabs(x0, x1, zs, cut0=True, cut1=True):
    """The slab sides: solid plates outside the legs from SLAB_BOT up to the bevel (their top edge
    follows it at 45 degrees), the lower ends cut at 45 degrees where they end in the open (not where
    the flank carries on)."""
    a, b = (6.0 if cut0 else 0.0), (6.0 if cut1 else 0.0)
    top = max(zs, K.UNDER) + 2.0
    y_in = min(p[0] for p in _slab_section(zs))
    s = Block([(x0, SLAB_BOT + a), (x0 + a, SLAB_BOT), (x1 - b, SLAB_BOT), (x1, SLAB_BOT + b), (x1, top), (x0, top)],
              [(x0, y_in), (x1, y_in), (x1, K.YO), (x0, K.YO)],
              _slab_section(zs))
    return [s.solid(), s.mirror().solid()]


def _slab_section(zs):
    """The slab's section (y, z). Where the bevel meets the slab under the shell's open bottom
    (zs < UNDER, the front), the slab goes up to UNDER and a shelf joins it to the bevel, 6 mm over
    the legs; else its top edge follows the bevel."""
    if zs >= K.UNDER:
        return [(K.SKIRT_Y, SLAB_BOT), (K.YO, SLAB_BOT), (K.YO, zs), (K.SKIRT_Y, zs + K.SKIN)]
    y_in = K.YO - (K.UNDER - zs) - K.SKIN
    top = K.UNDER + K.SKIN
    return [(K.SKIRT_Y, SLAB_BOT), (K.YO, SLAB_BOT), (K.YO, top), (y_in, top), (y_in, K.UNDER), (K.SKIRT_Y, K.UNDER)]


def bands(x0, x1):
    """Recessed bands (0.8 mm) along both slab faces."""
    cuts = []
    for sy in (1, -1):
        y0, y1 = sorted((sy * (K.YO - 0.8), sy * (K.YO + 1.0)))
        cuts += [box(x0, x1, y0, y1, a, b) for a, b in BANDS]
    return union(cuts)


def tubes(shell_outer, xs):
    """Tubes from the deck up to the roof on the deck screws: M3 clearance through a 4 mm foot, a
    6.6 mm screwdriver hole above it and through the roof. The rear-left one is shaved flat 0.5 mm
    off the rocker switch bezel. Returns (tubes, holes)."""
    out, holes = [], []
    for x, y in K.DECK_SCREWS:
        if x not in xs:
            continue
        t = cyl((x, y, K.Z_DECK), (0, 0, 1), 120.0, TUBE_D)
        if x < 0 and y > 0:
            flat = K.SWITCH["x"] - K.SWITCH["along_x"] / 2 - 0.5
            t = t.cut(box(flat, flat + 20, y - 10, y + 10, 0, 150.0))
        out.append(t.intersect(shell_outer))
        holes.append(cyl((x, y, K.Z_DECK - 1), (0, 0, 1), TUBE_FOOT + 2, 3.4))
        holes.append(cyl((x, y, K.Z_DECK + TUBE_FOOT), (0, 0, 1), 120.0, DRIVER_D))
    return union(out), union(holes)


def spine_seat(sx, roof_z):
    """Where the spine's end sits under the roof: a short boss from the roof down to the spine with
    an M3 clearance hole (the screw goes through the roof into the insert in the spine), and the slot
    in the inner end wall the spine passes through. sx: +1 front mass, -1 rear mass."""
    import spine
    x = spine.SCREW_X[0] if sx > 0 else spine.SCREW_X[1]
    gap = roof_z - K.SKIN - spine.top(x)
    boss = cyl((x, 0, spine.top(x)), (0, 0, 1), gap + K.SKIN, 8.0)
    boss = boss.intersect(side([(-200.0, spine.top(-200.0) + 0.2), (200.0, spine.top(200.0) + 0.2), (200.0, 200.0),
                                (-200.0, 200.0)]))           # 0.2 mm over the spine's sloped top
    hole = cyl((x, 0, spine.top(x) - 1.0), (0, 0, 1), 30.0, 3.4)
    end = K.FRONT_IN if sx > 0 else K.REAR_IN
    lo, hi = sorted((end - sx * 2.0, end + sx * 20.0))
    slot = plan([(lo, -spine.BEAM_Y - 0.6), (hi, -spine.BEAM_Y - 0.6), (hi, spine.BEAM_Y + 0.6), (lo, spine.BEAM_Y + 0.6)])
    d = spine.BEAM_D + 1.0
    band = side([(-200.0, spine.top(-200.0) + 0.45), (200.0, spine.top(200.0) + 0.45), (200.0, spine.top(200.0) - d),
                 (-200.0, spine.top(-200.0) - d)])
    slot = slot.intersect(band)
    return boss, hole, slot


def _finish(blocks, x0, x1, xs, lines, roof, sx):
    if sx > 0:
        h = shell(blocks, K.SKIN).fuse(union(slabs(x0, x1, ZS_FRONT, cut0=False)))
    else:
        h = shell(blocks, K.SKIN).fuse(union(slabs(x0, x1, ZS_REAR, cut1=False)))
    h = engrave(h, blocks, [slot_x(x) for x in lines] + [slot_y(y) for y in (-40.0, 40.0)], 0.6)
    h = h.cut(bands(x0 - 1.0, x1 + 1.0))
    t, holes = tubes(outer(blocks), xs)
    boss, hole, slot = spine_seat(sx, roof)
    h = h.cut(slot).fuse(t).fuse(boss.intersect(outer(blocks)))          # flush with the sloped roof
    return h.cut(holes).cut(hole).clean()


def front():
    bl = front_blocks()
    import spine
    return _finish(bl, K.FRONT_IN, 76.0, (88.0,), (), K.z_top(spine.SCREW_X[0]), 1), bl


def rear():
    bl = rear_blocks()
    h = _finish(bl, -100.0, K.REAR_IN, (-88.0,), (-90.0,), K.TOP_DECK, -1)
    sx, sy = K.SWITCH["x"], K.SWITCH["y"]                  # a port over the rocker switch, with a collar
    hole = box(sx - 7.6, sx + 12.0, sy - 11.0, sy + 11.0, 34.0, 90.0)
    wall = box(sx - 9.2, sx + 13.6, sy - 12.6, sy + 12.6, K.TOP_DECK - WELL, 90.0).intersect(outer(bl)).cut(hole)
    hexa, sleeve = mast_socket()
    h = h.cut(hole).fuse(wall).fuse(sleeve.intersect(outer(bl)))
    _, drivers = tubes(outer(bl), (-88.0,))                    # the collar must not narrow the screwdriver hole
    return h.cut(hole).cut(hexa).cut(drivers).clean(), bl


def mast_socket():
    """A hex socket through the roof for the mast, with a 10 mm sleeve under the roof."""
    import math
    x, y = MAST_AT
    r = MAST_AF / math.sqrt(3.0) + 0.1
    hexa = plan([(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in range(0, 360, 60)])
    sleeve = cyl((x, y, K.TOP_DECK - 20.0), (0, 0, 1), 30.0, MAST_AF + 4.4)
    return hexa, sleeve


def pocket_skin(blocks, depth=0.8):
    return skin(blocks, depth)
