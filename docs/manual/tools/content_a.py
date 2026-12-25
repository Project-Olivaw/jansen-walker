"""Manual content, first half: overview, parts, fit tests, inserts. See build_docs.py for the block types."""
REPO = "https://github.com/Project-Olivaw/potro"

# key -> (label, picture or screw length)
CATALOG = {
    "M3x6": ("M3 x 6", 6), "M3x8": ("M3 x 8", 8), "M3x12": ("M3 x 12", 12), "M3x16": ("M3 x 16", 16),
    "M3x20": ("M3 x 20", 20), "washer": ("M3 washer", "washer"), "insert": ("M3 insert", "insert"),
    "pin": ("filament pin", "pin"),
    "627": ("627ZZ", "part-brg_627"), "623": ("623ZZ", "part-brg_623"), "motor": ("TT motor", "part-tt_motor"),
    "chassis": ("keel", "part-hull_keel"), "deck": ("deck", "part-hull_deck"), "tray": ("battery tray", "part-battery_tray"),
    "front": ("front mass", "part-hull_front"), "rear": ("rear mass", "part-hull_rear"), "spine": ("spine", "part-hull_spine"),
    "head": ("head", "part-hull_head"), "chin": ("chin", "part-hull_chin"), "mast": ("mast", "part-hull_mast"),
    "bspacer": ("battery spacer", "part-hull_battery_spacer"),
    "clamp": ("motor clamp", "part-motor_clamp"), "coupler": ("coupler", "part-coupler"), "crank": ("crank", "part-crank"),
    "post": ("pivot post", "part-pivot_post"), "spacer": ("pin spacer", "part-pin_spacer"),
    "link": ("chain link", "part-chain_link"), "bar_k": ("bar k", "part-bar_k_L"), "bar_j": ("bar j", "part-bar_j"),
    "bar_c": ("bar c", "part-bar_c"), "bar_f": ("bar f", "part-bar_f"), "upper": ("upper triangle", "part-upper_triangle_L"),
    "lower": ("lower triangle", "part-lower_triangle_L"), "pad": ("foot pad", "part-foot_pad"),
    "l298n": ("L298N", "part-l298n"), "esp32": ("ESP32", "part-esp32"), "buck": ("5 V buck", "part-buck"),
    "switch": ("switch", "part-switch"), "battery": ("3S battery", "part-battery"),
}

BLOCKS = [
    ("h", "How this manual works"),
    ("p", "Seven small builds, then they go together. Do them in this order."),
    ("img", "map", 0.74),
    ("table", ["", "Build", "What you make"], [
        ["**A**", "Drive unit", "2 motors, 4 couplers, 2 chains"],
        ["**B**", "Keel", "bearings, posts, drive unit, cranks"],
        ["**C**", "Leg, 4 times", "2 left-hand legs, 2 right-hand legs"],
        ["**D**", "Legs on the chassis", "the robot can walk by hand"],
        ["**E**", "Deck", "boards, switch, wiring"],
        ["**F**", "Battery", "tray, spacer, pack, strap"],
        ["**G**", "Hull", "chin, head, two masses, spine, livery (after the first run)"]]),
    ("p", "In every picture the **coloured** parts are the ones you add in that step. **Pale** parts are already "
          "there. A blue arrow shows the way a part goes on."),
    ("screws",),
    ("h", "How it walks"),
    ("p", "Each leg is a Jansen linkage: one crank turning a full circle moves the foot along a flat path on the "
          "ground and a raised one back. One turn of the crank is one step of 63 mm, and the foot lifts 22.5 mm "
          "on the way back. The figure is the front-left leg on a bench, its foot path drawn from `sim/linkage.py`."),
    ("img", "fig-linkage", 0.7),
    ("p", "The two motors are tied together. Each one turns an axle, and a printed chain on each side links the "
          "front axle to the rear one, so all four cranks turn as one. On each axle the left and right cranks point "
          "opposite ways; the rear cranks run one tooth of the sprocket behind the front ones. Diagonal legs step almost "
          "together: the robot trots, and its feet slide less than with the axles exactly in step."),
    ("img", "fig-drivetrain", 0.7),
    ("h", "Parts"),
    ("p", "Printed parts. The number is how many you need. Ready beds for OrcaSlicer, in printing "
          "order: [`hardware/print/`](../../hardware/print/PRINT.md). Only the coupler needs supports. The "
          "keel and the deck replace the Fusion chassis and deck: do not print `chassis.stl` or `deck.stl`."),
    ("table", ["Spool", "Parts"], [
        ["black PETG", "keel, deck, battery tray, battery spacer, chin, couplers, cranks, pivot posts, pin spacers, "
                       "chain links, motor clamps"],
        ["white PLA+", "front and rear mass, head, name and model plates (letters in orange)"],
        ["black PLA+", "spine, mast, eye bezel, caps, small inlays"],
        ["orange PLA+", "bars k, j, c, f, both triangles, chevron and pinstripe inlays"],
        ["ice blue and yellow PLA", "eye lens, status window, hazard inlay"],
        ["black TPU 95A", "foot pads"]]),
    ("parts", [(1, "chassis"), (1, "deck"), (1, "tray"), (1, "bspacer"), (2, "clamp"), (4, "coupler"), (4, "crank"),
               (4, "post"), (12, "spacer"), (52, "link"), (4, "bar_k"), (4, "bar_j"), (4, "bar_c"), (4, "bar_f"),
               (4, "upper"), (4, "lower"), (4, "pad")]),
    ("parts", [(1, "front"), (1, "rear"), (1, "spine"), (1, "head"), (1, "chin"), (1, "mast")]),
    ("note", "The hull also has small pieces: four caps (one print), the eye bezel, the eye lens, the status window, "
             "the name and model plates and six thin inlays. They are in the print list; steps G2, G5 and G6 show "
             "where they go."),
    ("note", "Bar k and both triangles come in two hands: print 2 of the `_L` file and 2 of the `_R` file. "
             "Bars j, c and f are the same for both hands."),
    ("p", "Bought parts."),
    ("parts", [(4, "627"), (8, "623"), (2, "motor"), (1, "l298n"), (1, "esp32"), (1, "buck"), (1, "switch"), (1, "battery")]),
    ("table", ["Hardware", "Qty", "Where"], [
        ["M3 x 20", "8", "4 crank axles, 4 pivot posts"],
        ["M3 x 16", "4", "4 crank pins"],
        ["M3 x 12", "12", "4 pivots E, 4 motor clamp screws, 4 deck screws through the masses"],
        ["M3 x 8", "34", "12 pivots C, D, F; 8 post flanges; 4 deck (until G); 4 battery tray; 2 chin, 2 head, 2 spine"],
        ["M3 x 6", "4", "L298N"],
        ["M3 washer", "24", "6 per leg"],
        ["M3 heat-set insert", "58", "see Inserts"],
        ["1.75 mm filament", "52 x 10 mm", "chain pins"],
        ["20 mm hook-and-loop strap", "1", "battery"]]),
    ("table", ["Optional: voice and eye", "Qty", "Where"], [
        ["Passive buzzer (KY-006 module or a bare 12085)", "1", "tail, under the rear roof; wiring in E1"],
        ["NPN transistor (2N2222, S8050 or BC337), 1N4148 diode", "1 each", "the buzzer's driver stage"],
        ["Resistors 1 kOhm, 10 kOhm, 33 Ohm; capacitor 10 uF", "1 each", "the buzzer's driver stage"],
        ["0.96 inch OLED, SSD1306, I2C", "1", "the eye, behind the head's window (G2)"],
        ["M2 x 5 self-tapping", "4", "the eye display"]]),
    ("p", "Tools: 2 mm hex key, soldering iron for the inserts and the wiring, multimeter (to set the buck to 5.0 V), "
          "wire stripper, calipers, flush cutters, a small vice or clamp."),

    ("h", "Fit tests"),
    ("p", "Three small prints and one bar j tell you if your printer makes holes the right size, before you print "
          "the pieces that depend on them. The test pieces are not built into the robot: test, write down the result, "
          "keep them. The bar j is a real part."),
    ("step", "T1", "Bearing seats", "`fit_bearing`, PETG, and the first bar j, PLA", [(1, "627"), (1, "623"), (1, "bar_j")],
     "fit-bearing",
     "Push the 627ZZ into the upright piece, a corner of the keel, and the 623ZZ into the big eye of the bar. Use your "
     "thumb, square to the hole. If it needs more, squeeze it in a vice with something flat on the **outer** ring. "
     "Never hammer.", 6.2),
    ("good", "**Good:** it goes in with a firm push. The big one stops at the lip, the small one is flush on both sides. It "
             "does not fall out when you shake the piece. The inner ring still spins freely with a finger. No cracks or "
             "white marks in the plastic. A tight bearing that stays put is the result you want."),
    ("table", ["If", "Then", "Change in `hardware/params.toml`"], [
        ["it drops in, falls out, or the outer ring turns in the seat", "too loose: a drop of glue on the outer ring only saves this piece",
         "0.05 off `axle_seat_mm` (627ZZ) or `crank_pin_seat_mm` (623ZZ)"],
        ["it will not go in by vice, the plastic cracks, or the bearing feels rough afterwards", "too tight", "add 0.05 to the same number"]]),
    ("p", "Then run `hardware/cad/seats.sh`: it renews the keel, the bars and the print files."),
    ("note", "The big seat, 22.25 mm in the model, was measured on a print: 22.10 did not go in. A hole that prints on its "
             "side is cut into steps by the layers and loses about one layer height, so it needs that much more. The small "
             "seat, 10.30 mm, prints flat. On a print 10.10 did not go in, 10.25 was tight and 10.40 loose; 10.30 lies "
             "between them. To get the big bearing back out, push it from behind through the small hole."),
    ("step", "T2", "Motor shaft socket", "`fit_shaft`, PETG", [(1, "motor")], "fit-shaft",
     "Push the top of the piece (the hole with two flats) onto the TT motor shaft. The bottom hole is for the key of a "
     "printed crank: try that once the first crank is printed.", 4.6),
    ("good", "**Good:** it pushes on by hand and you cannot twist it on the shaft. No wobble."),
    ("table", ["If", "Then", "Change"], [
        ["it rocks or twists on the shaft", "too loose", "`fit` from 0.15 to 0.10"],
        ["it will not go on by hand", "too tight", "`fit` from 0.15 to 0.20"]]),
    ("step", "T3", "A leg pivot", "`fit_pivot`, PLA, two pieces", [(1, "insert"), (1, "washer"), (1, "M3x8")], "fit-pivot",
     "**1.** Melt the insert into the piece with the pin, from its flat face, until it is flush. **2.** Turn the piece "
     "over. Put the ring piece on the pin with its wide recess down. Add the washer, then the screw from this side, and "
     "tighten until its head sits on the washer and the washer on the pin.", 6.0),
    ("note", "The two pieces do not snap together: the pin is 6.0 mm and the hole 6.3 mm, so that the leg turns with "
             "little friction. Without the insert the screw has nothing to hold and falls out. Without the washer the ring "
             "slips off over the screw's head, which is smaller than the hole."),
    ("good", "**Good:** with the screw tight the ring still turns freely. A little play is normal: the far end of the "
             "ring piece moves up and down by up to half a millimetre."),
    ("note", "**Is the screw really down?** Look from the side: no light between the head and the washer, and a slit of about "
             "0.5 mm between the two pieces. If it stops early, the insert has pushed melted plastic into the hole. Take the "
             "screw out, turn an M3 x 20 through the insert from the flat face to push the plastic out, and try again."),
    ("table", ["If", "Then", "Change"], [
        ["the ring locks when you tighten the screw", "pin too short", "`pivot_play` from 0.2 to 0.3"],
        ["the ring is stiff even without the screw", "hole too small", "`pivot_bore` from 6.3 to 6.4"],
        ["the ring rocks more than that, with the screw tight", "hole too big", "`pivot_bore` from 6.3 to 6.2"]]),
    ("note", "After changing `fit`, `pivot_play` or `pivot_bore`: rebuild and re-export "
             "([`hardware/cad/README.md`](../../hardware/cad/README.md)). Reprint only the test piece that failed."),

    ("h", "Inserts"),
    ("p", "58 M3 heat-set inserts. Set them all before you build. Soldering iron at about 220 C for PLA and 240 C for "
          "PETG, push straight and slowly, stop when the insert is flush."),
    ("imgs", [("ins-bar-j", "bar j: 1, flat face, x 4"), ("ins-bar-f", "bar f: 2, flat face, x 4"),
              ("ins-bar-k", "bar k: 1, flat face, x 4")], 3),
    ("imgs", [("ins-crank", "crank: 1, arrow face, x 4"), ("ins-coupler", "coupler: 1, inside the key socket, x 4"),
              ("ins-post", "post: 1, flange end, 1.5 mm below flush, x 4")], 3),
    ("imgs", [("ins-chassis-top", "keel: 4 deck, 4 motor clamp, 4 post holes on each side wall"),
              ("ins-chassis-under", "keel, underside: 4 battery tray")], 2),
    ("imgs", [("ins-keel-chin", "keel, front face: 2 for the chin"), ("ins-deck", "deck: 4 for the L298N")], 2),
    ("imgs", [("ins-head", "head: 2 in the rail, from below"), ("ins-spine", "spine: 2 in the beam top")], 2),
    ("table", ["Part", "Each", "Parts", "Inserts"], [
        ["bar j", "1", "4", "4"], ["bar f", "2", "4", "8"], ["bar k", "1", "4", "4"], ["crank", "1", "4", "4"],
        ["coupler", "1", "4", "4"], ["pivot post", "1", "4", "4"], ["keel", "22", "1", "22"], ["deck", "4", "1", "4"],
        ["head", "2", "1", "2"], ["spine", "2", "1", "2"], ["**Total**", "", "", "**58**"]]),
]
