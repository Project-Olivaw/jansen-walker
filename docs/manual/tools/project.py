"""What this manual is about. Everything project-specific that the shared tools need lives here."""
NAME = "Jansen Walker"
SUBTITLE = "A four-leg walker with Jansen-linkage legs, two TT motors and two printed chains"
SUMMARY = ("A four-leg walker with Jansen-linkage legs, two TT gearmotors and two printed chains. "
           "109 printed pieces, 12 bearings, 52 screws.")
AUTHOR = "Juan Manuel Young Hoyos"
HANDLE = "@Youngermaster"
VERSION = "1.0"
PLACE_DATE = "Medellín, December 2026"
REPO = "https://github.com/Project-Olivaw/jansen-walker"
KEYWORDS = "3D printing, Jansen linkage, walking robot, ESP32, heat-set inserts"
PDF = "jansen-walker-assembly-manual.pdf"
STEP = "hardware/cad/model/walker-assembly.step"          # from the repository root

# (label, link, what is there)
LINKS = [
    ("This robot", REPO, "This robot: CAD, print files, bill of materials, this manual"),
    ("Firmware", "https://github.com/Project-Olivaw/olivaw-fw", "Firmware for the ESP32"),
    ("App", "https://github.com/Project-Olivaw/olivaw-pilot", "Phone app that drives it over Bluetooth"),
    ("Project Olivaw", "https://github.com/Project-Olivaw", "Everything else in Project Olivaw"),
]
FACTS = [("Pieces", "109 printed (PETG, PLA, TPU), 12 bearings, 52 screws")]     # extra rows on the cover

CONTENT_MODULES = ["content_a", "content_b"]
SHOT_MODULES = ["shots_a", "shots_b"]

# part-name prefix -> colour, first match wins (screws, washers, inserts and bearings come from the kit)
COLORS = [
    ("chassis", "#8d99a6"), ("deck", "#a7b2bd"), ("battery_tray", "#6f7c89"), ("motor_clamp", "#56636f"),
    ("tt_motor", "#f2c230"), ("tt_shaft", "#fbfbfb"),
    ("coupler", "#3b4652"), ("crank", "#3b4652"), ("pivot_post", "#3b4652"), ("pin_spacer", "#35b6c9"),
    ("chain_link", "#e8622a"), ("chain_pin", "#fbfbfb"),
    ("bar_", "#3b4652"), ("upper_triangle", "#f28c28"), ("lower_triangle", "#f5a54a"), ("foot_pad", "#22272c"),
    ("pcb_l298n", "#c0392b"), ("pcb_esp32", "#22272c"), ("pcb_buck", "#2f7de1"), ("blk_", "#aab3bb"),
    ("trm_", "#2f7de1"), ("hdr_", "#22272c"), ("swt_", "#22272c"), ("bat_", "#3a66c4"),
]


def extra_parts(parts):
    """Bought parts that the STEP file does not carry: screws, washers, inserts, boards, battery."""
    import hardware as hw
    extra = {}
    for leg in hw.LEGS:
        extra.update(hw.leg_hardware(leg))
    extra.update(hw.body_hardware())
    return extra
