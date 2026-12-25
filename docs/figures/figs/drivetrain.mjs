// Fig 2: the drive unit on the bench with the chassis left out. Each TT motor turns one axle: a
// coupler with a sprocket on each end of its shaft, a 627ZZ, a crank. A printed chain on each side
// ties the front sprocket to the rear one, so all four cranks are one mechanism and the two motors
// add their torque. On each axle the left and right cranks point opposite ways. The rear axle runs one
// sprocket tooth behind the front one (params.toml, rear_chain_teeth_back). It turns as it does when
// the robot walks forward: the tops of the cranks move to the front.
import { benchPlate } from "../kit/parts/bench.mjs";
import { builder } from "../kit/core/part.mjs";
import { screw } from "../kit/parts/hardware.mjs";
import { ttMotor } from "../kit/parts/motors.mjs";
import { clamp } from "../kit/core/time.mjs";
import { P_ } from "./walker.mjs";
import { AX, axleBearing, chainPlates, coupler, crankArm } from "./drive.mjs";

const REAR = P_.phasing.rear_chain_teeth_back * (360 / P_.drive.sprocket_teeth);   // degrees behind, that is towards +phi
const AXLE = 28;                                 // axle height above the bench: the cranks clear it
const MOTOR = P_.motor;
const SHAFT_X = -35 + 11.4;                      // kit TT part: shaft from its local origin
const RPM_TOUR = 10;                             // 6 s a turn for the eye (walking: about 120 rpm)

/** A printed cradle under a gearbox: a flange screwed to the bench and a block up to the motor. */
function cradle(P, x0) {
  const b = builder(P, { at: [x0, 0, 0] }, `cradle-${x0 > 0 ? "front" : "rear"}`);
  const w = MOTOR.thickness_mm / 2;
  b.mat("print-black", () => {
    b.box({ x: -21, y: -w - 6, w: 42, d: 2 * w + 12, r: 2 }, 0, 3, { tone: "mid", name: "flange" }, { bevel: 0.4 });
    b.box({ x: -17, y: -w, w: 34, d: 2 * w, r: 1 }, 3, AXLE - MOTOR.width_mm / 2 - 3, { tone: "mid", name: "block" }, { bevel: 0.4 });
  });
  for (const [i, y] of [[0, -w - 3], [1, w + 3]]) b.add(screw(P, { at: [x0 + (i ? 14 : -14), y, 3], head: "button", shown: 0, name: `cradle-screw-${i}` }));
  return b.done();
}

export default {
  id: "drivetrain",
  fig: "Fig 2",
  title: "Two motors, two chains, one mechanism",
  hint: "drag to set the speed",
  caption: "The drive unit with the chassis left out. Each TT motor turns one axle through a coupler on each end of its shaft; each coupler carries a 10-tooth sprocket, and a 26-link printed chain on each side ties the front axle to the rear one. All four cranks turn together: left and right are half a turn apart, and the rear axle runs one tooth, 36 degrees, behind the front one, so the feet slide less (manual, steps A3 and B6).",
  keys: [{ mark: "lit", label: "the left chain" }, { mark: "mid", label: "cranks: the arrows point at the crank pins" }],
  width: 960,
  height: 600,
  camera: { azimuth: 50, pad: 24 },
  model: {
    duration: 6,
    init: () => ({ phi: 0, rpm: RPM_TOUR }),
    input: () => ({ rpm: RPM_TOUR }),
    step(s, u, dt) {
      const rpm = s.rpm + (clamp(u.rpm, 0, 30) - s.rpm) * Math.min(1, dt / 0.4);
      return { rpm, phi: (s.phi + 360 - ((rpm * 6 * dt) % 360)) % 360 };
    },
    readout: (s) => `front left ${Math.round((s.phi + 180) % 360)}° · rear left ${Math.round((s.phi + 180 + REAR) % 360)}°`,
  },
  control: { key: "rpm", min: 0, max: 30, step: 5, label: "speed", initial: RPM_TOUR, describe: (v) => `${v} turns a minute` },
  scene(sc, s) {
    const phi = s.phi;
    const z = AXLE;
    const yb = (y) => y * 40;                     // nearer planes (larger y) draw later
    sc.add("bench", (P) => benchPlate(P, { at: [0, 0, 0], w: 196, d: 108 }), { bias: -1e5 });
    for (const x of [AX, -AX]) {
      const front = x > 0;
      const mx = front ? AX - SHAFT_X : -AX + SHAFT_X;
      sc.add(`cradle-${front ? "f" : "r"}`, (P) => cradle(P, front ? mx - 16 : mx + 16));
      sc.add(`motor-${front ? "f" : "r"}`, (P) => ttMotor(P, { at: [mx, 0, AXLE - MOTOR.width_mm / 2], rot: front ? 0 : 180, name: `motor-${front ? "f" : "r"}` }));
      for (const side of [1, -1]) {
        const tag = `${front ? "f" : "r"}${side > 0 ? "l" : "r"}`;
        const own = front ? phi : phi + REAR;
        const deg = side > 0 ? own + 180 : own;
        sc.add(`socket-${tag}`, (P) => coupler(P, { x, s: side, z, phi: own, piece: "socket", name: `socket-${tag}` }), { bias: yb(side * 14) });
        sc.add(`sprocket-${tag}`, (P) => coupler(P, { x, s: side, z, phi: own, piece: "sprocket", name: `sprocket-${tag}` }), { live: true, bias: yb(side * 21) });
        sc.add(`hub-${tag}`, (P) => coupler(P, { x, s: side, z, phi: own, piece: "hub", name: `hub-${tag}` }), { bias: yb(side * 25.5) });
        sc.add(`brg-${tag}`, (P) => axleBearing(P, { x, s: side, z, spin: own, name: `brg-${tag}` }), { bias: yb(side * 30.5) });
        sc.add(`crank-${tag}`, (P) => crankArm(P, { x, s: side, z, deg, name: `crank-${tag}` }), { live: true, bias: yb(side * 38) });
      }
    }
    for (const side of [1, -1]) {
      const t = side > 0 ? "l" : "r";
      sc.add(`chain-in-${t}`, (P) => chainPlates(P, { s: side, z, phi, face: "back", name: `chain-in-${t}` }), { live: true, bias: yb(side * 17.5) });
      sc.add(`chain-out-${t}`, (P) => chainPlates(P, { s: side, z, phi, face: "front", lit: side > 0, name: `chain-out-${t}` }), { live: true, bias: yb(side * 24.5) });
    }
  },
  still: 1.1,
  stills: [{ name: "fig-drivetrain", t: 1.1 }],
  video: { from: 0, to: 6 },
  // The motor part carries its shaft stubs, which sit inside the couplers' bores: looked at in both
  // themes, the coupler is drawn over the shaft as it should be.
  audit: { allow: [["motor-*", "socket-*"], ["motor-*", "sprocket-*"]] },
};
