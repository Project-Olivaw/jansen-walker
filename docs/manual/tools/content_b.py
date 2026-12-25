"""Manual content, second half: the seven builds, wiring and first run."""
BLOCKS = [
    ("h", "A  Drive unit"),
    ("step", "A1", "Couplers on a motor", "x 2", [(1, "motor"), (2, "coupler")], "a1",
     "Push a coupler onto each end of the shaft.", 5.6),
    ("step", "A2", "Two chains", "x 2", [(26, "link"), (26, "pin")], "a2",
     "Join 26 links with filament pins. Leave each chain open for now.", 4.6),
    ("page",),
    ("step", "A3", "Close the chains", "", [], "a3",
     "Lay the motors 64 mm apart, shaft to shaft, cans pointing out. Turn one motor until the dots of both its "
     "sprockets are up. Turn the other motor until both its dots are **one tooth outwards**, away from the first motor. "
     "Wrap each chain round two sprockets and push in the last pin.", 6.6),
    ("img", "a3-dots", 0.62),
    ("note", "Why one tooth: feet that are on the floor together move at different speeds, so some slide, and sliding costs "
             "torque. With the rear axle one tooth (36 degrees) behind, they slide about four times less. It does not "
             "matter which motor becomes the front one. One tooth **inwards** is worse than none. Calculated and "
             "simulated, not measured yet: [`docs/bench`](../bench/README.md)."),

    ("h", "B  Keel"),
    ("p", "The keel is the chassis of the Vanguard hull: the same tub, bearing seats, post pockets and inserts, with "
          "faceted corners and two bosses in the front face for the chin."),
    ("step", "B1", "Bearings", "", [(4, "627")], "b1", "Press them in from the inside until they stop.", 6.4),
    ("step", "B2", "Pivot posts", "both sides", [(4, "post"), (8, "M3x8")], "b2",
     "Flange into the pocket in the wall. Two screws each, no washers.", 6.0),
    ("step", "B3", "Drive unit in", "", [], "b3",
     "Lower the drive unit into the tub. Squeeze each pair of couplers towards its motor so they pass between the bearings.", 7.6),
    ("step", "B4", "Motor clamps", "", [(2, "clamp"), (4, "M3x12")], "b4", "One clamp over each gearbox.", 6.4),
    ("step", "B5", "Cranks", "both sides", [(4, "crank"), (4, "M3x20")], "b5",
     "Sleeve through the bearing, key into the coupler, screw through the crank. No washer.", 6.0),
    ("step", "B6", "Check the timing", "", [], "b6",
     "Turn a crank until the front ones are level. Seen from above, left cranks point back and right cranks point "
     "forward. If a crank is wrong, take it off and put it back half a turn round.", 8.4),
    ("img", "b6-side", 0.62),
    ("good", "**Check from the left side:** the front crank is level and points back. The rear crank points back and **down**, "
             "one tooth behind. If it points back and up, both chains are one tooth the wrong way: open them and go back "
             "to A3."),

    ("h", "C  Leg"),
    ("p", "Build four: two left-hand legs from the `_L` parts and two right-hand legs from the `_R` parts. "
          "The pictures show a left-hand leg. A right-hand leg is its mirror image."),
    ("step", "C1", "Bearings", "", [(1, "bar_k"), (1, "bar_j"), (2, "623")], "c1",
     "Press a 623ZZ into the big eye of bar k and of bar j. The first bar j has its bearing already, from test T1.", 5.0),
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
             "Diagonal legs move almost as a pair, the rear one a little later."),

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
    ("p", "Optional voice and eye. Wire them now if you will fit them: the hull covers the deck. The firmware needs "
          "its `voice` and `eyes` features (see First run)."),
    ("table", ["Part", "Wire"], [
        ["NPN transistor", "base to GPIO 4 through 1 kOhm, 10 kOhm from base to `GND`, emitter to `GND`"],
        ["Buzzer", "plus to buck `OUT+` (5 V) through 33 Ohm, minus to the transistor's collector"],
        ["1N4148 diode", "across the buzzer: stripe (cathode) to the 5 V side, the other end to the collector"],
        ["10 uF capacitor", "across 5 V and `GND`, next to the stage"],
        ["Eye display, four wires", "`SDA` to GPIO 32, `SCL` to GPIO 33, `VCC` to ESP32 `3V3`, `GND` to ESP32 `GND`"]]),
    ("note", "Measure the buzzer before wiring it: 10 to 50 Ohm between its pins is a magnetic element and needs the "
             "transistor and the diode; open is a piezo: leave the diode out and put 1 kOhm across it. Never wire a "
             "buzzer straight to a GPIO. Its ground goes back to the ESP32's `GND` pin, not through the motor wiring. "
             "On the KY-006 use `S` and `-`; check its pinout with the meter `[measure]`."),
    ("step", "E2", "Deck on", "", [(4, "M3x8")], "e2", "Motor wires up to the L298N, then four screws in the corners.", 8.0),

    ("h", "F  Battery"),
    ("step", "F1", "Battery tray", "", [(1, "tray"), (4, "M3x8")], "f1", "Robot on its back. Four screws.", 7.6),
    ("step", "F2", "Spacer and battery", "", [(1, "bspacer"), (1, "battery")], "f2",
     "Thread the strap through the two slots in the tray floor. Push the 2 mm spacer in from the rear against the "
     "tray's front wall, then slide the pack in behind it and close the strap.", 7.0),
    ("note", "The spacer moves the pack 1 mm back, which balances the hull over the feet. With the speaker box of the "
             "optional voice fitted and no eye display, leave the spacer out: the box's grams do the same job from the "
             "tail."),

    ("h", "First run"),
    ("p", "Firmware: [olivaw-fw](https://github.com/Project-Olivaw/olivaw-fw) (`./scripts/flash.sh`; with the "
          "voice and the eye, `./scripts/flash.sh voice,eyes`). "
          "App: [olivaw-pilot](https://github.com/Project-Olivaw/olivaw-pilot)."),
    ("table", ["Step", "Do", "Expect"], [
        ["1", "Put the robot on a box so the feet hang free. Switch on", "ESP32 LED on, nothing moves"],
        ["2", "Connect with the app. Both sticks forward, gently, the same amount", "the legs walk forward"],
        ["3", "Put it on the floor. Both sticks forward", "it trots: diagonal legs almost together"]]),
    ("table", ["If", "Fix"], [
        ["the motors hum and the legs do not move", "the motors fight each other: swap the two wires of **one** motor at the L298N"],
        ["it walks backward", "swap the wires of **both** motors"],
        ["one leg is out of step", "that crank is half a turn off: see B6"],
        ["it stops at the same point of every turn", "look at B6 from the side: both chains one tooth back? Then the motors: "
         "[`docs/bench`](../bench/README.md) says how to measure them"],
        ["a chain clicks or jumps", "chain too loose or dots not aligned: see A3"],
        ["it stalls on carpet", "too heavy for the motors: try a lighter battery"]]),
    ("p", "With the voice and the eye (none of this has been tried on a walker yet):"),
    ("table", ["Do", "Expect"], [
        ["Switch on", "a boot arpeggio; the eye opens"],
        ["Connect with the app, then walk and stop", "a greeting; two beeps when the legs start; the eye narrows as they speed up"],
        ["Leave it alone", "chatter now and then, blinks; the eye gets sleepy after 45 s"],
        ["Serial monitor (`./scripts/monitor.sh` in olivaw-fw), type `stats`", "whether the display answers, and the timings"],
        ["Type `voice off` or `eyes off`", "silence, or a dark display (`on` brings them back; every boot starts on)"]]),
    ("table", ["If", "Fix"], [
        ["no sound", "check the stage against E1; a buzzer is loudest at 1.5 to 2.5 kHz and the motors may drown it"],
        ["the eye stays dark and `stats` says the display does not answer", "SDA and SCL swapped, no 3.3 V, or an address other than 0x3C"],
        ["the picture is shifted two columns with a stripe at one edge", "the module is an SH1106, not an SSD1306: see olivaw-eyes `docs/04-firmware.md`"]]),
    ("warn", "Always move both sticks together. Unequal commands make the two motors pull against each other through the "
             "chains. Keep the 55 percent power limit of the firmware on a 3S pack, and keep a cell alarm on the battery."),

    ("h", "G  Hull"),
    ("p", "Do the first run before this: the hull covers the wiring. It comes off again with ten screws."),
    ("step", "G1", "Chin", "", [(1, "chin"), (2, "M3x8")], "g1",
     "Chin plate against the keel's front face, platform forward. Two screws into the chin inserts.", 6.6),
    ("step", "G2", "Head", "", [(1, "head"), (2, "M3x8")], "g2",
     "Glue the bezel round the eye window, the ice-blue lens into the window from inside and the yellow status "
     "window into its hole. Head on the platform, two screws up from below into the rail.", 6.6),
    ("note", "Optional eye display: a 0.96 inch SSD1306 module goes on the four standoffs behind the window instead "
             "of the lens (four M2 x 5 self-tapping screws). Its four wires run along the ceiling, out of the open back "
             "and down to the deck: SDA to GPIO 32, SCL to GPIO 33, VCC to 3.3 V, GND. With the display fitted the "
             "walker is nose heavy: put 6 g of steel (washers) in the speaker box at the tail, or fit the speaker."),
    ("step", "G3", "Front mass", "", [(1, "front"), (2, "M3x12")], "g3",
     "Take out the two front deck screws. Lower the front mass on; two M3 x 12 down through the holes in its roof "
     "and its tubes, through the deck into the same inserts.", 7.4),
    ("step", "G4", "Spine and rear mass", "", [(1, "spine"), (1, "rear"), (2, "M3x12")], "g4",
     "Push the spine's front end into the slot in the front mass. Take out the two rear deck screws. Set the rear mass "
     "down just behind its place and slide it forward over the spine's rear end, then two M3 x 12 as in G3.", 7.4),
    ("step", "G5", "Spine screws, caps, mast", "", [(2, "M3x8"), (1, "mast")], "g5",
     "One screw through each roof into the spine. Press the four caps into the screwdriver holes and the mast into "
     "its socket on the rear mass.", 6.8),
    ("step", "G6", "Livery", "", [], "g6",
     "Glue the inlays into their pockets (0.1 mm clearance: a drop of CA glue each): chevrons on the nose, a "
     "pinstripe along each side, the 01 and the hazard mark on the rear. The P.O.T.R.O. plate goes on the tail, the "
     "model plate on the rear roof.", 7.0),
    ("good", "**Check:** turn one crank slowly through a full turn. No leg touches the hull: the design leaves at least "
             "4 mm. Then the first run again, on the floor."),
]
