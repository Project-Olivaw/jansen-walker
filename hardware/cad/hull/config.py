"""Parameters of the Vanguard hull (stage B of docs/design/2026-12-redesign.md).

Robot frame as everywhere in this repository: x forward, y left, z up, millimetres, origin on the
centre line midway between the two axles at axle height. Every functional number is read from
hardware/params.toml or from the Fusion parts (hardware/cad/step/1-body); the rest are the hull's
own and live here.

The raised name and the model plate read from NAME and MODEL_ROWS only: a new name is one line here.
"""
import os
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
P = tomllib.load(open(os.path.join(ROOT, "hardware", "params.toml"), "rb"))
FONT = os.path.join(ROOT, "docs", "manual", "latex", "fonts", "SairaExpanded-ExtraBold.ttf")
FUSION_STEP = os.path.join(ROOT, "hardware", "cad", "step", "1-body")      # chassis.step, deck.step (read only)
STEP_OUT = os.path.join(ROOT, "hardware", "cad", "step", "1-body")
STL_OUT = os.path.join(ROOT, "hardware", "cad", "stl", "1-body")

# ---- names (the only place the lettering comes from) ----
NAME = "P.O.T.R.O."                              # raised on the tail plate
MODEL_ROWS = ("PROJECT", "OLIVAW", "PTR-4")      # "PROJECT OLIVAW · PTR-4", raised on the rear plate, one row each
NAME_CAP, MODEL_CAP = 7.0, 5.0                   # cap heights, mm (the name at 8 would run into the mast)

# ---- the structure (tub) ----
C = P["chassis"]
AX = C["axle_spacing_mm"] / 2                    # 32: axle x, front (+) and rear (-)
L, W = 97.0, 35.0                                # outside half length and half width of the tub
Z_BOT, Z_RIM, Z_DECK = -21.0, 18.0, 21.0         # tub bottom, rim, deck top
DECK_SCREWS = [(sx * 88.0, sy * 26.0) for sx in (1, -1) for sy in (1, -1)]
SWITCH = dict(x=-76.0, y=19.0, along_x=15.0, along_y=21.0)     # rocker bezel [measure]

# ---- the armour ----
SKIN = 1.2                  # armour wall: three 0.4 mm perimeters (round two took 1.6; this saves about 12 g)
UNDER = 46.0                # armour underside over the legs: they reach z 39.8, cells to 40, plus 4 and 2
SKIRT_Y = 63.0              # inside face of a slab side: the legs reach |y| 59 with their screw heads
YO = SKIRT_Y + SKIN         # outside face of a slab side
NOSE_X, TAIL_X = 104.0, -110.0
TOP_NOSE, TOP_DECK, X_DECK = 56.0, 70.0, -40.0  # the wedge: 56 at the nose crest, 70 from x -40 back
NOSE_CREST = NOSE_X - 6.0
SLOPE = (TOP_DECK - TOP_NOSE) / (NOSE_CREST - X_DECK)
FRONT_IN = 48.0             # the front mass ends here (inner end wall); the ESP32 USB end is under it
REAR_IN = -40.0             # the rear mass ends here; the switch is under it
CORE_Y, CREST_Y = 34.0, 22.0   # core half width; flat roof half width
BEVEL = 45.0                # every visible facet is at least this steep, so roof-down prints need no supports


def z_top(x):
    """The roof line: the wedge rises from the nose crest to x -40, flat behind."""
    return TOP_DECK if x <= X_DECK else TOP_DECK - (x - X_DECK) * SLOPE


# ---- the voice (optional, olivaw-voice kit) and the bought parts it adds, all [measure] ----
BUZZER_BOARD = (18.5, 15.0, 1.6)      # KY-006 board
BUZZER_CAN = (12.0, 8.0)              # diameter, height
SPEAKER = (30.0, 20.0, 4.5)           # 1 W 8 ohm micro speaker
AMP = (22.0, 18.0, 4.0)               # Mini PAM8403
BOUGHT_G = {"buzzer": 2.0, "speaker": 3.5, "amp": 1.5, "oled": 8.0}    # catalogue grams [measure]
LEADS_G = {"buzzer": 1.0, "full": 2.0, "eye": 1.0}    # leads and connectors of each option, an estimate
LEADS_AT = {"buzzer": (-60.0, 0.0, 30.0), "full": (-60.0, 0.0, 30.0), "eye": (70.0, 0.0, 30.0)}
# Steel ballast (washers or nuts, glued in the empty speaker box) for a build with the display but
# no speaker: the display's grams at the nose push the centre of mass forward past what the battery
# spacer can take back. check.py finds the smallest that balances, in 2 g steps.
BALLAST_AT = (-72.6, -5.8, 52.0)
BALLAST_STEP_G, BALLAST_MAX_G = 2.0, 24.0
# screws and inserts the hull adds: six M3 x 8 (chin, head, spine), six inserts, the four deck
# screws 4 mm longer (M3 x 12 for M3 x 8); catalogue grams [measure]
HARDWARE_G, HARDWARE_AT = 6.0, (55.0, 0.0, 15.0)
# battery spacer per build: the pack has 1 mm of play at each end of the tray, so the spacer moves it
# at most 1 mm back (2.0 mm spacer) and leaving it out lets it sit 1 mm forward against the front wall
SPACER_T = (0.0, 1.0, 2.0)          # the spacers one can print; check.py picks the best per build

# ---- masses (hardware/cad/CAD_REPORT.md) ----
BASE_G, BASE_COM = 824.0, (0.1, 0.0, -11.7)
BATTERY_G = P["mass"]["battery_g"]
GROUND_Z = -100.8
MARGIN_FLOOR = 1.3

SPOOLS = {      # key: (label, density g/cm3, colour group, render colour)
    "white": ("White ELEGOO PLA+", 1.24, "white", "white"),
    "black": ("Black PETG", 1.27, "black", "black"),
    "black_pla": ("Black ELEGOO PLA+", 1.24, "black", "black"),
    "orange": ("Orange ELEGOO PLA+", 1.24, "orange", "orange"),
    "ice": ("Ice blue ELEGOO matte PLA", 1.24, "iceblue", "ice"),
    "yellow": ("Yellow ELEGOO matte PLA", 1.24, "yellow", "yellow"),
    "tpu": ("Black TPU 95A", 1.21, "tpu", "tpu"),
}
BED = (200.0, 200.0, 220.0)
LAYER = 0.2
