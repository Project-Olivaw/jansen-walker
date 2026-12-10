/** The leg linkage, solved the same way as sim/linkage.py (lengths from hardware/params.toml). */
export type P = readonly [number, number];
export type Joints = Record<"O" | "A" | "B" | "C" | "D" | "E" | "F" | "G", P>;

const L = { a: 38, b: 41.5, c: 39.3, d: 40.1, e: 55.8, f: 39.4, g: 36.7, h: 65.7, i: 49, j: 50, k: 61.9, l: 7.8, m: 15 };

/** Intersection of two circles, left (+1) or right (-1) of the line p0 -> p1. */
const meet = (p0: P, r0: number, p1: P, r1: number, side: number): P => {
  const dx = p1[0] - p0[0];
  const dz = p1[1] - p0[1];
  const dist = Math.hypot(dx, dz);
  const along = (r0 * r0 - r1 * r1 + dist * dist) / (2 * dist);
  const off = Math.sqrt(Math.max(r0 * r0 - along * along, 0));
  const ux = dx / dist;
  const uz = dz / dist;
  return [p0[0] + along * ux - side * off * uz, p0[1] + along * uz + side * off * ux];
};

/** Joints for a crank angle in degrees. x is towards the foot side, z is up, the crank axle is at 0, 0. */
export const solve = (deg: number): Joints => {
  const th = (deg * Math.PI) / 180;
  const O: P = [0, 0];
  const A: P = [L.m * Math.cos(th), L.m * Math.sin(th)];
  const B: P = [-L.a, -L.l];
  const Cc = meet(A, L.j, B, L.b, -1);
  const E = meet(A, L.k, B, L.c, 1);
  const D = meet(B, L.d, Cc, L.e, 1);
  const F = meet(D, L.f, E, L.g, -1);
  const G = meet(E, L.i, F, L.h, 1);
  return { O, A, B, C: Cc, D, E, F, G };
};

/** The closed path of the foot, one point per `step` degrees. */
export const footPath = (step = 4): P[] => {
  const out: P[] = [];
  for (let d = 0; d < 360; d += step) out.push(solve(d).G);
  return out;
};

/** Bars as joint pairs, and the two rigid triangles. */
export const BARS: readonly (readonly [keyof Joints, keyof Joints])[] = [["O", "A"], ["A", "C"], ["A", "E"], ["B", "E"], ["D", "F"]];
export const TRIANGLES: readonly (readonly (keyof Joints)[])[] = [["B", "C", "D"], ["E", "F", "G"]];
