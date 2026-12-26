"""The optional builds: the page that lists them and the yellow squares, one per option and place. content_a.py and
content_b.py put each square where the work has to happen. check_opt.py checks this file against the CAD and the firmware."""

CATALOG = {
    "oled": ("0.96 inch display", "part-opt-oled"), "m2": ("M2 x 3 self-tapping", "part-opt-m2"),
    "buzzer": ("KY-006 buzzer", "part-opt-buzzer"), "speaker": ("speaker, 1 W 8 Ohm", "part-opt-speaker"),
    "amp": ("PAM8403 amplifier", "part-opt-amp"), "imu": ("GY-6500 sensor", "part-opt-imu"),
    "vbox": ("tail box", "part-opt-box"), "vlid": ("tail box lid", "part-opt-lid"),
    "npn": ("NPN transistor", "part-opt-npn"), "diode": ("1N4148 diode", "part-opt-diode"),
    "r33": ("33 Ohm", "part-opt-r33"), "r1k": ("1 kOhm", "part-opt-r1k"), "r10k": ("10 kOhm", "part-opt-r10k"),
    "r22k": ("22 kOhm", "part-opt-r22k"), "r100k": ("100 kOhm", "part-opt-r100k"),
    "c10u": ("10 uF", "part-opt-10uF"), "c100n": ("100 nF", "part-opt-100nF"),
}
BLOCKS = []
NEVER = "compiled, never flashed"

CHOOSE = [
    ("h", "Choose your options"),
    ("p", "**The normal steps build the complete robot.** Nothing on this page is needed, and no normal step waits for it. "
          "An option is a yellow square with a dashed frame and the word OPTIONAL. It stands where the work has to be done, "
          "before the step that covers the place. Its steps are called **E-opt 1**, **G-opt 2** and so on, and its parts are "
          "counted [on their own](#opt-parts). Not chosen? Skip the square."),
    ("table", ["Option", "What you get", "What it costs", "State today"], [
        ["**Battery voltage**", "volts in the app; the motors stop before the pack is hurt", "3 small parts, 1 g", "in the normal firmware; never wired"],
        ["**Motion sensor**", "a real walk, recorded on your computer", "a GY-6500 board, 2 g, taped on", NEVER],
        ["**Buzzer voice**", "chirps: a greeting, an alarm, chatter", "a KY-006 board and 6 small parts, 3 g", NEVER + " or heard"],
        ["**Eye display**", "a moving eye instead of the ice-blue lens", "a 0.96 inch display, and a tail box (print bed 22) with steel or "
         "the speaker: 21 g", NEVER + " or seen"],
        ["**Speaker**", "later: a fuller voice than the buzzer's", "speaker, PAM8403 amplifier, tail box (print bed 22): 13 g",
         "**not driven yet:** no firmware for it"]]),
    ("good", "**For a first build: only the battery voltage.** It protects the pack, and the normal firmware reads it already. Leave the "
             "rest until the robot walks: every gram costs torque, and the motors are not measured yet "
             "([`docs/bench`](../bench/README.md)). To measure the walk, add the motion sensor. Waiting costs little: the "
             "hull comes off with ten screws, its rear mass alone with three, and its guides, posts and bosses are in the normal "
             "prints. Only a **glued** ice-blue lens (step G2) cannot be undone. If a display may come later, hold the lens with tape from inside."),
    ("p", "Where each one comes back:"),
    ("table", ["Option", "E, before the deck goes on", "F and First run", "G, hull"], [
        ["Battery voltage", "[E-opt 1](#opt-battery)", "[check it](#opt-run-battery)", "nothing"],
        ["Eye display", "[E-opt 2](#opt-eye-wires)", "[spacer](#opt-spacer), [firmware](#opt-firmware), [test](#opt-run-show)",
         "[G-opt 1](#opt-eye), [G-opt 2](#opt-eye-cable), [box with steel](#opt-box)"],
        ["Buzzer voice", "[E-opt 3 and 4](#opt-buzzer)", "[firmware](#opt-firmware), [test](#opt-run-show)", "[G-opt 3](#opt-buzzer-tail)"],
        ["Motion sensor", "[E-opt 5](#opt-motion)", "[firmware](#opt-firmware), [record](#opt-run-motion)", "nothing"],
        ["Speaker", "[nothing to wire yet](#opt-speaker)", "[spacer](#opt-spacer)", "[box with speaker](#opt-box)"]]),
    ("page",),
    ("p", "**Weight and balance of every combination.** The motors need a margin of at least 1.3. The last column says how far the weight "
          "stays inside the two feet that carry it, at the worst moment of a turn. **Calculated, nothing weighed,** and with the "
          "chains in step, not one tooth back as you build them:"),
    ("table", ["You fit", "At the tail", "Spacer in F2", "Weight, margin", "Inside by"], [
        ["none of these", "nothing", "2 mm", "902 g, 1.385", "0.2 mm"],
        ["buzzer", "buzzer", "2 mm", "906 g, 1.380", "0.3 mm"],
        ["display", "box with 6 g of steel", "2 mm", "924 g, 1.353", "0.2 mm"],
        ["display, buzzer", "buzzer, box with 2 g of steel", "2 mm", "923 g, 1.354", "0.2 mm"],
        ["speaker", "box with speaker", "none", "915 g, 1.366", "0.3 mm"],
        ["speaker, buzzer", "buzzer, box with speaker", "none", "918 g, 1.361", "0.1 mm"],
        ["speaker, display", "box with speaker", "2 mm", "925 g, 1.351", "0.2 mm"],
        ["all three", "buzzer, box with speaker", "2 mm", "928 g, 1.347", "0.3 mm"]]),
    ("p", "The display without weight at the tail comes out at 0.3 mm **outside**: the robot leans on its nose. Battery voltage and motion "
          "sensor weigh about 2 g together, in the middle, and are not in the table."),
    ("p", "**Prepared, not used yet.** You will find these on the parts. Leave them alone:"),
    ("table", ["What", "Where", "Why nothing happens with it"], [
        ["Pocket for a hall sensor, with a slot for its wires", "keel, inside both side walls, 15 mm from the rear axle",
         "meant for steering. No pin and no firmware, and the magnet pocket in the coupler does not face it"],
        ["Steering: one motor for each side", "both motors, the couplers",
         "a second version: other couplers, two sensors and new firmware ([notes](../reverse-engineering.md))"],
        ["Pins `D13`, `D14`, `D35`", "ESP32", "kept free for the amplifier and a sound player; no code uses them"],
        ["Pins `D25`, `D27`", "ESP32", "a lidar on the Olivaw car. POTRO has no place for one"],
        ["Mast with a slot in its head", "rear mass (G5)", "decoration: no sensor and no wire goes in"]]),
]

PARTS = ("option", "opt-parts", "Parts of the options", "not in the counts above", [
    ("parts", [(1, "oled"), (3, "m2"), (1, "buzzer"), (1, "imu"), (1, "speaker"), (1, "amp"), (1, "vbox"), (1, "vlid")]),
    ("table", ["Option and steps", "Parts"], [
        ["Battery voltage: E-opt 1", "resistors 100 kOhm and 22 kOhm, capacitor 100 nF"],
        ["Eye display: E-opt 2, G-opt 1, 2, 5, 6", "0.96 inch OLED, 128 x 64, SSD1306, I2C, four pads; 3 screws M2 x 3 self-tapping; four wires of 20 cm; 10 cm of 4 mm "
         "braided sleeve; and the tail box with 6 g of steel (2 g with the buzzer), or with the speaker"],
        ["Buzzer voice: E-opt 3, 4, G-opt 3", "KY-006 passive buzzer board; NPN transistor (2N2222, S8050 or BC337); diode 1N4148; resistors 33 Ohm, "
         "1 kOhm, 10 kOhm; capacitor 10 uF; a strip of perforated board; hot glue"],
        ["Motion sensor: E-opt 5", "GY-6500 board (MPU-6500); four wires; thin double-sided tape"],
        ["Speaker: G-opt 4, 6, 7", "speaker 1 W 8 Ohm; Mini PAM8403 amplifier; the tail box; foam tape"],
        ["Tail box: G-opt 4 to 6", "`hull_voice_box` and `hull_voice_lid`, black PLA+, bed 22, 7 g; 2 screws M3 x 6 and 2 M3 washers"]]),
    ("note", "**Bed 22 is not only for the speaker.** A display without a speaker needs the same box, with steel in it. With the display, "
             "leave out bed 16, the ice-blue lens; its black frame (the bezel) stays."),
    ("note", "**Measure the speaker before you print the box.** The box is drawn for one of 30 x 20 x 4.5 mm. The opening in its floor is "
             "27 x 17 mm: a 20 x 10 mm speaker falls through."),
])

INSERTS = ("option", "opt-inserts", "Inserts: none for the options", "nothing to do here", [
    ("p", "No option needs a heat-set insert. Two places look as if they did. Leave them empty: the two small bosses under the "
          "**rear mass's** roof (2.6 mm holes) and the four thin posts behind the **head's** window (1.6 mm holes). Screws cut their own "
          "thread there."),
])

PINS = ("option", "opt-pins", "All options: the pins", "for every option in this section", [
    ("p", "The ESP32 lies with its pins up, so its printed names face the deck. This is what you see from above, with every pin that "
          "an option uses:"),
    ("img", "opt-pins", 0.98),
    ("p", "Every option also needs a `GND`. Wire on the bench, with the battery off and the USB cable out. The options do not share a "
          "pin except `3V3` and `GND`: join those wires in one connector."),
])

BATTERY = ("option", "opt-battery", "Battery voltage", "in the normal firmware; never wired", [
    ("step", "E-opt 1", "Two resistors to D34", "", [(1, "r100k"), (1, "r22k"), (1, "c100n")], "opt-divider",
     "The pack's voltage is too high for the ESP32. The two resistors pass on 0.18 of it. Solder them into the wire, the "
     "capacitor close to `D34`, and put heat-shrink tube over all of it. The red wire goes under the L298N's `12V` screw, behind the "
     "switch.", "wide"),
    ("good", "**Check before the wire goes on `D34`:** battery on, meter between the middle and `GND`. 2.0 V with 11.1 V in the pack, 2.3 V with "
             "12.6 V. More than 3.1 V: the resistors are swapped, and it would damage the pin."),
])

EYE_WIRES = ("option", "opt-eye-wires", "Eye display", NEVER + " or seen", [
    ("step", "E-opt 2", "Four wires on the display", "", [(1, "oled")], "opt-eye-wires",
     "Solder the wires straight onto the four pads, flat, and lead them away to the top. **No pin header:** with pins on its back "
     "the display does not get past the rail in the head. If yours has one, unsolder it. Plugs for the ESP32 go on the other "
     "ends. Plug them in and let the display hang: you test it at First run and build it in after that (G-opt 1).", "wide"),
    ("table", ["Display", "ESP32", "Display", "ESP32"], [["`SDA`", "`D32` (GPIO 32)", "`VCC`", "`3V3`"], ["`SCL`", "`D33` (GPIO 33)", "`GND`", "`GND`"]]),
])

BUZZER = ("option", "opt-buzzer", "Buzzer voice", NEVER + " or heard", [
    ("p", "A pin of the ESP32 is too weak for a buzzer. It only switches a transistor, and the transistor switches the buzzer's 5 V. "
          "**Never wire a buzzer straight to a pin.**"),
    ("p", "**Measure the buzzer first,** in Ohm, between `S` and `-`:"),
    ("table", ["The meter shows", "It is", "Build"], [
        ["10 to 50 Ohm", "a coil (magnetic)", "exactly as drawn"],
        ["nothing, open", "a crystal (piezo)", "leave out the diode; a second 1 kOhm goes in its place"]]),
    ("step", "E-opt 3", "The transistor's little board", "", [(1, "npn"), (1, "diode"), (1, "r33"), (1, "r1k"), (1, "r10k"), (1, "c10u")],
     "opt-stage",
     "Solder it on a strip of perforated board, 17 mm wide at most. Three wires go to the deck: 5 V to the buck's `OUT+`, `GND` to a "
     "`GND` **pin of the ESP32** (not to the motor wiring), and `D4`. Two wires of 25 cm go to the buzzer: `S` is plus, `-` is minus.", "wide"),
    ("table", ["Part", "One end", "Other end"], [
        ["33 Ohm", "5 V", "buzzer plus"],
        ["Transistor `C`", "buzzer minus", ""],
        ["Transistor `E`", "`GND`", ""],
        ["1 kOhm", "`D4` (GPIO 4)", "transistor `B`"],
        ["10 kOhm", "transistor `B`", "`GND`: keeps it quiet while the ESP32 starts"],
        ["Diode 1N4148", "stripe: buzzer plus", "other end: buzzer minus"],
        ["Capacitor 10 uF", "plus: 5 V", "minus, with the stripe: `GND`"]]),
    ("note", "**Which leg is B?** Meter on the diode sign, red probe on one leg. When it shows about 0.6 to 0.7 V to **both** other legs, the "
             "red probe is on B. Of those two, the slightly higher number is E."),
    ("good", "**Check before `D4` is connected.** Battery off: no short (0 Ohm) between 5 V and `GND`. Battery on: touch `3V3` with the free end "
             "of the 1 kOhm for an instant. The buzzer clicks. Do not hold it there: the 33 Ohm gets hot."),
    ("step", "E-opt 4", "Its place on the deck", "", [], "opt-deck-stage",
     "The CAD has no holder for it. The deck is flat on both sides of the ESP32, 17 mm wide: tape it down there, on the "
     "robot's right. No bare solder joint may touch another board. The buzzer waits on its wires for the rear mass (G-opt 3).", 5.4),
])

MOTION = ("option", "opt-motion", "Motion sensor", "compiled and tested on a computer, never flashed", [
    ("step", "E-opt 5", "Sensor on the deck", "", [(1, "imu")], "opt-deck-motion",
     "The CAD has no holder for it. Thin double-sided tape, flat on the deck beside the ESP32, on the robot's left. **Chip up, the "
     "printed X arrow to the front.** Press it down hard: a loose sensor measures its own shaking.", 5.4),
    ("table", ["Sensor", "ESP32", "Sensor", "ESP32"], [["`SDA`", "`D21` (GPIO 21)", "`VCC`", "`3V3`"], ["`SCL`", "`D26` (GPIO 26)", "`GND`", "`GND`"]]),
    ("p", "Arrow another way? Set `IMU_AXES` in `olivaw-car/src/config.rs`."),
])

SPEAKER = ("option", "opt-speaker", "Speaker", "not driven yet", [
    ("p", "**Nothing to wire here.** The firmware can drive the buzzer, not the amplifier. Keep `D13` free: it is reserved for it. The "
          "speaker and its box can be built in all the same (G-opt 4), and then they balance the eye display."),
])

SPACER = ("option", "opt-spacer", "Spacer: only a speaker changes it", "decide before F2", [
    ("table", ["In the tail box", "Eye display", "Do in F2"], [
        ["speaker", "no", "**leave the spacer out,** the pack goes against the front wall: the box does the spacer's job from the tail"],
        ["speaker", "yes", "as in F2, with the spacer"],
        ["steel, or no box", "yes or no", "as in F2, with the spacer"]]),
])

FIRMWARE = ("option", "opt-firmware", "Firmware for the options", "all compiled, never flashed", [
    ("table", ["You fitted", "In olivaw-fw"], [
        ["nothing, or only battery voltage", "`./scripts/flash.sh potro`"],
        ["buzzer", "`./scripts/flash.sh potro,voice`"],
        ["display", "`./scripts/flash.sh potro,eyes`"],
        ["buzzer and display", "`./scripts/flash.sh potro,voice,eyes`"],
        ["motion sensor", "`./scripts/flash.sh potro,twin`"],
        ["buzzer, display and motion sensor", "`./scripts/flash.sh potro,voice,eyes,twin`"],
        ["speaker", "nothing yet"]]),
    ("p", "To test the buzzer with the USB cable in, `VIN` free as above and the battery on: the buzzer needs the battery, the display does not."),
])

RUN_BATTERY = ("option", "opt-run-battery", "Battery voltage: does it work?", "never tried on a robot", [
    ("table", ["Do", "Expect"], [
        ["Connect with the app", "volts and percent. 0 V and 0 % mean that the firmware sees no resistors: look at E-opt 1"],
        ["Compare with the meter on the pack", "a few tenths of a volt apart is normal"],
        ["Too far off? Correct `BATTERY_ADC_MODEL` in `olivaw-car/src/config.rs`", "the app and the meter agree"]]),
])

RUN_SHOW = ("option", "opt-run-show", "Buzzer and eye: do they work?", "never tried on a robot", [
    ("table", ["Do", "Expect"], [
        ["Switch on", "a boot arpeggio; the eye opens"],
        ["Connect with the app, then walk and stop", "a greeting; an \"understood\" when the legs start; the eye narrows as they speed up"],
        ["Leave it alone", "chatter now and then, blinks; the eye gets sleepy after 45 s and sleeps after 150 s"],
        ["USB cable in (`VIN` wire off), `./scripts/monitor.sh` in olivaw-fw, type `stats`", "whether the display answers, and the timings"],
        ["Type `say happy`, then `say alarmed`", "that mood, now. `help` lists them all"],
        ["Type `voice off` or `eyes off`", "silence, or a dark display. `on` brings them back; every start begins with both on"]]),
    ("table", ["If", "Fix"], [
        ["no sound", "check the little board against E-opt 3. A buzzer is loudest at 1.5 to 2.5 kHz, and the motors may drown it"],
        ["the eye stays dark and `stats` says the display does not answer", "`SDA` and `SCL` swapped, no 3.3 V, or an address other than 0x3C"],
        ["the picture is shifted two columns, with a stripe at one edge", "the display has an SH1106 chip, not an SSD1306: see olivaw-eyes `docs/04-firmware.md`"]]),
    ("good", "**Test here, before the hull.** After G the display sits in the head and the buzzer under the rear roof."),
])

RUN_MOTION = ("option", "opt-run-motion", "Motion sensor: check and record", "never tried on a robot", [
    ("table", ["Do", "Expect"], [
        ["Switch on and keep the robot still for two seconds", "it finds its zero. Before that it sends no motion"],
        ["On the computer: `twin record --name first-walk` ([olivaw-twin](https://github.com/Project-Olivaw/olivaw-twin))", "a file in `runs/potro/`, and the walk live in the viewer"],
        ["By hand: nose down, then right side down, then turn it left", "pitch goes up, then roll goes up, then `imu.gz` is positive"],
        ["Without a cable: put your Wi-Fi in `olivaw-car/secrets.toml` and flash `potro,twin,uplink`", "`twin record --udp --name first-walk` records over Wi-Fi"],
        ["No `imu` in the file", "it was never still, or the wires: the robot's log says which"]]),
    ("p", "`twin` also works without the sensor: it then sends the motors' power, the battery and the events."),
])

EYE = ("option", "opt-eye", "Eye display: into the head, before G2", NEVER + " or seen", [
    ("step", "G-opt 1", "Display behind the window", "", [(1, "oled"), (3, "m2")], "opt-eye-1",
     "Glue as in G2, but **without the ice-blue lens**. Unplug the display. In from behind, **bottom edge first, leaning back**, over "
     "the rail; then upright against the posts. Three screws, **3 mm long: 5 mm come out through the face**. The fourth post, low on the "
     "robot's left, ends in the yellow window's hole: hot glue there. Hot glue on all four holds it too.", 5.6),
])

EYE_CABLE = ("option", "opt-eye-cable", "Eye display: its cable, before G3", NEVER + " or seen", [
    ("step", "G-opt 2", "Four wires back to the ESP32", "", [], "opt-eye-2",
     "Sleeve over the four wires. Out of the head's open back on the robot's right, over the deck's front edge, plugs on `D32`, `D33`, `3V3` "
     "and `GND` as before (E-opt 2). Do it now: the front mass covers the ESP32's front half.", 5.8),
    ("note", "**The robot is now nose heavy.** It needs weight at the tail: the [box with steel or speaker](#opt-box), before G4."),
])

BUZZER_TAIL = ("option", "opt-buzzer-tail", "Buzzer: into the tail, before G4", NEVER + " or heard", [
    ("step", "G-opt 3", "Buzzer in its guides", "", [(1, "buzzer")], "opt-buzzer",
     "Rear mass on its roof. Slide the board down between the two guides until it stops, its can towards the three slots. A dab of hot "
     "glue on each guide. Pins on a short edge are in the way of a guide: unsolder them and solder the two wires to the pads.", 6.4),
    ("note", "A bare round buzzer without a board does the same job, but the guides cannot hold it."),
])

BOX = ("option", "opt-box", "Tail box with speaker or steel, before G4", "never printed; speaker not driven yet", [
    ("p", "The eye display needs this box: with the speaker in it, or with steel. The steps: **4** or **5**, then **6**; **7** only with the speaker."),
    ("step", "G-opt 4", "Either: speaker in the box", "", [(1, "speaker"), (1, "vbox"), (1, "vlid")], "opt-box-1",
     "Glue the speaker on the floor over the opening, face down. The box has no hole for its wires: drill one of 2 mm and close it "
     "with hot glue afterwards. Glue the lid on all round, tube down. Air may only pass through the tube.", 6.4),
    ("step", "G-opt 5", "Or: steel on the lid", "", [(1, "vbox"), (1, "vlid")], "opt-steel",
     "Screws, nuts or washers, weighed on a kitchen scale: **6 g** with the display alone, **2 g** with display and buzzer. Glue them on the "
     "**inside of the lid**, clear of the tube: the box's floor is open, so loose steel falls out. Then glue the lid on the box.", 5.6),
    ("step", "G-opt 6", "Box under the rear roof", "", [(2, "M3x6"), (2, "washer")], "opt-box-2",
     "Rear mass on its roof. The lid's two holes on the two bosses. The screws cut their own thread: turn gently, stop when the head "
     "sits. **Do not leave out the washers:** without them the screws are 0.4 mm too long and press on the thin roof.", 6.4),
    ("step", "G-opt 7", "Amplifier, with the speaker only", "", [(1, "amp")], "opt-box-3",
     "Foam tape, on the wall above the two screws. After the screws: the board covers one of them. Leave it without power "
     "until the firmware can drive it.", 6.0),
    ("good", "**Check after G4:** no wire hangs lower than the box, and turning a crank by hand a full turn, no leg touches it. On the table the robot may rock "
             "onto a third foot. If it leans on its nose much more than on its tail, add steel, 2 g at a time."),
])
