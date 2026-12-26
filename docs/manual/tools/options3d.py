"""The optional parts for the pictures. None of them is in the assembly's STEP file: the two printed ones are read
from their own STEP files, the bought ones are drawn from hardware/cad/hull (voice.py, head.py), same frame.
Mesh names start with opt_; the sizes of the bought parts are catalogue values, [measure]."""
import os

import numpy as np
import pyvista as pv

from hardware import box, screw, _cyl
from step2mesh import mesh

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
BOX = (-72.6, -5.8, 44.5)            # voice.BOX_AT: middle of the speaker box's underside
LID_Z = 64.1                         # underside of its lid, where the two screws go up
BOSS = ((-79.0, -21.6), (-60.0, -21.6))
SLEEVE = [(90, -16, 24), (99, -17, 15), (102, -17, 6), (105, -15, 12)]      # head.cable_path()
PINS = {"SDA": (58.6, -12.7), "SCL": (56.0, -12.7), "GND": (38.3, -12.7), "VCC": (35.7, 12.7)}  # antenna to the front
WIRE = {"SDA": "wire_yellow", "SCL": "wire_orange", "GND": "wire_black", "VCC": "wire_red"}


def printed(name):
    from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader()
    r.ReadFile(os.path.join(ROOT, "hardware", "cad", "step", "1-body", name + ".step"))
    r.TransferRoots()
    return mesh(r.OneShape())


def wire(points, dia=1.3):
    return pv.Spline(np.array(points, float), 80).tube(radius=dia / 2, n_sides=14).triangulate()


def display():
    out = {"opt_oled/mask_blue": box(128.1, 129.3, -13.5, 13.5, 5.35, 32.65), "opt_oled/screen": box(129.3, 130.8, -13.35, 13.35, 9.85, 29.15),
           "opt_oled/lens": box(130.8, 130.85, -10.87, 10.87, 15.07, 25.93)}
    for i, name in enumerate(("GND", "VCC", "SCL", "SDA")):
        y = -3.81 + 2.54 * i
        out["opt_oled/gold.%d" % i] = _cyl((127.6, y, 31.1), (128.1, y, 31.1), 1.8)
        out["opt_eyewire_%s/%s" % (name, WIRE[name])] = wire([(127.8, y, 31.1), (124, y, 32.6), (114, y - 2, 32.6), (106, y * 0.6 - 9, 28),
                                                              (103.5, -14 + y * 0.2, 20), (104.6, -15 + y * 0.2, 12.5)])
        x, py = PINS[name]
        out["opt_deckwire_%s/%s" % (name, WIRE[name])] = wire([(90.5, -16 + y * 0.2, 23.6), (84, -17 + y * 0.3, 32), (x + 9, py * 0.9 - 1, 45), (x, py, 45), (x, py, 37)])
    for i, (y, z) in enumerate(((-12, 7), (12, 7), (-12, 31), (12, 31)), 1):
        out["opt_oled/steel_dark.hole%d" % i] = _cyl((128.0, y, z), (128.1, y, z), 2.6)
        if i == 2:
            continue                                    # this post ends in the hole of the yellow window: glue, no screw
        out["opt_m2_%d" % i] = _cyl((126.7, y, z), (128.1, y, z), 3.6) + _cyl((128.1, y, z), (131.1, y, z), 2.0)
    out["opt_sleeve"] = wire(SLEEVE, 4.0)
    return out


def tail():
    x, y, z = BOX
    out = {"opt_box": printed("hull_voice_box"), "opt_lid": printed("hull_voice_lid"),
           "opt_speaker/alu_black": box(x - 15, x + 15, y - 10, y + 10, z + 1.6, z + 4.6), "opt_speaker/steel.magnet": _cyl((x, y, z + 4.6), (x, y, z + 6.1), 12),
           "opt_amp/mask_red": box(x - 11, x + 11, -20.4, -18.8, 44.1, 62.1), "opt_amp/chip": box(x - 3, x + 3, -21.6, -20.4, 51, 57),
           "opt_amp/plastic_white.tape": box(x - 10, x + 10, -18.8, -17.6, 45, 61),
           "opt_buzzer/mask_black": box(-100.3, -98.7, -9.25, 9.25, 42.5, 57.5), "opt_buzzer/plastic_black.can": _cyl((-108.3, 0, 50), (-100.3, 0, 50), 12),
           "opt_buzzer/steel_dark.hole": _cyl((-108.4, 0, 50), (-108.3, 0, 50), 2.4)}
    out["opt_buzzwire_s/wire_yellow"] = wire([(-98.7, 6.5, 47), (-94, 6.5, 45), (-86, 8, 41), (-76, 8, 39)])
    out["opt_buzzwire_g/wire_black"] = wire([(-98.7, 4, 47), (-94, 4, 44), (-86, 6, 40), (-76, 6, 38)])
    for i, (bx, by) in enumerate(BOSS, 1):
        for k, m in screw((bx, by, LID_Z), (0, 0, -1), 6).items():
            out["%s6_box_%d" % (k, i)] = m
    for i in range(6):                                  # steel for the balance, on the inside of the lid
        px, py = x - 11.5 + 8.0 * (i % 3), y - 5.0 + 8.0 * (i // 3)
        out["opt_steel_%d" % i] = _cyl((px, py, LID_Z - 2.4), (px, py, LID_Z), 6.3, 6)
    return out


def on_deck():
    x, y, z = 52.0, 25.5, 21.6           # flat deck beside the ESP32, 17 mm wide on each side of it
    out = {"opt_imu/mask_blue": box(x - 12.5, x + 12.5, y - 7.5, y + 7.5, z, z + 1.6), "opt_imu/chip": box(x - 1.5, x + 1.5, y - 1.0, y + 2.0, z + 1.6, z + 2.5),
           "opt_imu/plastic_white.tape": box(x - 11, x + 11, y - 6.5, y + 6.5, 21.0, z)}
    for i in range(10):
        out["opt_imu/gold.%d" % i] = _cyl((x - 11.4 + 2.54 * i, y - 6.2, z + 1.6), (x - 11.4 + 2.54 * i, y - 6.2, z + 1.75), 1.6)
    # the driver stage of the buzzer: a strip of perforated board on the other side of the ESP32
    out["opt_stage/plastic_ivory"] = box(38, 66, -33, -18, 21.6, 23.2)
    out["opt_stage/plastic_black.npn"] = _cyl((46, -25, 23.2), (46, -25, 28.5), 4.8)
    out["opt_stage/plastic_red.diode"] = _cyl((52, -29, 24.6), (56, -29, 24.6), 1.9)
    out["opt_stage/plastic_blue.cap"] = _cyl((61, -24, 23.2), (61, -24, 33), 5)
    for i, py in enumerate((-21.5, -24.5, -27.5)):
        out["opt_stage/plastic_ivory.r%d" % i] = _cyl((50, py, 24.6), (56, py, 24.6), 2.2)
    return out


def meshes():
    return {**display(), **tail(), **on_deck()}
