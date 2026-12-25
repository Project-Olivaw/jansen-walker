"""Pictures for the cover, the parts pages, the fit tests and the inserts."""
import os
import shutil

import numpy as np
import pyvista as pv
import hardware as hw
from PIL import Image, ImageDraw, ImageFont
from scene import shot



def beside(names, out):
    """Pictures of one step next to each other, numbered in the order of the work."""
    pics = [Image.open(n).convert("RGB") for n in names]
    gap, top = 60, 60
    sheet = Image.new("RGB", (sum(p.width for p in pics) + gap * (len(pics) - 1), max(p.height for p in pics) + top), "white")
    draw, x = ImageDraw.Draw(sheet), 0
    for i, p in enumerate(pics, 1):
        sheet.paste(p, (x, top + (sheet.height - top - p.height) // 2))
        draw.ellipse((x + 4, 4, x + 52, 52), fill=(30, 30, 30))
        draw.text((x + 28, 28), str(i), fill="white", font=ImageFont.load_default(34), anchor="mm")
        x += p.width + gap
    sheet.save(out)


BENCH = [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]     # left side lying down, outer face up
BENCH_IN = [[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]]  # left side, inner face up
FLIP = [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1]]     # robot on its back
LEGVIEW = (-0.45, 1.0, 1.25)

THUMBS = {  # name -> (pattern, view, turn)
    "hull_keel": ("hull_keel", (1, -1.3, 1.1), None), "hull_deck": ("hull_deck", (1, -1.3, 1.1), None),
    "hull_front": ("hull_front hull_inlay_chevrons", (1, -1.3, 1.1), None),
    "hull_rear": ("hull_rear hull_name_plate hull_model_plate hull_inlay_number hull_inlay_hazard*", (-1, -1.3, 1.1), None),
    "hull_spine": ("hull_spine", (1, -1.3, 1.1), None),
    "hull_head": ("hull_head hull_bezel hull_eye_blank hull_status", (1, -1.3, 0.6), None),
    "hull_chin": ("hull_chin", (1, -1.3, 0.8), None), "hull_mast": ("hull_mast", (1, -1.3, 0.8), None),
    "hull_battery_spacer": ("hull_battery_spacer", (1, -1.3, 0.9), None),
    "battery_tray": ("battery_tray_1", (1, -1.3, 1.1), None), "motor_clamp": ("motor_clamp_1", (1, -1.3, 1.1), None),
    "coupler": ("coupler_1", (1, 1.4, 0.7), None), "crank": ("crank_1", (0.5, 1.4, 0.7), None),
    "pivot_post": ("pivot_post_1", (0.8, 1.4, 0.7), None), "pin_spacer": ("pin_spacer_1", (0.5, 1.4, 0.7), None),
    "chain_link": ("chain_link_3", (0.7, -1.2, 1.0), None),
    "bar_k_L": ("bar_k_L_1", LEGVIEW, BENCH), "bar_k_R": ("bar_k_R_2", LEGVIEW, BENCH),
    "bar_j": ("bar_j_1", LEGVIEW, BENCH), "bar_c": ("bar_c_1", LEGVIEW, BENCH), "bar_f": ("bar_f_1", LEGVIEW, BENCH),
    "upper_triangle_L": ("upper_triangle_L_1", LEGVIEW, BENCH), "upper_triangle_R": ("upper_triangle_R_2", LEGVIEW, BENCH),
    "lower_triangle_L": ("lower_triangle_L_1", LEGVIEW, BENCH), "lower_triangle_R": ("lower_triangle_R_2", LEGVIEW, BENCH),
    "foot_pad": ("foot_pad_1", (1, 1.4, 0.9), None),
    "brg_627": ("brg_627_1", (0.6, 1.4, 0.6), None), "brg_623": ("brg_623_1", (0.6, 1.4, 0.6), None),
    "tt_motor": ("tt_motor_1 tt_shaft_1", (1, -1.3, 0.9), None),
    "l298n": ("*_l298n pcb_l298n blk_l298n_sink trm_l298n_*", (1, -1.3, 1.0), None),
    "esp32": ("*_esp32 pcb_esp32 hdr_esp32_* blk_esp32_can", (1, -1.3, 1.0), None),
    "buck": ("pcb_buck blk_buck_coil trm_buck_cap", (1, -1.3, 1.0), None),
    "battery": ("bat_pack", (1, -1.3, 1.0), None), "switch": ("swt_rocker", (1, -1.3, 1.0), None),
}


def fit_parts(P, stl):
    """The three test pieces with the bought parts that go into them, in their own small frame."""
    F = {}
    F["chassis_fitb"] = pv.read(os.path.join(stl, "0-test-fits", "fit_bearing.stl"))
    foot = 15.68                                             # the seat's axis above the foot (cad/seats.py, corner)
    F["brg_627_f"] = P["brg_627_1"].translate((-32, -27, foot), inplace=False)
    F["bar_fitj"] = pv.read(os.path.join(stl, "4-legs", "bar_j.stl")).translate((60.05, 0, 0), inplace=False)   # its big eye at x 36
    F["brg_623_f"] = P["brg_623_1"].translate((-17, -42, 0), inplace=False).transform(np.array(BENCH, float), inplace=False).translate((36, 0, 0), inplace=False)
    F["coupler_fits"] = pv.read(os.path.join(stl, "0-test-fits", "fit_shaft.stl"))
    boss, eye = pv.read(os.path.join(stl, "0-test-fits", "fit_pivot.stl")).split_bodies()
    F["bar_fitp"] = boss.extract_surface(algorithm=None)
    eye = eye.extract_surface(algorithm=None).translate((0, -22, -2), inplace=False)
    eye = eye.rotate_y(180, inplace=False).rotate_z(180, inplace=False).translate((0, 0, 6.4), inplace=False)
    F["upper_triangle_fitp"] = eye
    F["ins_fitp"] = hw.insert((0, 0, 0), (0, 0, 1))
    for k, m in hw.screw((0, 0, 8.6), (0, 0, 1), 8).items():
        F[k + "8_fitp"] = m
    return F


def render(P, out, root):
    stl = os.path.join(root, "hardware", "cad", "stl")
    o = lambda n: os.path.join(out, n + ".png")
    # the cover and the README take the colour render of the walker with its hull
    # (docs/design/work/stage-b/render.sh); the line drawing stays as hero-line
    shot(P, o("hero-line"), old="*", pale=False, view=(1, -1.3, 0.7), size=(1700, 1250))
    colour = os.path.join(root, "docs", "design", "img", "hull-hero.png")
    shutil.copy(colour if os.path.exists(colour) else o("hero-line"), o("hero"))
    shot(P, o("hero-side"), old="*", pale=False, view=(0.02, 1, 0.12), size=(1700, 1000))
    legs = lambda n: "*_%d bar_*_L_%d bar_*_R_%d" % (n, n, n)
    L = {1: "bar_k_L_1 bar_j_1 bar_c_1 bar_f_1 upper_triangle_L_1 lower_triangle_L_1 foot_pad_1 brg_623_1 brg_623_2 pin_spacer_1 pin_spacer_2 pin_spacer_3 scr*_[ABCDEF]_1 wsh*_[ABCDEF]_1",
         2: "bar_k_R_1 bar_j_2 bar_c_2 bar_f_2 upper_triangle_R_1 lower_triangle_R_1 foot_pad_2 brg_623_3 brg_623_4 pin_spacer_4 pin_spacer_5 pin_spacer_6 scr*_[ABCDEF]_2 wsh*_[ABCDEF]_2",
         3: "bar_k_R_2 bar_j_3 bar_c_3 bar_f_3 upper_triangle_R_2 lower_triangle_R_2 foot_pad_3 brg_623_5 brg_623_6 pin_spacer_7 pin_spacer_8 pin_spacer_9 scr*_[ABCDEF]_3 wsh*_[ABCDEF]_3",
         4: "bar_k_L_2 bar_j_4 bar_c_4 bar_f_4 upper_triangle_L_2 lower_triangle_L_2 foot_pad_4 brg_623_7 brg_623_8 pin_spacer_10 pin_spacer_11 pin_spacer_12 scr*_[ABCDEF]_4 wsh*_[ABCDEF]_4"}
    P["_legs"] = L
    deck = "hull_deck *_l298n* *_esp32* pcb_* blk_* trm_* hdr_* swt_* scr8_deck_* scr6_*"
    tray = "battery_tray_1 bat_pack scr8_tray_* hull_battery_spacer"
    hull = ("hull_front hull_rear hull_spine hull_head hull_chin hull_bezel hull_eye_blank hull_status hull_mast "
            "hull_name_plate hull_model_plate hull_inlay_* hull_caps")
    drive = "tt_* coupler_* chain_*"
    body = "hull_keel brg_627_* pivot_post_* crank_* motor_clamp_* scr12_clamp_* scr8_P* scr20_O_*"
    shot(P, o("map"), pale=False, view=(1, -1.3, 0.75), size=(1700, 1500), new=[
        (body, (0, 0, 0)), (drive, (0, 0, 62), (0, 0, 0), "none"), (deck, (0, 0, 125), (0, 0, 0), "none"),
        (tray, (0, 0, -55), (0, 0, 0), "none"), (hull, (0, 0, 215), (0, 0, 0), "none"),
        (L[1] + " " + L[3], (0, 60, 0), (0, 0, 0), "none"), (L[2] + " " + L[4], (0, -60, 0), (0, 0, 0), "none")],
        labels=[("A  drive unit", (0, 0, 75), (-250, -40)), ("B  keel", (-97, -35, 0), (-150, 60)),
                ("C  leg x 4", (100, -110, -40), (120, 60)), ("E  deck", (60, 0, 150), (200, -30)),
                ("F  battery", (-60, -25, -95), (-150, 60)), ("G  hull", (-90, -40, 265), (-170, -20))], lsize=40)
    for name, (pat, view, turn) in THUMBS.items():
        shot(P, o("part-" + name), old=pat, pale=False, view=view, turn=turn, size=(700, 600))
    # fit tests
    F = fit_parts(P, stl)
    v = (0.9, -1.3, 0.9)
    shot(F, o("fit-bearing"), old="chassis_fitb bar_fitj", new=[("brg_627_f", (0, -26, 0)), ("brg_623_f", (0, 0, 22))],
         view=v, size=(1100, 800), labels=[("627ZZ", (0, -26, 27), (-70, -40)), ("623ZZ", (36, 0, 26), (70, -40))])
    shot(F, o("fit-bearing-done"), old="chassis_fitb bar_fitj brg_627_f brg_623_f", pale=False, view=v, size=(1100, 800))
    shot(F, o("fit-shaft"), old="coupler_fits", pale=False, view=(0.9, -1.3, 1.3), size=(700, 600),
         labels=[("motor shaft in here", (0, 0, 17.3), (90, -70))])
    shot(F, o("fit-shaft-under"), old="coupler_fits", pale=False, view=(0.9, -1.3, -1.3), size=(700, 600),
         labels=[("crank key in here", (0, 0, 0), (90, 70))])
    shot(F, o("fit-pivot-1"), old="bar_fitp", new=[("ins_fitp", (0, 0, 16))], turn=FLIP, view=v, size=(800, 600),
         labels=[("flat face up", (12, 0, 0), (60, 60))])
    shot(F, o("fit-pivot-2"), old="bar_fitp", view=v, size=(800, 700),
         new=[("upper_triangle_fitp", (0, 0, 12)), ("wsh8_fitp", (0, 0, 22)), ("scr8_fitp", (0, 0, 34))],
         labels=[("counterbore down", (8, 0, 17), (130, -10))])
    beside([o("fit-pivot-1"), o("fit-pivot-2")], o("fit-pivot"))
    # inserts
    for n, pat in (("j", "bar_j_1 ins_C_1"), ("f", "bar_f_1 ins_D_1 ins_F_1"), ("k", "bar_k_L_1 ins_E_1")):
        bar, ins = pat.split(" ", 1)
        shot(P, o("ins-bar-" + n), old=bar, new=[(ins, (0, 0, 16), (0, 0, 0), "each")], turn=BENCH_IN, view=(-0.45, -1.0, 1.25), size=(800, 600))
    shot(P, o("ins-crank"), old="crank_1", new=[("ins_A_1", (0, 0, 16))], turn=BENCH, view=LEGVIEW, size=(700, 600))
    shot(P, o("ins-coupler"), old="coupler_1", new=[("ins_O_1", (0, 0, 22))], turn=BENCH, view=LEGVIEW, size=(700, 600))
    shot(P, o("ins-post"), old="pivot_post_1", new=[("ins_B_1", (0, 0, 18))], turn=BENCH_IN, view=(-0.45, -1.0, 1.25), size=(700, 600))
    shot(P, o("ins-chassis-top"), old="hull_keel", view=(1, 1.5, 1.3), size=(1500, 1000), new=[
        ("ins_clamp_*", (0, 0, 30), (0, 0, 0), "each"), ("ins_deck_*", (0, 0, 24), (0, 0, 0), "each"),
        ("ins_P?_1 ins_P?_3", (0, 22, 0), (0, 0, 0), "each")],
        labels=[("4 x deck", (88, 26, 46), (80, -30)), ("4 x motor clamp", (-58, -20, 44), (-120, -50)),
                ("4 x post, each side", (-22, 58, -8), (-140, 70))])
    shot(P, o("ins-chassis-under"), old="hull_keel", turn=FLIP, view=(1, 1.5, 1.3), size=(1500, 900),
         new=[("ins_tray_*", (0, 0, 26), (0, 0, 0), "each")], labels=[("4 x battery tray", (58, -20, -50), (110, -40))])
    shot(P, o("ins-keel-chin"), old="hull_keel", view=(1, -1.2, 0.5), size=(1100, 800),
         new=[("ins_chin_*", (24, 0, 0), (0, 0, 0), "each")], labels=[("2 x chin, front face", (97, -15, 6), (120, 60))])
    shot(P, o("ins-head"), old="hull_head", turn=FLIP, view=(1, -1.2, 1.0), size=(900, 700),
         new=[("ins_head_*", (0, 0, -18), (0, 0, 0), "each")], labels=[("2 x rail, from below", (116, 0, 3), (110, 60))])
    shot(P, o("ins-spine"), old="hull_spine", view=(1, -1.3, 1.1), size=(1100, 700),
         new=[("ins_spine_*", (0, 0, 22), (0, 0, 0), "each")], labels=[("2 x beam top", (58, 0, 58.5), (120, -50))])
    shot(P, o("ins-deck"), old="hull_deck", new=[("ins_l298n_*", (0, 0, 22), (0, 0, 0), "each")], view=(1, -1.3, 1.2), size=(1300, 800))
