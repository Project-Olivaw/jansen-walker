// Fig 1: one leg on a section of the chassis, its crank turning. The foot's path, solved by the same
// maths as sim/linkage.py, is printed on the board behind it: a long flat bottom (the foot on the
// ground, pushing) and a quick lifted return. The leg stands at walking height, so in stance the TPU
// pad runs along the bench.
import { benchPlate } from "../kit/parts/bench.mjs";
import { builder } from "../kit/core/part.mjs";
import { screw } from "../kit/parts/hardware.mjs";
import * as k from "../kit/vendor/anatomy/kit/iso-kit.mjs";
import * as g from "../kit/core/geo.mjs";
import { clamp } from "../kit/core/time.mjs";
import { CAD, FOOT_LOW, FOOT_PATH, P_, faceRing, inStance, solve } from "./walker.mjs";
import { barC, barF, barJ, barK, crank, footPad, lowerTriangle, upperTriangle } from "./leg.mjs";

// The axle sits so that the sole's lowest point (9 mm under G) touches the bench top at z = 0.
const AXLE = -FOOT_LOW + CAD.foot_thk + CAD.pad_thk;
const LEG = { at: [0, 0, AXLE], rot: 0 };
const CH = P_.chassis;
const BOARD = { x: -120, y: -31, w: 156, d: 6, r: 1 };   // the test board the section is fixed to
const BLOCK = { x: -(CH.front_overhang_mm + CH.wall_mm), y: BOARD.y + BOARD.d, w: CH.front_overhang_mm + CH.wall_mm + 28, d: -(BOARD.y + BOARD.d), r: 3 };
const B = solve(0).B;
const FY = BOARD.y + BOARD.d;   // the board's printed face

/** The chassis section: the side wall's outer face at y = 0, the post flange pocket and its screws. */
function section(P) {
  const b = builder(P, { at: [0, 0, 0] }, "section");
  const z0 = AXLE - CH.axle_above_floor_mm - CH.floor_mm;
  const h = CH.inner_depth_mm + CH.floor_mm;
  b.mat("print-white", () => {
    b.box(BLOCK, z0, h, { tone: "mid", name: "tub", inner: k.lineSvg(g.seam(b.F, P, BLOCK, z0 + CH.floor_mm, 4), { tone: "faint" }) }, { bevel: 0.6 });
    b.line(g.planLine(b.F, P, k.insetPlan(BLOCK, CH.wall_mm), z0 + h, 4), { tone: "lo" });
    // the post's flange sits flush in a pocket of the wall; two M3 x 8 hold it
    const fl = CAD.post_flange_len / 2;
    const fw = CAD.post_flange_wid / 2;
    const on = (x, z) => k.iso(b.F.p([B[0] + x, 0, AXLE + B[1] + z]), P);
    b.line(k.pathOf([on(-fl, -fw), on(fl, -fw), on(fl, fw), on(-fl, fw)], true), { tone: "mid" });
  });
  for (const s of [-1, 1]) {
    b.add(screw(P, { at: [B[0] + (s * CAD.post_hole_pitch) / 2, 0, AXLE + B[1]], axis: [0, -1, 0], head: "button", shown: 0, name: `flange-${s}` }));
  }
  return b.done();
}

/** The pivot post B: body from the wall, neck through layer X, up to bar c. */
function post(P) {
  const b = builder(P, LEG, "post");
  const lay = P_.layers;
  const x0 = lay.wall_to_crank_gap_mm + lay.crank_arm_thickness_mm + lay.layer_gap_mm;
  b.mat("print-black", () => {
    b.turned([B[0], 0, B[1]], [0, 1, 0], [[0, CAD.post_body_dia / 2], [x0, CAD.post_body_dia / 2], [x0, CAD.post_neck_dia / 2], [x0 + lay.layer_thickness_mm + lay.layer_gap_mm, CAD.post_neck_dia / 2]], { tone: "hi", name: "post" }, { steps: 40 });
  });
  return b.done();
}

/** The board: a printed panel with the foot path, a grid and the ground line, on two gussets. */
function board(P) {
  const b = builder(P, { at: [0, 0, 0] }, "board");
  const top = 128;
  b.mat("print-white", () => b.box(BOARD, 0, top, { tone: "mid", name: "panel" }, { bevel: 0.6 }));
  const on = (x, z) => k.iso(b.F.p([x, FY + 0.02, z]), P);
  const [x0, x1, z0, z1] = [BOARD.x + 6, BOARD.x + BOARD.w - 6, 4, AXLE - CH.axle_above_floor_mm - CH.floor_mm - 6];
  b.line(k.pathOf([on(x0, z0), on(x1, z0), on(x1, z1), on(x0, z1)], true), { tone: "lo" });
  const grid = [];
  for (let x = -110; x <= x1 - 2; x += 10) grid.push(k.pathOf([on(x, z0), on(x, z1)]));
  for (let z = 14; z <= z1 - 2; z += 10) grid.push(k.pathOf([on(x0, z), on(x1, z)]));
  b.line(grid.join(""), { tone: "faint" });
  const loop = FOOT_PATH.map(([x, z]) => on(x, z + AXLE));
  b.line(k.pathOf(loop, true), { tone: "mid" });
  // the stance: the part of the path within 2 mm of the lowest point, drawn heavier
  const runs = [];
  let run = [];
  for (let d = 0; d <= 360; d++) {
    if (inStance(d % 360)) run.push(loop[d % 360]);
    else if (run.length) { runs.push(run); run = []; }
  }
  if (run.length) runs.push(run);
  b.line(runs.map((r) => k.pathOf(r)).join(""), { tone: "hi", width: 0.6 });
  return b.done();
}

function gusset(P, x) {
  const b = builder(P, { at: [x, 0, 0] }, `gusset-${x}`);
  b.mat("print-black", () => b.bar([0, BOARD.y, 0], [1, 0, 0], [[0, 0], [-16, 0], [0, 40]], -2, 2, { tone: "mid", name: "gusset" }));
  return b.done();
}

/** A brass ring on the board that follows the foot's place on the printed path. */
function follower(P, G) {
  const b = builder(P, { at: [0, 0, 0] }, "follower");
  b.mat("brass", () => b.turned([G[0], FY, G[1] + AXLE], [0, 1, 0], [[0, 2.4], [0.8, 2.4], [0.8, 1.1], [1.2, 1.1]], { tone: "hi", lit: true, name: "ring" }, { steps: 28 }));
  return b.done();
}

const RPM_TOUR = 7.5;   // 8 s a turn for the eye; walking speed is about 120 rpm (sim/report.py)

export default {
  id: "linkage",
  fig: "Fig 1",
  title: "One turn of the crank, one step",
  hint: "drag to set the crank speed",
  caption: "One front leg on a section of the chassis, at walking height. The crank turns once; the joints follow the solver in sim/linkage.py, and the foot traces the path printed on the board: a flat bottom for just over half the turn (heavier line, foot within 2 mm of its lowest point) and a lifted return. Step 63 mm, lift 22.5 mm.",
  keys: [{ mark: "lit", label: "follower: where the foot is on its path" }, { mark: "mid", label: "board: the foot path from sim/linkage.py" }],
  width: 960,
  height: 620,
  camera: { azimuth: 58, pad: 22 },
  model: {
    duration: 8,
    init: () => ({ deg: 200, rpm: RPM_TOUR }),
    input: () => ({ rpm: RPM_TOUR }),
    step(s, u, dt) {
      const rpm = s.rpm + (clamp(u.rpm, 0, 20) - s.rpm) * Math.min(1, dt / 0.4);
      return { rpm, deg: (s.deg + rpm * 6 * dt) % 360 };
    },
    readout: (s) => `crank ${Math.round(s.deg)}° · ${inStance(s.deg) ? "stance" : "swing"}`,
  },
  control: { key: "rpm", min: 0, max: 20, step: 2.5, label: "speed", initial: RPM_TOUR, describe: (v) => `${v} turns a minute` },
  scene(sc, s) {
    const deg = s.deg;
    const opt = { ...LEG, deg };
    sc.add("bench", (P) => benchPlate(P, { at: [-38, -3, 0], w: 196, d: 92 }));
    for (const x of [-100, 20]) sc.add(`gusset-${x}`, (P) => gusset(P, x));
    sc.add("board", board);
    sc.add("section", section);
    sc.add("post", post, { bias: 400 });
    sc.add("follower", (P) => follower(P, solve(deg).G), { live: true });
    sc.add("crank", (P) => crank(P, opt), { live: true, bias: 500 });
    sc.add("bar-k", (P) => barK(P, opt), { live: true, bias: 1000 });
    sc.add("bar-c", (P) => barC(P, opt), { live: true, bias: 2000 });
    sc.add("bar-f", (P) => barF(P, opt), { live: true, bias: 2000 });
    sc.add("bar-j", (P) => barJ(P, opt), { live: true, bias: 2000 });
    sc.add("upper", (P) => upperTriangle(P, opt), { live: true, bias: 3000 });
    sc.add("lower", (P) => lowerTriangle(P, opt), { live: true, bias: 3000 });
    sc.add("pad", (P) => footPad(P, opt), { live: true, bias: 3500 });
  },
  still: 2.2,
  stills: [{ name: "fig-linkage", t: 2.2 }],
  video: { from: 0, to: 8 },
};
