"""What this manual is about. Everything project-specific that the shared tools need lives here."""
NAME = "P.O.T.R.O."
SUBTITLE = "A four-leg walker with Jansen-linkage legs, two TT motors and two printed chains"
SUMMARY = ("POTRO is a four-leg walker with Jansen-linkage legs, two TT gearmotors, two printed chains and the "
           "Vanguard hull. 128 printed pieces, 12 bearings, 58 screws.")
AUTHOR = "Juan Manuel Young Hoyos"
HANDLE = "@Youngermaster"
VERSION = "1.3"
PLACE_DATE = "Medellín, December 2026"
REPO = "https://github.com/Project-Olivaw/potro"
KEYWORDS = "3D printing, Jansen linkage, walking robot, ESP32, heat-set inserts"
PDF = "potro-assembly-manual.pdf"
# from the repository root: the Fusion assembly with the chassis and the deck replaced by the
# Vanguard hull (hardware/cad/hull/build.py --manual)
STEP = "hardware/cad/model/walker-assembly-hull.step"

# (label, link, what is there)
LINKS = [
    ("This robot", REPO, "This robot: CAD, print files, bill of materials, this manual"),
    ("Firmware", "https://github.com/Project-Olivaw/olivaw-fw", "Firmware for the ESP32"),
    ("App", "https://github.com/Project-Olivaw/olivaw-pilot", "Phone app that drives it over Bluetooth"),
    ("Project Olivaw", "https://github.com/Project-Olivaw", "Everything else in Project Olivaw"),
]
FACTS = [("Pieces", "128 printed (PETG, PLA, TPU), 12 bearings, 58 screws")]     # extra rows on the cover

CONTENT_MODULES = ["content_a", "content_b", "content_opt"]     # content_opt: placed by the other two
SHOT_MODULES = ["shots_a", "shots_b", "shots_opt"]

# part-name prefix -> colour, first match wins (screws, washers, inserts and bearings come from the kit).
# Printed parts take the brand's spool colours (olivaw-makerkit/docs/brand.md, section 5): white
# armour, orange legs and inlays, black structure and what turns (keel, deck, spine, drive, cranks,
# posts, chains), black TPU feet. Bought parts keep their own colours as finish names
# (kit_colors.FINISHES).
COLORS = [
    ("hull_keel", "print_black"), ("hull_deck", "print_black"), ("hull_spine", "print_black"),
    ("hull_chin", "print_black"), ("hull_bezel", "print_black"), ("hull_mast", "print_black"),
    ("hull_caps", "print_black"), ("hull_battery_spacer", "print_black"), ("hull_inlay_number", "print_black"),
    ("hull_inlay_hazard_bars", "print_black"), ("hull_inlay_hazard", "print_yellow"), ("hull_status", "print_yellow"),
    ("hull_eye_blank", "print_iceblue"), ("hull_inlay", "print_orange"), ("hull_", "print_white"),
    ("battery_tray", "print_black"), ("chassis", "print_black"),
    ("motor_clamp", "print_black"), ("coupler", "print_black"), ("crank", "print_black"),
    ("pivot_post", "print_black"), ("pin_spacer", "print_black"), ("chain_link", "print_black"), ("chain_pin", "print_black"),
    ("bar_", "print_orange"), ("upper_triangle", "print_orange"), ("lower_triangle", "print_orange"),
    ("foot_pad", "tpu_black"),
    ("tt_motor", "plastic_yellow"), ("tt_shaft", "plastic_white"),
    ("pcb_l298n", "mask_red"), ("blk_l298n_sink", "alu_black"), ("trm_buck_cap", "alu"), ("trm_", "plastic_blue"),
    ("pcb_esp32", "mask_black"), ("blk_esp32_can", "shield"), ("hdr_", "plastic_black"),
    ("pcb_buck", "mask_green"), ("blk_buck_coil", "plastic_black"), ("blk_", "plastic_grey"),
    ("swt_", "plastic_black"), ("bat_", "wrap_grey"),
    ("opt_box", "print_black"), ("opt_lid", "print_black"), ("opt_steel", "steel"), ("opt_m2", "steel"),
    ("opt_sleeve", "rubber"),
]


def extra_parts(parts):
    """Bought parts that the STEP file does not carry: screws, washers, inserts, boards, battery.
    First the rear axle and its legs go to where the chains put them (chains.py)."""
    import chains
    import hardware as hw
    chains.apply(parts)
    extra = {}
    for leg in hw.LEGS:
        extra.update(hw.leg_hardware(leg))
    extra.update(hw.body_hardware())
    extra.update(hw.hull_hardware())
    return extra
