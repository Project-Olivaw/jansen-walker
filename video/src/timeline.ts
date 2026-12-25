/**
 * The whole video as data. A `slot` is a piece of your footage: it shows a placeholder until
 * footage/<id>.mp4 exists. A `card` is drawn in code. Build steps come from the assembly manual
 * (docs/manual/steps.json), so the video and the manual cannot drift apart.
 *
 * To finish the edit: drop clips into footage/, run `pnpm sync`, then set `in` / `out` (seconds
 * inside the clip) on a slot here to trim it.
 */
import stepsJson from "../../docs/manual/steps.json";
import { C } from "./kit/theme";
import { Seg, Step, card, slot, stepSegments } from "./kit/types";

/** What to film and what to say for each manual step. Steps not listed are left out of the video. */
const SHOTS: Record<string, [film: string, say: string]> = {
  T1: ["Press the 627ZZ into the test piece by thumb, shake it, spin the inner ring", "Before the big prints, three small tests. A bearing should press in by hand, and stay."],
  T2: ["Push the test piece onto the motor shaft, try to twist it", "The coupler test goes on the motor shaft with no wobble."],
  T3: ["Insert, ring piece, washer, screw; then spin the ring with a finger", "And the pivot must still spin with the screw tight."],
  A1: ["Top view: push a coupler onto each end of one motor", "Start with the drive. A coupler on each end of both motors."],
  A2: ["Close-up: join four or five links with filament pins, then show a finished strip", "Twenty-six links per chain, pinned with bits of filament."],
  A3: ["Top view: motors 64 mm apart. One motor's dots up, the other's one tooth outwards. Wrap the chain and push in the last pin", "One motor's dots go up. The other motor's, one tooth out. That one tooth matters, and I will show you why."],
  B1: ["Press one bearing into the wall from the inside, then show all four", "Four big bearings go in from the inside."],
  B2: ["Post into its pocket, two screws, from the side", ""],
  B3: ["Lower the whole drive unit into the tub in one move", "The whole drive unit drops in as one piece."],
  B4: ["Clamps on, four screws, top view", ""],
  B5: ["Crank through the bearing, long screw in, from the side", "A crank on each corner, keyed into its coupler."],
  B6: ["Top view of the four cranks, point at the arrows with a finger. Then from the left side: front crank level, rear crank one tooth lower", "Check the arrows: left side back, right side forward. And from the side, the rear one is a tooth behind."],
  C1: ["Press the small bearings into bar k and bar j", "Now a leg. Small bearings first."],
  C2: ["Bar c drops on the pin of bar k", ""],
  C3: ["Lower triangle on, washers, long screw at E, short at F", "Each joint is a pin, a washer and one screw."],
  C4: ["Upper triangle on, two screws", ""],
  C5: ["Slide the TPU pad on, then fold the finished leg by hand", "Fold it by hand. Every joint must move freely. Then make three more."],
  D1: ["Slide a leg onto its post, from the side", "Legs go on a post and a crank pin."],
  D2: ["Washer and long screw into the post", ""],
  D3: ["Close-up of the stack: spacer, bar k, spacer, bar j, spacer, washer, screw", "This order matters. Do not forget the washer."],
  D4: ["All four legs on. Turn one crank slowly by hand, wide shot", "Turn one crank, and all four legs walk."],
  E1: ["Boards onto the deck, top view", "Electronics: an ESP32, an L298N and a five volt converter."],
  E2: ["Deck onto the keel, four screws", ""],
  F1: ["Robot on its back, tray on, four screws", ""],
  F2: ["Spacer pushed to the front wall, then the battery slides in from the rear, strap closed", "A thin spacer first, then the battery. It sets the balance for the hull."],
  G1: ["Chin plate onto the keel's front face, two screws", "Now the hull. The chin goes on the front of the keel."],
  G2: ["Glue the lens into the head, then the head onto the chin, two screws from below", "The head sits on the chin. The eye takes a little display later, if you want one."],
  G3: ["Front mass lowered on, two long screws down through the roof", ""],
  G4: ["Spine's front end into the front mass, rear mass slid forward over it", "The spine slides into both masses, so the middle stays open."],
  G5: ["Two spine screws, caps pressed in, mast into its socket", ""],
  G6: ["Inlays and plates glued on; slow turntable of the finished robot", "Orange inlays, the name on the tail. That is the build."],
};

/** Trims for step clips once the footage exists: seconds inside the clip. Example: a1: { in: 2, out: 14 }. */
const TRIMS: Record<string, { in?: number; out?: number; mute?: boolean }> = {};

const CHAPTER: Record<string, [name: string, makes: string]> = {
  T: ["Fit tests", "three small prints first"],
  A: ["Drive unit", "2 motors, 4 couplers, 2 chains"],
  B: ["Keel", "bearings, posts, drive unit, cranks"],
  C: ["Leg", "build it four times"],
  D: ["Legs on", "now it walks by hand"],
  E: ["Deck", "boards, switch, wiring"],
  F: ["Battery", "tray, spacer, pack, strap"],
  G: ["Hull", "chin, head, masses, spine, livery"],
};

const builds = stepSegments(stepsJson as Step[], {
  shots: SHOTS,
  chapters: CHAPTER,
  noCard: ["T"],
  trims: TRIMS,
  after: {
    T2: [slot({ id: "stall", chapter: "Fit tests", badge: "", title: "How strong are the motors?", pic: "part-tt_motor", film: "Motor clamped, a 50 mm lever pressing on a kitchen scale, one second of power; the display readable (docs/bench)", say: "Cheap motors are a lottery, so measure yours: a five centimetre lever on a kitchen scale." })],
    T3: [slot({ id: "inserts", chapter: "Inserts", badge: "58", title: "Heat-set inserts", pic: "ins-bar-f", film: "Soldering iron pushing one insert into a bar, close-up", say: "Fifty-eight heat-set inserts. Set them all before you build." })],
    E1: [
      card("wiring-fig", "Deck", "figure", "Battery to legs", "", 9, "The battery goes through the switch to the L298N, and a five volt converter feeds the ESP32.", { figure: "wiring" }),
      card("wiring", "Deck", "pairs", "Wiring", "", 14, "Six signal wires, and power through one switch. The table is in the manual.", {
        pairs: {
          left: "ESP32",
          right: "L298N",
          // the wire colours of the wiring figure (white drawn grey, brown drawn slate on the light card)
          rows: [["GPIO 22", "ENA", C.yellow], ["GPIO 16", "IN1", C.blue], ["GPIO 17", "IN2", C.green], ["GPIO 23", "ENB", C.orange], ["GPIO 18", "IN3", C.gray], ["GPIO 19", "IN4", C.slate]],
          note: "Battery → switch → L298N 12V and the 5 V buck · buck → ESP32 VIN and L298N 5V · all grounds together",
        },
      }),
    ],
  },
});

export const TIMELINE: Seg[] = [
  slot({ id: "hook", chapter: "Intro", badge: "", title: "", secs: 12, film: "The finished robot walking across the floor. Low angle, side on, your best 12 seconds", say: "This robot walks with two cheap motors and no servos. Here is how to build it." }),
  card("title", "Intro", "title", "P.O.T.R.O.", "Full build guide", 5),
  card("how-leg", "How it works", "figure", "One turn, one step", "", 10, "Each leg is a Jansen linkage. One turn of the crank is one step: the foot pushes along the ground, then lifts and comes back.", { figure: "linkage" }),
  card("how-drive", "How it works", "figure", "Two motors, one mechanism", "", 9, "Two chains tie the front axle to the rear one, so all four cranks turn together and diagonal legs step almost as one.", { figure: "drivetrain" }),
  card("parts", "Parts", "parts", "What you need", "128 printed pieces", 12, "A hundred and twenty-eight printed pieces, twelve bearings, two TT motors, an ESP32 and an L298N. Files and the manual are free, link below."),
  slot({ id: "print", chapter: "Parts", badge: "", title: "Printing", film: "Printer timelapse, or the bed full of orange leg parts", say: "Legs in orange PLA, the armour in white, the keel, spine and drive in black, feet in TPU. Only the couplers need supports." }),
  ...builds,
  slot({ id: "run-air", chapter: "First walk", badge: "", title: "First run", film: "Robot on a box, feet in the air, legs walking under power. Phone with the app in frame if you can", say: "First run with the feet in the air. If the motors only hum, swap the wires of one motor." }),
  slot({ id: "run-floor", chapter: "First walk", badge: "", title: "", secs: 14, film: "First steps on the floor: a wide shot, then one low close shot of the feet", say: "And it walks." }),
  card("tooth", "One tooth", "tooth", "Feet that fight each other", "", 15, "Feet that share the floor move at different speeds, so some of them slide, and sliding eats the motors. Put the rear axle one tooth behind, and most of that is gone. Same parts. Nothing to print."),
  slot({ id: "tooth-move", chapter: "One tooth", badge: "", title: "Both chains, one tooth", secs: 10, film: "Deck lifted aside, one pin out of each chain, the rear axle turned one tooth, chains closed again", say: "Two pins out, one tooth round, two pins in." }),
  slot({ id: "tooth-walk", chapter: "One tooth", badge: "", title: "In step, then one tooth back", secs: 14, film: "Same floor, same start line, camera on a tripod that does not move: first in step, then one tooth back (docs/bench)", say: "Same robot, same battery, same floor." }),
  card("tooth-numbers", "One tooth", "tooth-numbers", "One tooth, measured", "", 9, "And these are the numbers from my floor, not from the computer."),
  card("end", "Build your own", "end", "Build your own", "", 10, "Everything is on GitHub: models, manual, firmware and the app. If you build one, show me."),
];
