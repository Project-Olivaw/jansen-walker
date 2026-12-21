// Fig 3: the deck's wiring laid out on the bench (manual, step E1). The 3S pack feeds the L298N's
// 12V terminal through the switch, and the MP1584EN buck (fixed 5 V) feeds the ESP32's VIN and
// the L298N's logic. Six GPIOs drive the bridge: 22/16/17 the front motor (ENA, IN1, IN2), 23/18/19
// the rear one (ENB, IN3, IN4). The firmware (olivaw-fw) caps the duty at 550 per-mille on 3S.
import { benchPlate } from "../kit/parts/bench.mjs";
import { builder } from "../kit/core/part.mjs";
import { esp32DevkitV1 } from "../kit/parts/esp32.mjs";
import { buckMp1584, l298nModule, lipo } from "../kit/parts/power.mjs";
import { ttMotor } from "../kit/parts/motors.mjs";
import { leadOf } from "../kit/parts/connectors.mjs";
import { clamp } from "../kit/core/time.mjs";
import { coupler } from "./drive.mjs";

const CAP = 550;                // per-mille, olivaw-fw on a 3S pack
const PACK = 11.1;
const DROP = 2.0;               // the L298N's loss, about 2 V
const RPM_6V = 200;             // TT 1:48 without load at 6 V, seller figure [measure]
const SLOW = 4;                 // the drawing turns 4 times slower than the motor

// Layout (world mm, z up, seen from +x +y): the ESP32 at the left, the L298N in the middle with its
// 12V/GND/5V terminal facing the board, the motors at the right on printed cradles, the buck in
// front of the board, the pack behind with the switch on its + lead.
const BOARD = [-48, -6, 10.1];
const DRIVER = [40, -6, 1.6];
const BUCK = [-58, 32, 1.6];
const SWITCH = [-40, -64, 0];
const PACK_AT = [76, -78, 0];
const CRADLE = 4;
const MOTORS = [[128, -42, CRADLE], [128, 30, CRADLE]];   // front (OUT1, OUT2), rear (OUT3, OUT4)
const SHAFT_X = -35 + 11.4;

const volts = (duty) => (duty / 1000) * (PACK - DROP);

/** A cubic curve from p0 to p3 with control points c1, c2, as world points. */
const bezier = (p0, c1, c2, p3, n = 48) => Array.from({ length: n + 1 }, (_, i) => {
  const t = i / n;
  const u = 1 - t;
  return [0, 1, 2].map((j) => u * u * u * p0[j] + 3 * u * u * t * c1[j] + 3 * u * t * t * c2[j] + t * t * t * p3[j]);
});
const plus = (p, d) => [p[0] + d[0], p[1] + d[1], p[2] + d[2]];
/** A wire that leaves p along da and arrives at q along -dq, the arms `arm` mm long (or [atP, atQ]). */
const swing = (p, da, q, dq, arm = 14) => {
  const [ap, aq] = Array.isArray(arm) ? arm : [arm, arm];
  return [p, ...bezier(plus(p, da.map((v) => v * 2)), plus(p, da.map((v) => v * ap)), plus(q, dq.map((v) => v * aq)), plus(q, dq.map((v) => v * 2))), q];
};

/** A KCD1 rocker switch, 21 x 15 mm: body, flange and rocker, two tabs out of its +x end. */
function rocker(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "switch");
  b.mat("black", () => {
    b.box({ x: -10.5, y: -6.5, w: 21, d: 13, r: 0.6 }, 0, 10, { tone: "mid", name: "body" }, { steps: 2, bevel: 0.3 });
    b.box({ x: -12, y: -7.5, w: 24, d: 15, r: 1 }, 10, 2, { tone: "mid", name: "flange" }, { steps: 3, bevel: 0.3 });
    b.bar([-9, 0, 12], [0, 1, 0], [[9, 0], [-9, 0], [-9, 2.2], [0, 1.2], [9, 4.2]], -5.5, 5.5, { tone: "hi", name: "rocker" });
  });
  b.mat("brass", () => [-3, 3].forEach((y, i) => {
    b.box({ x: 10.5, y: y - 1.6, w: 4, d: 3.2, r: 0 }, 2.8, 2, { tone: "hi", name: `tab${i}` }, { steps: 1 });
    b.anchor(`tab:${i}`, [14.5, y, 3.8]);
  }));
  return b.done();
}

/** A printed cradle under a TT gearbox (local frame of a motor turned 180 degrees). */
function cradle(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "cradle");
  b.mat("print-black", () => b.box({ x: -2, y: -9.4, w: 37, d: 18.8, r: 1 }, 0, CRADLE, { tone: "mid", name: "block" }, { bevel: 0.4 }));
  return b.done();
}

/** The two solder tabs on the TT can's end, outside the can (as in olivaw-fw's car-parts). */
function motorTabs(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "tabs");
  b.mat("brass", () => [4.5, -4.5].forEach((y, i) => {
    b.box({ x: -2.5, y: y - 1, w: 2.52, d: 2, r: 0.1 }, 2.2, 2.4, { tone: "hi", name: "tab" }, { steps: 1, bevel: 0.1 });
    b.anchor(`face:${i}`, [-2.5, y, 3.4]);
  }));
  return b.done();
}

export default {
  id: "wiring",
  fig: "Fig 3",
  title: "Battery to legs",
  hint: "drag to set the duty",
  caption: "The wiring under the deck (manual, step E1). The 3S pack feeds the L298N's 12V terminal through the switch; the MP1584EN buck (a fixed 5 V board: measure it before connecting) feeds the ESP32's VIN and the L298N's 5V pin (its 5V-EN jumper off). GPIO 22, 16 and 17 drive the front motor (ENA, IN1, IN2), GPIO 23, 18 and 19 the rear one (ENB, IN3, IN4). Both get the same duty, capped at 550 per-mille: about 5 V on average from the pack. All grounds meet at the L298N. The 1000 uF capacitor across 12V and GND is left out of the drawing; the motor speed is a seller figure [measure] and drawn 4 times slower.",
  keys: [{ mark: "lit", label: "front sprocket: follows the duty" }],
  width: 960,
  height: 600,
  camera: { azimuth: 36, pad: 22 },
  model: {
    duration: 8,
    init: () => ({ duty: 0, deg: 0 }),
    input: (t) => ({ duty: t < 1 ? 0 : t < 5.5 ? CAP : t < 6.5 ? 250 : 0 }),
    step(s, u, dt) {
      const duty = s.duty + clamp(clamp(u.duty, 0, CAP) - s.duty, -60 * dt / 0.02, 60 * dt / 0.02);
      const rpm = (RPM_6V * volts(duty)) / 6;
      return { duty, deg: (s.deg + (rpm * 6 * dt) / SLOW) % 360 };
    },
    readout: (s) => `duty ${Math.round(s.duty)} · ${volts(s.duty).toFixed(1)} V`,
  },
  control: { key: "duty", min: 0, max: CAP, step: 50, label: "duty", initial: CAP, describe: (v) => `${v} per-mille` },
  scene(sc, s) {
    sc.add("bench", (P) => benchPlate(P, { w: 280, d: 168, at: [36, -18, 0] }), { bias: -1e5 });
    sc.add("board", (P) => esp32DevkitV1(P, { at: BOARD, rot: 180 }));
    sc.add("driver", (P) => l298nModule(P, { at: DRIVER, rot: 180 }));
    sc.add("buck", (P) => buckMp1584(P, { at: BUCK, rot: 180 }));
    sc.add("switch", (P) => rocker(P, { at: SWITCH }));
    sc.add("pack", (P) => lipo(P, { cells: 3, at: PACK_AT }));
    MOTORS.forEach((m, i) => {
      const tag = i ? "rear" : "front";
      sc.add(`cradle-${tag}`, (P) => cradle(P, { at: [m[0], m[1], 0], rot: 180, name: `cradle-${tag}` }));
      sc.add(`motor-${tag}`, (P) => ttMotor(P, { at: m, rot: 180, angle: s.deg, name: `motor-${tag}` }), { live: true });
      sc.add(`tabs-${tag}`, (P) => motorTabs(P, { at: [m[0] - 27, m[1], CRADLE + 22.5 / 2 - 5.8], name: `tabs-${tag}` }));
      const x = m[0] - SHAFT_X;
      for (const piece of ["socket", "sprocket"]) {
        sc.add(`${piece}-${tag}`, (P) => coupler(P, { x, y: m[1], z: m[2] + 22.5 / 2, s: 1, phi: -s.deg, piece, lit: !i && piece === "sprocket", name: `${piece}-${tag}` }), { live: true });
      }
    });

    const up = [0, 0, 1];
    const left = [-1, 0, 0];
    const right = [1, 0, 0];
    const pin = (p) => sc.anchor("board", `pin:${p}`);
    const drv = (q) => sc.anchor("driver", q);
    const shift = (q, dx, dy) => [q[0] + dx, q[1] + dy, q[2]];
    // signals: the pin farthest from the driver climbs highest. The kit's L298N puts
    // its header row against the Multiwatt's side, so ENB and IN4 come down touching the IC.
    // Each run passes over the risers of the pins nearer the driver, so the order of the lifts is fixed.
    [["D22", "ena", "wire-yellow", 15], ["RX2", "in1", "wire-blue", 25], ["TX2", "in2", "wire-green", 22.5],
      ["D23", "enb", "wire-orange", 12.5], ["D18", "in3", "wire-white", 20], ["D19", "in4", "wire-brown", 17.5]].forEach(([p, q, material, lift]) => {
      sc.cable(`sig-${q}`, leadOf(pin(p), up, drv(q), up, { out: 4, lift }), 0.45, { material, fillet: 16, touch: ["l298n.multiwatt"] });
    });
    // The 12V, GND and 5V mouths face the board (-x), 12V the frontmost. The pack's wires come low
    // from the back into the back half of a mouth; the buck's come from above into the front half.
    const vs = drv("vs");
    const gnd = drv("gnd");
    const intoMouth = (name, a, na, q, dy, out, lift, r, material) =>
      sc.cable(name, leadOf(a, na, shift(q, 0, dy), left, { out: [4, out], lift }), r, { material, fillet: 6 });
    sc.cable("pack-sw", swing(sc.anchor("pack", "lead+"), left, sc.anchor("switch", "tab:0"), right, 10), 0.7, { material: "wire-red", fillet: 0 });
    // two lanes left of the buck's drops: 12V at x -10, GND at x 9.5 (GND high where it passes pack +)
    const [mv, mg] = [shift(vs, 0, -0.9), shift(gnd, 0, -0.9)];
    const t1 = sc.anchor("switch", "tab:1");
    const pg = sc.anchor("pack", "lead-");
    // each right angle is cut in two half turns, or the bend folds on screen
    sc.cable("sw-vs", [t1, [-19, t1[1], t1[2]], [-10, t1[1] + 9, t1[2]], [-10, mv[1] - 9, mv[2]], [-1, mv[1], mv[2]], mv], 0.7, { material: "wire-red", fillet: 12 });
    sc.cable("pack-gnd", [pg, [9.5, pg[1], pg[2]], [9.5, -36, pg[2]], [9.5, mg[1] - 10, mg[2]], [9.5, mg[1], mg[2]], mg], 0.7, { material: "wire-black", fillet: 4 });
    // the buck: IN from 12V and GND, OUT+ to VIN and to the 5V pin, OUT- to the ESP32's GND
    const buck = (q) => sc.anchor("buck", q);
    intoMouth("buck-in+", buck("in+"), up, vs, 0.9, 3, 4, 0.5, "wire-red");
    intoMouth("buck-in-", buck("in-"), up, gnd, 0.9, 5, 8, 0.5, "wire-black");
    intoMouth("buck-5v", shift(buck("out+"), 0.6, 0), up, drv("5v"), 0, 7, 12, 0.45, "wire-red");
    sc.cable("buck-vin", leadOf(shift(buck("out+"), -0.6, 0), up, pin("VIN"), up, { out: 3, lift: 4 }), 0.45, { material: "wire-red", fillet: 8 });
    sc.cable("buck-gnd", leadOf(buck("out-"), up, pin("GND"), up, { out: 3, lift: 8 }), 0.45, { material: "wire-black", fillet: 8 });
    // motors: OUT1/OUT2 front, OUT3/OUT4 rear, onto the two tabs on the can's end
    MOTORS.forEach((m, i) => {
      const tag = i ? "rear" : "front";
      [["face:0", "wire-red"], ["face:1", "wire-black"]].forEach(([t, material], j) => {
        const q = `out${i * 2 + j + 1}`;
        sc.cable(`motor-${q}`, swing(drv(q), right, sc.anchor(`tabs-${tag}`, t), left, 12), 0.5, { material, fillet: 0 });
      });
    });
  },
  still: 3,
  stills: [{ name: "fig-wiring", t: 3 }],
  video: { from: 0, to: 8 },
  // Looked at in both themes: the signal leads leave the DevKit's pads beside the board's own edge,
  // and the motor part carries the shaft stub inside the coupler's bore.
  audit: { allow: [["sig-*", "board"], ["motor-*", "socket-*"], ["motor-*", "sprocket-*"]] },
};
