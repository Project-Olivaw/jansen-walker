"""Bought parts that the STEP file does not carry: screws, washers, inserts, boards, battery.

Positions follow hardware/cad/fusion/walker_checks.py (leg fasteners) and walker_params.py (body).
Frame: x forward, y left, z up, origin midway between the axles at axle height.
"""
import numpy as np
import pyvista as pv

WALL_Y = 35.0          # outer face of a side wall
AX = 32.0              # axle x, front (+) and rear (-)
LAY_X, LAY_Y, LAY_Z = 7.0, 11.5, 16.0
# joint offsets from the axle (forward, up) at the two crank angles of the assembly pose
S0 = dict(O=(0, 0), A=(-15, 0), B=(38, -7.8), C=(24.01, 31.27), D=(74.79, 8.14),
          E=(26.95, -45.52), F=(59.23, -28.05), G=(43.16, -91.76))
S180 = dict(O=(0, 0), A=(15, 0), B=(38, -7.8), C=(54.93, 30.09), D=(75.60, -21.75),
            E=(65.32, -36.06), F=(96.76, -54.98), G=(33.73, -73.52))
# leg number -> (axle sign, side sign, joint table)
LEGS = {1: (1, 1, S0), 2: (1, -1, S180), 3: (-1, 1, S180), 4: (-1, -1, S0)}


def joint(leg, name):
    """World (x, z) of a joint of a leg."""
    fr, _, tab = LEGS[leg]
    return fr * (AX + tab[name][0]), tab[name][1]


def _cyl(p0, p1, dia, n=28):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    return pv.Cylinder(center=(p0 + p1) / 2, direction=p1 - p0, radius=dia / 2,
                       height=float(np.linalg.norm(p1 - p0)), resolution=n).triangulate()


def screw(seat, out, length, washer=True):
    """Button-head M3. `seat` is the point under the washer, `out` the unit vector towards the head."""
    seat, out = np.array(seat, float), np.array(out, float)
    under = seat + out * (0.5 if washer else 0.0)
    parts = {"scr": _cyl(under, under + out * 1.65, 5.7) + _cyl(under - out * length, under, 3.0)}
    if washer:
        parts["wsh"] = _cyl(seat, under, 7.0)
    return parts


def insert(mouth, into, length=5.7):
    """Brass insert whose open end is at `mouth`, pressed along `into`."""
    mouth, into = np.array(mouth, float), np.array(into, float)
    return _cyl(mouth, mouth + into * length, 4.6, 20)


def box(x0, x1, y0, y1, z0, z1):
    return pv.Box(bounds=(x0, x1, y0, y1, z0, z1)).triangulate()


def leg_hardware(leg):
    """name -> mesh for every screw, washer and insert of one leg (names end in _<leg>)."""
    _, s, _ = LEGS[leg]
    out, Y = {}, np.array([0, s, 0.0])

    def at(n, off):
        x, z = joint(leg, n)
        return np.array([x, s * (WALL_Y + off), z])

    def add(tag, seat, length, washer=True):
        for k, m in screw(seat, Y, length, washer).items():
            out["%s%d_%s_%d" % (k, length, tag, leg)] = m
    add("A", at("A", LAY_Z), 16)
    add("O", at("O", 4.5), 20, washer=False)
    for n in "CDF":
        add(n, at(n, LAY_Y + 8.6), 8)
        out["ins_%s_%d" % (n, leg)] = insert(at(n, LAY_Y), Y)
    add("E", at("E", LAY_X + 13.1), 12)
    out["ins_E_%d" % leg] = insert(at("E", LAY_X), Y)
    add("B", at("B", 20.2), 20)
    out["ins_B_%d" % leg] = insert(at("B", -0.5), Y)                 # in the post, flange end
    out["ins_A_%d" % leg] = insert(at("A", 6.5), -Y)                 # in the crank, arrow face
    out["ins_O_%d" % leg] = insert(at("O", -8 - 2.6), -Y)            # in the coupler
    for i, sg in enumerate((-1, 1)):
        p = at("B", 0.0) + np.array([sg * 10.0, 0, 0])
        add("P%d" % i, p, 8, washer=False)
        out["ins_P%d_%d" % (i, leg)] = insert(p - Y * 2.0, -Y)       # in the wall, behind the flange
    return out


def body_hardware():
    """Screws and inserts of the tub, deck and tray, plus boards, switch and battery."""
    out, Z = {}, np.array([0, 0, 1.0])
    k = 0
    for sx in (1, -1):
        for sy in (1, -1):
            k += 1
            c = np.array([sx * 58.0, sy * 20.0, 0])
            for kk, m in screw(c + Z * 14.25, Z, 12, False).items():
                out["%s12_clamp_%d" % (kk, k)] = m
            out["ins_clamp_%d" % k] = insert(c + Z * 11.05, -Z)
            for kk, m in screw(c - Z * 24.0, -Z, 8, False).items():
                out["%s8_tray_%d" % (kk, k)] = m
            out["ins_tray_%d" % k] = insert(c - Z * 21.0, Z)
            d = np.array([sx * 88.0, sy * 26.0, 0])
            for kk, m in screw(d + Z * 21.0, Z, 8, False).items():
                out["%s8_deck_%d" % (kk, k)] = m
            out["ins_deck_%d" % k] = insert(d + Z * 18.0, -Z)
            e = np.array([2.0 + sx * 18.5, sy * 18.5, 0])
            for kk, m in screw(e + Z * 26.6, Z, 6, False).items():
                out["%s6_l298n_%d" % (kk, k)] = m
            out["ins_l298n_%d" % k] = insert(e + Z * 25.0, -Z)
    # L298N: board, heat sink, terminal blocks
    out["pcb_l298n"] = box(-19.5, 23.5, -21.5, 21.5, 25.0, 26.6)
    out["blk_l298n_sink"] = box(-17, -5, -12, 12, 26.6, 50.0)
    out["trm_l298n_a"] = box(4, 14, -21, -13, 26.6, 37)
    out["trm_l298n_b"] = box(4, 14, 13, 21, 26.6, 37)
    out["trm_l298n_c"] = box(15, 23, -8, 8, 26.6, 37)
    # ESP32 DevKit V1, pins up
    out["pcb_esp32"] = box(53.5 - 26, 53.5 + 26, -14.25, 14.25, 27.0, 28.6)
    out["blk_esp32_can"] = box(53.5 + 4, 53.5 + 22, -8, 8, 25.8, 27.0)
    for sy in (-1, 1):
        out["hdr_esp32_%d" % sy] = box(53.5 - 19, 53.5 + 19, sy * 12.7 - 1.2, sy * 12.7 + 1.2, 28.6, 37.0)
    # buck module
    out["pcb_buck"] = box(-45.5 - 21.5, -45.5 + 21.5, -10.5, 10.5, 24.0, 25.6)
    out["blk_buck_coil"] = box(-52, -42, -6, 6, 25.6, 33)
    out["trm_buck_cap"] = _cyl((-33, 0, 25.6), (-33, 0, 36), 8)
    # rocker switch and battery
    out["swt_rocker"] = box(-82.5, -69.5, 9, 29, 12, 24.5)
    out["bat_pack"] = box(-53, 53, -17, 17, -47.0, -23.0)
    return out


def hull_hardware():
    """Screws and inserts the Vanguard hull adds (hardware/cad/hull/): the deck screws again as
    M3 x 12 through the masses' feet, the chin to the keel, the head to the chin, the spine through
    the roofs. Positions from hardware/cad/hull (keel.CHIN_BOSS, head.SCREWS, spine.SCREW_X)."""
    out, X, Z = {}, np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    k = 0
    for sx in (1, -1):
        for sy in (1, -1):
            k += 1
            d = np.array([sx * 88.0, sy * 26.0, 0])
            for kk, m in screw(d + Z * 25.0, Z, 12, False).items():
                out["%s12_mass_%d" % (kk, k)] = m
    for i, y in enumerate((15.0, -15.0), 1):
        for kk, m in screw((100.0, y, 6.0), X, 8, False).items():
            out["%s8_chin_%d" % (kk, i)] = m
        out["ins_chin_%d" % i] = insert((97.0, y, 6.0), -X)
    for i, x in enumerate((110.0, 122.0), 1):
        for kk, m in screw((x, 0.0, 0.0), -Z, 8, False).items():
            out["%s8_head_%d" % (kk, i)] = m
        out["ins_head_%d" % i] = insert((x, 0.0, 3.0), Z)
    for i, (x, roof, top) in enumerate(((58.0, 60.06, 58.46), (-50.0, 70.0, 68.4)), 1):
        for kk, m in screw((x, 0.0, roof), Z, 8, False).items():
            out["%s8_spine_%d" % (kk, i)] = m
        out["ins_spine_%d" % i] = insert((x, 0.0, top), -Z)
    return out
