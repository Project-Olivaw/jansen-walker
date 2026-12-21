"""Manual content, second half: the six builds, wiring and first run."""
BLOCKS = [
    ("h", "A  Drive unit"),
    ("step", "A1", "Couplers on a motor", "x 2", [(1, "motor"), (2, "coupler")], "a1",
     "Push a coupler onto each end of the shaft.", 5.6),
    ("step", "A2", "Two chains", "x 2", [(26, "link"), (26, "pin")], "a2",
     "Join 26 links with filament pins. Leave each chain open for now.", 4.6),
    ("step", "A3", "Close the chains", "", [], "a3",
     "Lay the motors 64 mm apart, shaft to shaft, cans pointing out. Turn every sprocket so its dot is up. "
     "Wrap each chain round two sprockets and push in the last pin.", 6.6),

    ("h", "B  Chassis"),
    ("step", "B1", "Bearings", "", [(4, "627")], "b1", "Press them in from the inside until they stop.", 6.4),
    ("step", "B2", "Pivot posts", "both sides", [(4, "post"), (8, "M3x8")], "b2",
     "Flange into the pocket in the wall. Two screws each, no washers.", 6.0),
    ("step", "B3", "Drive unit in", "", [], "b3",
     "Lower the drive unit into the tub. Squeeze each pair of couplers towards its motor so they pass between the bearings.", 7.6),
    ("step", "B4", "Motor clamps", "", [(2, "clamp"), (4, "M3x12")], "b4", "One clamp over each gearbox.", 6.4),
    ("step", "B5", "Cranks", "both sides", [(4, "crank"), (4, "M3x20")], "b5",
     "Sleeve through the bearing, key into the coupler, screw through the crank. No washer.", 6.0),
    ("step", "B6", "Check the timing", "", [], "b6",
     "Seen from above: left cranks point back, right cranks point forward. If a crank is wrong, take it off and put it "
     "back half a turn round.", 8.4),

    ("h", "C  Leg"),
    ("p", "Build four: two left-hand legs from the `_L` parts and two right-hand legs from the `_R` parts. "
          "The pictures show a left-hand leg. A right-hand leg is its mirror image."),
    ("step", "C1", "Bearings", "", [(1, "bar_k"), (1, "bar_j"), (2, "623")], "c1",
     "Press a 623ZZ into the big eye of bar k and of bar j.", 5.0),
    ("step", "C2", "Bar c on bar k", "", [(1, "bar_c")], "c2",
     "Bar k with its pin up. Bar c goes on the pin, recess down.", 5.6),
    ("step", "C3", "Lower triangle", "", [(1, "bar_f"), (1, "lower"), (2, "washer"), (1, "M3x12"), (1, "M3x8")], "c3",
     "Lay bar f beside, pins up. The triangle goes on pin E and on one pin of bar f, recesses down. "
     "Long screw at E, short screw at F.", 7.4),
    ("step", "C4", "Upper triangle", "", [(1, "upper"), (2, "washer"), (2, "M3x8")], "c4",
     "Bar j beside, pin up. The triangle goes on the free pin of bar f and on the pin of bar j.", 7.6),
    ("step", "C5", "Foot pad", "", [(1, "pad")], "c5", "Slide the pad onto the foot rail.", 6.4),
    ("imgs", [("c6-L", "left-hand leg: make 2"), ("c6-R", "right-hand leg: make 2")], 2),
    ("good", "**Check:** tighten every screw fully, then fold the leg by hand. Every joint must turn freely. "
             "The screw clamps the pin, not the moving part."),

    ("h", "D  Legs on the chassis"),
    ("step", "D1", "Leg on the post", "", [], "d1",
     "Slide the free ends of bar c and the upper triangle onto the post.", 7.4),
    ("step", "D2", "Post screw", "", [(1, "washer"), (1, "M3x20")], "d2", "Washer, then the screw into the end of the post.", 7.0),
    ("step", "D3", "Crank pin", "", [(3, "spacer"), (1, "washer"), (1, "M3x16")], "d3",
     "Stack in this order, then screw into the crank. Do not leave out the washer.", 6.0),
    ("step", "D4", "All four legs", "x 4", [], "d4",
     "Left-hand legs (L) go front-left and rear-right. Right-hand legs (R) go front-right and rear-left.", 8.6),
    ("good", "**Check:** turn one crank slowly by hand through a full turn. All four legs move together and nothing rubs. "
             "Diagonal legs move as a pair."),

    ("h", "E  Deck"),
    ("step", "E1", "Boards", "", [(1, "deck"), (1, "l298n"), (4, "M3x6"), (1, "esp32"), (1, "buck"), (1, "switch")], "e1",
     "L298N on its four standoffs. ESP32 and buck click into their clips, ESP32 pins up. Switch into its cut-out.", 6.8),
    ("note", "The deck's buck clip is drawn for a 43 x 21 mm LM2596 board. The MP1584EN buck from the parts box is "
             "22 x 17 mm and does not click in: hold it in the clip with double-sided foam tape."),
    ("p", "Wire it before the deck goes on. The figure shows every wire with the boards laid out on a bench; "
          "the 1000 uF capacitor is left out of it."),
    ("img", "fig-wiring", 0.86),
    ("p", "Power:"),
    ("table", ["From", "To"], [
        ["Battery +", "switch, then L298N `12V` and buck `IN+`"],
        ["Battery -", "L298N `GND`, buck `IN-`, ESP32 `GND` (all grounds together)"],
        ["Buck `OUT+` (measure 5.0 V first)", "ESP32 `VIN` and L298N `5V`. Remove the L298N 5V-EN jumper"],
        ["1000 uF capacitor", "across L298N `12V` and `GND`, stripe to `GND`"],
        ["Front motor", "L298N `OUT1`, `OUT2`"],
        ["Rear motor", "L298N `OUT3`, `OUT4`"]]),
    ("p", "Signals:"),
    ("table", ["ESP32", "L298N", "ESP32", "L298N"], [
        ["GPIO 22", "`ENA`", "GPIO 23", "`ENB`"],
        ["GPIO 16", "`IN1`", "GPIO 18", "`IN3`"],
        ["GPIO 17", "`IN2`", "GPIO 19", "`IN4`"]]),
    ("note", "Take the two jumpers off `ENA` and `ENB`. Battery voltage sensing on GPIO 34 (100 k and 22 k divider) "
             "is optional and is the same as on the Olivaw car."),
    ("step", "E2", "Deck on", "", [(4, "M3x8")], "e2", "Motor wires up to the L298N, then four screws in the corners.", 8.0),

    ("h", "F  Battery"),
    ("step", "F1", "Battery tray", "", [(1, "tray"), (4, "M3x8")], "f1", "Robot on its back. Four screws.", 7.6),
    ("step", "F2", "Battery", "", [(1, "battery")], "f2",
     "Thread the strap through the two slots in the tray floor. Slide the pack in from the rear and close the strap.", 7.0),

    ("h", "First run"),
    ("p", "Firmware: [olivaw-fw](https://github.com/Project-Olivaw/olivaw-fw), unchanged. "
          "App: [olivaw-pilot](https://github.com/Project-Olivaw/olivaw-pilot)."),
    ("table", ["Step", "Do", "Expect"], [
        ["1", "Put the robot on a box so the feet hang free. Switch on", "ESP32 LED on, nothing moves"],
        ["2", "Connect with the app. Both sticks forward, gently, the same amount", "the legs walk forward"],
        ["3", "Put it on the floor. Both sticks forward", "it trots: diagonal legs together"]]),
    ("table", ["If", "Fix"], [
        ["the motors hum and the legs do not move", "the motors fight each other: swap the two wires of **one** motor at the L298N"],
        ["it walks backward", "swap the wires of **both** motors"],
        ["one leg is out of step", "that crank is half a turn off: see B6"],
        ["a chain clicks or jumps", "chain too loose or dots not aligned: see A3"],
        ["it stalls on carpet", "too heavy for the motors: try a lighter battery"]]),
    ("warn", "Always move both sticks together. Unequal commands make the two motors pull against each other through the "
             "chains. Keep the 55 percent power limit of the firmware on a 3S pack, and keep a cell alarm on the battery."),
]
