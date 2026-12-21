// The parts of one Jansen leg as figure parts, drawn in the leg frame of walker.mjs at the joint
// positions of a crank angle. Each moving member is one part carrying the small hardware that rides
// with it (thrust rings, spacers, washers, screw heads), so a live item moves as one piece.
// Layers, eyes and the foot come from params.toml and the CAD table (params.mjs).
import * as k from "../kit/vendor/anatomy/kit/iso-kit.mjs";
import { builder } from "../kit/core/part.mjs";
import { screw } from "../kit/parts/hardware.mjs";
import { CAD, CRANK_EYE, CRANK_Y, EYE, BAR_W, K_W, LX, LYR, LZ, P_, barOutline, bowedLine, darkFill, discShape, faceRing, plate, solve, eyedStrip, windowOf } from "./walker.mjs";

const GAP = P_.layers.layer_gap_mm;
const INS_EYE = (CAD.insert_boss + 3) / 2;   // insert_eye_dia = insert_boss + 3 mm (walker_params.py)
const RING = CAD.thrust_dia / 2;
const SPACER = CAD.spacer_od / 2;
const RAD = Math.PI / 180;
const REF = (() => { const s = solve(0); return Math.atan2(s.F[1] - s.E[1], s.F[0] - s.E[0]); })();

/** A washer and a button-head screw on the face y of a joint, head toward +y. */
function capScrew(b, at, y, { washer = true, lit = false } = {}) {
  let face = y;
  if (washer) {
    b.mat("steel", () => discShape(b, at, 3.5, y, y + 0.5, { tone: "mid", name: "washer" }));
    face = y + 0.5;
  }
  b.add(screw(b.P, { at: b.F.p([at[0], face, at[1]]), axis: [0, -1, 0], head: "button", shown: 0, material: "black", lit, name: `${b.name}-screw` }));
}

/** A thrust ring (or spacer) of radius r from y0 to y1 at a joint, in the member's material. */
const ring = (b, at, y0, y1, r = RING) => discShape(b, at, r, y0, y1, { tone: "mid", name: "ring" });

/** The crank arm: O to A, its counterbored axle screw at O, the spacer that starts the pin stack. */
export function crank(P, opts = {}) {
  const { deg = 0 } = opts;
  const b = builder(P, opts, opts.name ?? "crank");
  const j = solve(deg);
  b.mat("print-black", () => {
    plate(b, barOutline(j.O, j.A, CRANK_EYE, CRANK_EYE), CRANK_Y[0], CRANK_Y[1], { tone: "hi", name: "arm" });
    const bore = faceRing(b, j.O, CAD.axle_cbore_dia / 2, CRANK_Y[1]);
    b.raw(darkFill(bore)).line(bore, { tone: "mid" });
    ring(b, j.A, CRANK_Y[1], LX[0], SPACER);
  });
  b.mat("black", () => b.line(faceRing(b, j.O, 2.6, CRANK_Y[1]), { tone: "hi" }));
  b.anchor("A", [j.A[0], CRANK_Y[1], j.A[1]]);
  return b.done();
}

/** Bar k, bowed away from the post: A (a 623ZZ in a crank eye) to E (an insert eye). */
export function barK(P, opts = {}) {
  const { deg = 0 } = opts;
  const b = builder(P, opts, opts.name ?? "bar-k");
  const j = solve(deg);
  const line = bowedLine(j.A, j.E, P_.layers.k_bow_mm);
  const pieces = [];
  for (let i = 0; i < line.length - 1; i += 2) pieces.push(barOutline(line[i], line[Math.min(i + 2, line.length - 1)], K_W, K_W));
  pieces.push(barOutline(j.A, j.A, CRANK_EYE, CRANK_EYE), barOutline(j.E, j.E, INS_EYE, INS_EYE));
  b.mat("print-orange", () => {
    plate(b, eyedStrip(line, K_W, CRANK_EYE, INS_EYE), LX[0], LX[1], { tone: "hi", name: "k" }, { pieces });
    ring(b, j.A, LX[1], LYR[0], SPACER);
    ring(b, j.E, LX[1], LYR[0]);
  });
  return b.done();
}

/** A straight bar of the middle layer (j, c, f) between two joints. */
function midBar(P, opts, p0, p1, r0, r1, extra) {
  const b = builder(P, opts, opts.name);
  b.mat("print-orange", () => {
    plate(b, eyedStrip([p0, p1], BAR_W, r0, r1), LYR[0], LYR[1], { tone: "hi", name: "bar" }, { pieces: [barOutline(p0, p1, BAR_W, BAR_W), barOutline(p0, p0, r0, r0), barOutline(p1, p1, r1, r1)] });
    extra(b);
  });
  return b.done();
}

/** Bar j: A (a 623ZZ, the pin stack's spacer, washer and screw) to C. */
export function barJ(P, opts = {}) {
  const j = solve(opts.deg ?? 0);
  return midBar(P, { ...opts, name: opts.name ?? "bar-j" }, j.A, j.C, CRANK_EYE, INS_EYE, (b) => {
    // the 623ZZ seated flush in the eye: outer ring, shield, inner ring
    b.mat("steel", () => {
      const od = faceRing(b, j.A, CAD.pin_brg_od / 2, LYR[1]);
      b.raw(`<path class="iso-fill" style="fill:var(--anatomy-shade-2)" d="${od}"/>`).line(od + faceRing(b, j.A, CAD.pin_brg_od / 2 - 0.9, LYR[1]), { tone: "mid" });
    });
    ring(b, j.A, LYR[1], LZ[1], SPACER);
    ring(b, j.C, LYR[1], LZ[0]);
    capScrew(b, j.A, LZ[1]);
  });
}

/** Bar c: the post B to E. */
export function barC(P, opts = {}) {
  const j = solve(opts.deg ?? 0);
  return midBar(P, { ...opts, name: opts.name ?? "bar-c" }, j.B, j.E, EYE, EYE, (b) => {
    ring(b, j.B, LYR[1], LZ[0]);
    ring(b, j.E, LYR[1], LZ[0]);
  });
}

/** Bar f: D to F, both insert eyes. */
export function barF(P, opts = {}) {
  const j = solve(opts.deg ?? 0);
  return midBar(P, { ...opts, name: opts.name ?? "bar-f" }, j.D, j.F, INS_EYE, INS_EYE, (b) => {
    ring(b, j.D, LYR[1], LZ[0]);
    ring(b, j.F, LYR[1], LZ[0]);
  });
}

/**
 * A triangle frame of the outer layer: three eyes, rails, a rounded window, a screw at each joint.
 * `radii` sets each corner's eye (the foot corner is cut down to the blade, 4 mm under G).
 */
function triangle(b, pts, screws, radii = [EYE, EYE, EYE]) {
  const hull = pts.flatMap((p, i) => barOutline(p, p, radii[i], radii[i]));
  const rails = [0, 1, 2].map((i) => barOutline(pts[i], pts[(i + 1) % 3], Math.min(BAR_W, radii[i]), Math.min(BAR_W, radii[(i + 1) % 3])));
  const win = windowOf(pts, BAR_W, CAD.tri_fillet);
  b.mat("print-orange", () => plate(b, hullOf(hull), LZ[0], LZ[1], { tone: "hi", name: "frame" }, { holes: [win], pieces: [...rails, ...pts.map((p, i) => barOutline(p, p, radii[i], radii[i]))] }));
  for (const p of screws) capScrew(b, p, LZ[1]);
}
const hullOf = (pts) => {
  const s = [...pts].sort((a, c) => a[0] - c[0] || a[1] - c[1]);
  const cr = (o, a, c) => (a[0] - o[0]) * (c[1] - o[1]) - (a[1] - o[1]) * (c[0] - o[0]);
  const lo = [];
  for (const p of s) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
  const up = [];
  for (const p of s.reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
};

/** The upper triangle B, C, D: on the post at B. */
export function upperTriangle(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "upper");
  const j = solve(opts.deg ?? 0);
  triangle(b, [j.B, j.C, j.D], [j.B, j.C, j.D]);
  return b.done();
}

/** The lower triangle E, F, G with the foot blade under G (the TPU pad is its own part). */
export function lowerTriangle(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "lower");
  const j = solve(opts.deg ?? 0);
  triangle(b, [j.E, j.F, j.G], [j.E, j.F], [EYE, EYE, CAD.foot_thk]);
  const { blade } = footFrame(j);
  b.mat("print-orange", () => b.bar([0, 0, 0], [0, 1, 0], uvOf(b, blade), LZ[1] - CAD.foot_wid, LZ[1], { tone: "mid", name: "blade" }));
  return b.done();
}

/** The foot's turn and its two cross-sections: blade (4 mm under G) and the pad with its sole arc. */
function footFrame(j) {
  const phi = Math.atan2(j.F[1] - j.E[1], j.F[0] - j.E[0]) - REF;
  const c = Math.cos(phi);
  const s = Math.sin(phi);
  const at = ([u, w]) => [j.G[0] + c * u - s * w, j.G[1] + s * u + c * w];
  const ft = CAD.foot_thk;
  const bl = CAD.foot_len / 2;
  const blade = [[-bl, -ft], [bl, -ft], [bl, 0], [-bl, 0]].map(at);
  const pl = CAD.pad_len / 2;
  const sole = CAD.foot_thk + CAD.pad_thk;
  const arc = Array.from({ length: 15 }, (_, i) => {
    const u = pl - (2 * pl * i) / 14;
    return [u, -Math.sqrt(sole * sole - u * u)];
  });
  const pad = [[-pl, -ft], [pl, -ft], ...arc].map(at);
  return { blade, pad, phi };
}

/** Leg-plane points (x, z) as (u, v) of a bar along +y: u = -x, v = z. */
const uvOf = (b, pts) => pts.map(([x, z]) => [-x, z]);

/** The TPU pad on the foot rail: wider than the blade, its sole an arc about G. */
export function footPad(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "pad");
  const j = solve(opts.deg ?? 0);
  const { pad } = footFrame(j);
  const y1 = LZ[1] + (CAD.pad_wid - CAD.foot_wid) / 2;
  b.mat("rubber", () => b.bar([0, 0, 0], [0, 1, 0], uvOf(b, pad), y1 - CAD.pad_wid, y1, { tone: "hi", lit: opts.lit, name: "pad" }));
  b.anchor("sole", [j.G[0], LZ[1], j.G[1] - CAD.foot_thk - CAD.pad_thk]);
  return b.done();
}
