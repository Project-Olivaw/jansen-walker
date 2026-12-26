"""Pictures of the optional builds (the yellow squares). The parts are in options3d.py, the drawings of the circuits in
draw_opt.py."""
import os

import draw_opt
import options3d
from scene import shot
from shots_a import FLIP

E0 = (0, 0, 0)
UNDER = (-0.7, 1.3, 1.25)            # the rear mass lying on its roof, tail to the left


def render(P, out, root):
    P = {**P, **options3d.meshes()}     # only here: the normal pictures never see an optional part
    o = lambda n: os.path.join(out, n + ".png")
    thumb = dict(pale=False, size=(700, 600))
    shot(P, o("part-opt-oled"), old="opt_oled*", view=(1, -1.1, 0.6), **thumb)
    shot(P, o("part-opt-buzzer"), old="opt_buzzer*", view=(-1, -1.2, 0.8), **thumb)
    shot(P, o("part-opt-box"), old="opt_box", view=(1, -1.3, 1.2), **thumb)
    shot(P, o("part-opt-lid"), old="opt_lid", turn=FLIP, view=(1, 1.3, 1.2), **thumb)
    shot(P, o("part-opt-speaker"), old="opt_speaker*", view=(1, -1.3, 1.2), **thumb)
    shot(P, o("part-opt-amp"), old="opt_amp*", view=(0.6, -1.3, 0.7), **thumb)
    shot(P, o("part-opt-imu"), old="opt_imu*", view=(1, -1.3, 1.2), **thumb)
    shot(P, o("part-opt-m2"), old="opt_m2_1", view=(0.3, -1.3, 0.5), **thumb)
    # `lift` is in the picture's frame; labels and arrows are points of the robot, so for a piece on its roof (FLIP) that
    # is lifted by 40 the label's z is 40 lower
    # ---- deck: where the two small boards go
    boards = "pcb_* blk_* trm_* hdr_* swt_* scr6_l298n_*"
    v = dict(old="hull_deck " + boards, view=(0.45, -1.0, 1.5), size=(1500, 950))
    front = ("FRONT", (97, 0, 21), (110, 30))
    shot(P, o("opt-deck-motion"), new=[("opt_imu*", (0, 0, 22))], arrows=[((70, 25.5, 43), (92, 25.5, 43))],
         labels=[("motion sensor, chip up, X arrow to the front", (52, 30, 45), (0, -120)), front], **v)
    shot(P, o("opt-deck-stage"), new=[("opt_stage*", (0, 0, 22))], labels=[("the buzzer's little board", (46, -30, 48), (-190, 110)), front], **v)
    # ---- head: the display
    head = "hull_head hull_bezel hull_status ins_head_*"
    shot(P, o("opt-eye-1"), old=head, view=(-1.0, -0.85, 0.55), size=(1400, 900),
         new=[("opt_oled*", (-44, 0, 0), E0, "none"), ("opt_m2_*", (-78, 0, 0), E0, "none")],
         arrows=[((86, 0, 8), (104, 0, 8))],
         labels=[("this post: hot glue, no screw", (129.3, 12, 7), (330, 190)), ("3 x M2 x 3, not longer", (48.7, -12, 7), (-20, 120)),
                 ("four pads at the top: solder the wires here", (83.6, 0, 31.5), (60, -190))])
    shot(P, o("opt-eye-2"), old="hull_keel hull_deck " + boards + " hull_chin scr8_chin_* scr8_head_* " + head + " opt_oled*",
         view=(0.8, -1.2, 0.8), size=(1600, 900), new=[("opt_sleeve opt_eyewire_* opt_deckwire_*", E0)],
         labels=[("sleeve: out of the head's open back, over the deck's edge", (100.5, -17, 11), (-130, 210)),
                 ("to the pins of the ESP32", (58, -12.7, 45), (60, -230))])
    # ---- rear mass on its roof: buzzer, box, steel
    rear = "hull_rear"
    shot(P, o("opt-buzzer"), old=rear, turn=FLIP, view=UNDER, size=(1400, 950), new=[("opt_buzzer*", (0, 0, 40))],
         labels=[("can towards the three slots", (-108, 0, 12), (150, -190)), ("two guides", (-99.5, 10.5, 43), (190, -20))])
    shot(P, o("opt-box-1"), old="opt_box", view=(1, -1.3, 1.2), size=(900, 640), new=[("opt_speaker*", (0, 0, 24)), ("opt_lid", (0, 0, 46))],
         labels=[("speaker, face down", (-57.6, -10, 73), (260, 20)), ("lid, tube down, glued airtight", (-54.5, -10, 111.5), (290, -10)),
                 ("2 mm hole for the wires", (-57, -17.6, 57), (260, 90))])
    shot(P, o("opt-box-2"), old=rear + " opt_buzzer*", turn=FLIP, view=UNDER, size=(1400, 950),
         new=[("opt_box opt_lid", (0, 0, 34), E0, "none"), ("scr6_box_* wsh6_box_*", (0, 0, 74), E0, "none")],
         arrows=[((-60, -21.6, 34), (-60, -21.6, 60)), ((-79, -21.6, 34), (-79, -21.6, 60))],
         labels=[("the tab's two holes on the two bosses", (-79, -21.6, 65.7), (-170, 190)), ("M3 x 6 and a washer, twice", (-60, -21.6, -9), (-120, -130))])
    shot(P, o("opt-box-3"), old=rear + " opt_buzzer* opt_box opt_lid scr6_box_* wsh6_box_*", turn=FLIP, view=UNDER, size=(1400, 950),
         new=[("opt_amp*", (0, 15, 18), E0, "none")], labels=[("amplifier, on foam tape", (-83, -36, 30), (-190, -150))])
    shot(P, o("opt-steel"), old="opt_lid", turn=FLIP, view=(1, 1.3, 1.2), size=(880, 600), new=[("opt_steel_*", (0, 0, 14))],
         labels=[("steel, weighed", (-88, -3, 48), (170, -110)), ("tube: keep it free", (-62.1, -1.6, 56), (-60, -150))])
    draw_opt.render(out)
