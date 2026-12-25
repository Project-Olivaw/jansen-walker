"""Pictures for the build steps: drive unit, chassis, legs, electronics, battery."""
import os
import numpy as np
from scene import shot
from shots_a import BENCH, FLIP, LEGVIEW

MIRROR = (np.diag([-1.0, 1, 1, 1]) @ np.array(BENCH, float)).tolist()
E0 = (0, 0, 0)


def render(P, out, root):
    stl = os.path.join(root, "hardware", "cad", "stl")
    o = lambda n: os.path.join(out, n + ".png")
    L = P["_legs"]
    top, left = (1, -1.3, 1.1), (1, 1.5, 0.9)
    # ---- A: drive unit
    shot(P, o("a1"), old="tt_motor_1 tt_shaft_1", new=[("coupler_1 ins_O_1", (0, 26, 0)), ("coupler_2 ins_O_2", (0, -26, 0))],
         view=(1, -1.3, 0.9), size=(1300, 800), labels=[("socket with two flats onto the shaft", (32, 40, 0), (190, -120))])
    shot(P, o("a2"), old="chain_link_1 chain_link_2 chain_link_3 chain_pin_2 chain_pin_3",
         new=[("chain_link_4", (14, 0, 0)), ("chain_pin_4", (0, -16, 0))], view=(0.6, -1.3, 0.8), size=(1300, 700),
         labels=[("pin: 1.75 mm filament, 10 mm long", (-8, 0, 13), (-60, 110))])
    shot(P, o("a3"), old="tt_* coupler_*", new=[("chain_link_* chain_pin_*", E0)], view=(0.5, -1.3, 1.0), size=(1500, 900),
         arrows=[((-32, -40, 30), (32, -40, 30)), ((32, -40, 30), (-32, -40, 30))],
         labels=[("64 mm", (0, -40, 30), (0, -34)), ("26 links", (0, 21, 14), (60, -90))])
    shot(P, o("a3-dots"), old="tt_* coupler_*", view=(0, -1, 0), size=(1500, 700),
         labels=[("dot up", (32, -21, 9.6), (110, -120)), ("one tooth out", (-37.6, -21, 7.8), (-190, -120))])
    # ---- B: chassis
    shot(P, o("b1"), old="hull_keel", view=(1, 1.5, 1.3), size=(1500, 950),
         new=[("brg_627_1 brg_627_3", (0, -24, 0), E0, "each"), ("brg_627_2 brg_627_4", (0, 24, 0), E0, "each")],
         labels=[("4 x 627ZZ, from the inside", (-32, 6, 0), (-60, -210))])
    shot(P, o("b2"), old="hull_keel brg_627_*", view=left, size=(1500, 900),
         new=[("pivot_post_1 pivot_post_3 ins_B_1 ins_B_3", (0, 22, 0), E0, "each"), ("scr8_P?_1 scr8_P?_3", (0, 52, 0), E0, "none")])
    shot(P, o("b3"), old="hull_keel brg_627_* pivot_post_* scr8_P*", view=top, size=(1500, 1200),
         new=[("tt_* coupler_* chain_*", (0, 0, 70))])
    shot(P, o("b4"), old="hull_keel brg_627_* pivot_post_* scr8_P* tt_* coupler_* chain_*", view=top, size=(1500, 1000),
         new=[("motor_clamp_*", (0, 0, 26), E0, "each"), ("scr12_clamp_*", (0, 0, 50), E0, "none")])
    base = "hull_keel brg_627_* pivot_post_* scr8_P* tt_* coupler_* chain_* motor_clamp_* scr12_clamp_*"
    shot(P, o("b5"), old=base, view=left, size=(1500, 900),
         new=[("crank_1 crank_3 ins_A_1 ins_A_3", (0, 26, 0), E0, "each"), ("scr20_O_1 scr20_O_3", (0, 60, 0), E0, "none")])
    shot(P, o("b6"), old=base, new=[("crank_* scr20_O_*", E0)], view=(0, 0, 1), up=(1, 0, 0), size=(1100, 1300),
         arrows=[((32, 50, 0), (12, 50, 0)), ((-32, 50, 0), (-52, 50, 0)), ((32, -50, 0), (52, -50, 0)), ((-32, -50, 0), (-12, -50, 0))],
         labels=[("FRONT", (110, 0, 20), (0, 0)), ("LEFT", (0, 75, 0), (0, 0)),
                 ("RIGHT", (0, -75, 0), (0, 0))], lsize=30)
    shot(P, o("b6-side"), old=base, new=[("crank_1 crank_3 scr20_O_1 scr20_O_3", E0)], view=(0, 1, 0), size=(1500, 700),
         labels=[("FRONT", (124, 50, 0), (0, 0)), ("level", (17, 50, 0), (-120, 170)), ("one tooth behind", (-44.1, 50, -8.8), (160, 160))])
    # ---- C: one leg on the bench (leg 1, outer face up)
    k, j, f, c = "bar_k_L_1 ins_E_1", "bar_j_1 ins_C_1", "bar_f_1 ins_D_1 ins_F_1", "bar_c_1"
    lv = dict(turn=BENCH, view=LEGVIEW)
    shot(P, o("c1"), new=[(k, E0, (0, 0, 0)), ("brg_623_1", (0, 0, 18)), (j, E0, (-55, 0, -4.5)), ("brg_623_2", (0, 0, 18), (-55, 0, -4.5))],
         size=(1400, 800), labels=[("bar k", (45, 42, -30), (90, 40)), ("bar j", (-12, 46.5, 22), (-90, -30))], **lv)
    shot(P, o("c2"), old=k + " brg_623_1", new=[(c, (0, 0, 20))], size=(1300, 800),
         labels=[("boss E", (59, 55, -45.5), (110, 40)), ("counterbore down", (66, 70, -22), (120, -40))], **lv)
    shot(P, o("c3"), old=k + " brg_623_1 " + c, size=(1400, 950),
         new=[(f, E0), ("lower_triangle_L_1", (0, 0, 22)), ("wsh12_E_1 wsh8_F_1", (0, 0, 34), E0, "none"),
              ("scr12_E_1 scr8_F_1", (0, 0, 50), E0, "none")],
         labels=[("E", (59, 110, -45.5), (-70, -10)), ("F", (91.2, 110, -28), (70, -30)), ("bar f", (106, 50, 8), (90, -30))], **lv)
    done3 = k + " brg_623_1 " + c + " " + f + " lower_triangle_L_1 wsh12_E_1 wsh8_F_1 scr12_E_1 scr8_F_1"
    shot(P, o("c4"), old=done3, size=(1400, 1000),
         new=[(j + " brg_623_2", E0), ("upper_triangle_L_1", (0, 0, 22)), ("wsh8_C_1 wsh8_D_1", (0, 0, 34), E0, "none"),
              ("scr8_C_1 scr8_D_1", (0, 0, 50), E0, "none")],
         labels=[("C", (56, 110, 31.3), (-70, -20)), ("D", (106.8, 110, 8.1), (70, -30)), ("bar j", (30, 48, 12), (-110, 20))], **lv)
    done4 = done3 + " " + j + " brg_623_2 upper_triangle_L_1 wsh8_C_1 wsh8_D_1 scr8_C_1 scr8_D_1"
    shot(P, o("c5"), old=done4, new=[("foot_pad_1", (0, -22, 0))], turn=None, view=(1, 1.5, 0.5), size=(1100, 1000))
    whole = done4 + " foot_pad_1"
    shot(P, o("c6-L"), old=whole, pale=False, size=(1000, 900), **lv)
    shot(P, o("c6-R"), old=whole, pale=False, size=(1000, 900), turn=MIRROR, view=LEGVIEW)
    # ---- D: legs on the body
    body = base + " crank_* scr20_O_*"
    shot(P, o("d1"), old=body, new=[(whole, (0, 48, 0), E0, "none")], view=left, size=(1500, 1100),
         arrows=[((70, 92, -7.8), (70, 57, -7.8))], labels=[("post", (70, 55, -7.8), (-130, 110))])
    shot(P, o("d2"), old=body + " " + whole, new=[("wsh20_B_1", (0, 16, 0), E0, "none"), ("scr20_B_1", (0, 36, 0))],
         view=left, size=(1500, 1100))
    shot(P, o("d3"), old="crank_1 scr20_O_1", view=(1, 0.3, 0.5), size=(1500, 900), new=[
        ("pin_spacer_1", (0, 10, 0), E0, "none"), ("bar_k_L_1 brg_623_1", (0, 20, 0), E0, "none"),
        ("pin_spacer_2", (0, 30, 0), E0, "none"), ("bar_j_1 brg_623_2", (0, 40, 0), E0, "none"),
        ("pin_spacer_3", (0, 50, 0), E0, "none"), ("wsh16_A_1", (0, 60, 0), E0, "none"), ("scr16_A_1", (0, 78, 0), E0, "none")],
        arrows=[((17, 150, 0), (17, 134, 0))],
        labels=[("crank", (32, 39, -8), (-60, 90)), ("1", (17, 51.7, 2.5), (0, -110)), ("2  bar k", (17, 64, -5), (10, 150)),
                ("3", (17, 76.2, 2.5), (0, -110)), ("4  bar j", (17, 88.5, 5), (0, -150)), ("5", (17, 100.7, 2.5), (0, -110)),
                ("6", (17, 111.2, 3.5), (0, -110)), ("7", (17, 124, 1.5), (30, -110))])
    legs_all = " ".join(L[n] + " scr*_B_%d wsh*_B_%d" % (n, n) for n in L)
    shot(P, o("d4"), old=body, new=[(legs_all, E0)], view=(0, 0, 1), up=(1, 0, 0), size=(1300, 1500),
         labels=[("FRONT", (150, 0, 20), (0, 0)), ("L", (70, 75, 40), (0, 0)), ("R", (70, -75, 40), (0, 0)),
                 ("R", (-70, 75, 40), (0, 0)), ("L", (-70, -75, 40), (0, 0))], lsize=44)
    # ---- E: deck
    shot(P, o("e1"), old="hull_deck ins_l298n_*", view=(1, -1.3, 1.2), size=(1500, 1000), new=[
        ("pcb_l298n blk_l298n_sink trm_l298n_*", (0, 0, 26)), ("scr6_l298n_*", (0, 0, 52), E0, "none"),
        ("pcb_esp32 blk_esp32_can hdr_esp32_*", (0, 0, 24)), ("pcb_buck blk_buck_coil trm_buck_cap", (0, 0, 24)),
        ("swt_rocker", (0, 0, 26))],
        labels=[("ESP32, pins up", (80, 0, 62), (120, -40)), ("L298N", (-10, 0, 78), (-60, -70)),
                ("5 V buck", (-60, -10, 52), (-120, 10)), ("switch", (-76, 19, 52), (-30, -70))])
    rob = body + " " + legs_all
    dk = "hull_deck pcb_* blk_* trm_* hdr_* swt_* scr6_*"
    shot(P, o("e2"), old=rob, new=[(dk, (0, 0, 45)), ("scr8_deck_*", (0, 0, 75), E0, "none")], view=(1, -1.3, 0.9), size=(1600, 1300))
    # ---- F: tray and battery, robot on its back
    shot(P, o("f1"), old=rob + " " + dk + " scr8_deck_*", turn=FLIP, view=(1, 1.3, 1.0), size=(1600, 1300),
         new=[("battery_tray_1", (0, 0, 40)), ("scr8_tray_*", (0, 0, 66), E0, "none")])
    shot(P, o("f2"), old=rob + " " + dk + " scr8_deck_* battery_tray_1 scr8_tray_*", view=(-1, -1.4, 0.35), size=(1600, 1100),
         new=[("hull_battery_spacer", (-150, 0, 0)), ("bat_pack", (-95, 0, 0))],
         labels=[("spacer first, to the front wall", (-100, 0, -35), (-60, 130)), ("then the pack", (-150, 0, -25), (-40, -120))])
    # ---- G: hull, robot right way up
    done = rob + " " + dk + " battery_tray_1 scr8_tray_* bat_pack hull_battery_spacer"
    g = (1, -1.3, 0.8)
    shot(P, o("g1"), old=done + " scr8_deck_*", view=g, size=(1600, 1100),
         new=[("hull_chin", (30, 0, 0)), ("scr8_chin_*", (55, 0, 0), E0, "none")])
    head = "hull_head hull_bezel hull_eye_blank hull_status ins_head_*"
    shot(P, o("g2"), old=done + " scr8_deck_* hull_chin scr8_chin_*", view=g, size=(1600, 1100),
         new=[(head, (0, 0, 40)), ("scr8_head_*", (0, 0, -25), E0, "none")])
    front = done + " hull_chin scr8_chin_* " + head + " scr8_head_*"
    shot(P, o("g3"), old=front + " scr8_deck_3 scr8_deck_4", view=g, size=(1600, 1200),
         new=[("hull_front", (0, 0, 60)), ("scr12_mass_1 scr12_mass_2", (0, 0, 95), E0, "none")],
         labels=[("the two front deck screws come out", (88, -26, 22), (150, 90))])
    front += " hull_front scr12_mass_1 scr12_mass_2"
    shot(P, o("g4"), old=front, view=(-1, -1.3, 0.8), size=(1600, 1200),
         new=[("hull_spine ins_spine_*", (0, 0, 45), E0, "none"), ("hull_rear", (-60, 0, 0)),
              ("scr12_mass_3 scr12_mass_4", (0, 0, 95), E0, "none")],
         arrows=[((-130, 0, 95), (-100, 0, 95))],
         labels=[("front end into the front mass's slot", (52, 0, 104), (120, -90)),
                 ("slide the rear mass forward over the spine", (-130, -40, 80), (-60, -140))])
    whole = front + " hull_spine ins_spine_* hull_rear scr12_mass_3 scr12_mass_4"
    shot(P, o("g5"), old=whole, view=g, size=(1600, 1100),
         new=[("scr8_spine_*", (0, 0, 30), E0, "none"), ("hull_caps", (0, 0, 30), E0, "none"), ("hull_mast", (0, 0, 45))],
         labels=[("spine screw", (58, 0, 62), (100, -90)), ("spine screw", (-50, 0, 72), (-90, -100))])
    livery = "hull_name_plate hull_model_plate hull_inlay_*"
    shot(P, o("g6"), old=whole + " scr8_spine_* hull_caps hull_mast", new=[(livery, E0)], view=(-1, -1.2, 0.8),
         size=(1600, 1100))
