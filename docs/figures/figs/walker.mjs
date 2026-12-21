// The walker's numbers and the drawing helpers its figures share. The linkage is solved exactly as
// sim/linkage.py solves it (same circle intersections, same sides), from hardware/params.toml via
// params.mjs. Leg frame: x along the body (the fixed pivot B at -x), y out of the chassis wall toward
// the camera (the wall's outer face at y = 0), z up, origin on the crank axle.
import * as k from "../kit/vendor/anatomy/kit/iso-kit.mjs";
import * as G from "../kit/vendor/anatomy/kit/lathe.mjs";
import PARAMS from "./params.mjs";

export const P_ = PARAMS.params;
export const CAD = PARAMS.cad;
const LK = P_.linkage;
const S = LK.scale_mm_per_unit;
export const L = Object.fromEntries(["a", "l", "m", "j", "k", "b", "d", "e", "c", "f", "g", "i", "h"].map((n) => [n, LK[n] * S]));
const RAD = Math.PI / 180;

function meet(p0, r0, p1, r1, side) {
  const dx = p1[0] - p0[0];
  const dz = p1[1] - p0[1];
  const dist = Math.hypot(dx, dz);
  const along = (r0 * r0 - r1 * r1 + dist * dist) / (2 * dist);
  const off = Math.sqrt(Math.max(r0 * r0 - along * along, 0));
  const ux = dx / dist;
  const uz = dz / dist;
  return [p0[0] + along * ux - side * off * uz, p0[1] + along * uz + side * off * ux];
}

/** Joint positions (x, z) for a crank angle in degrees, CCW from +x: sim/linkage.py `solve`. */
export function solve(deg) {
  const t = deg * RAD;
  const O = [0, 0];
  const A = [L.m * Math.cos(t), L.m * Math.sin(t)];
  const B = [-L.a, -L.l];
  const C = meet(A, L.j, B, L.b, -1);
  const E = meet(A, L.k, B, L.c, 1);
  const D = meet(B, L.d, C, L.e, 1);
  const F = meet(D, L.f, E, L.g, -1);
  const Gp = meet(E, L.i, F, L.h, 1);
  return { O, A, B, C, D, E, F, G: Gp };
}

/** The foot path, one point per degree, and its lowest z: sim/linkage.py `foot_path`. */
export const FOOT_PATH = Array.from({ length: 360 }, (_, d) => solve(d).G);
export const FOOT_LOW = Math.min(...FOOT_PATH.map((p) => p[1]));
/** In stance when within 2 mm of the lowest point, as sim/linkage.py counts it. */
export const inStance = (deg) => solve(deg).G[1] - FOOT_LOW <= 2;

// Layers outward from the wall's outer face (params.toml [layers]).
const LY = P_.layers;
export const CRANK_Y = [LY.wall_to_crank_gap_mm, LY.wall_to_crank_gap_mm + LY.crank_arm_thickness_mm];
const lay = (n) => {
  const y0 = CRANK_Y[1] + LY.layer_gap_mm + n * (LY.layer_thickness_mm + LY.layer_gap_mm);
  return [y0, y0 + LY.layer_thickness_mm];
};
export const LX = lay(0);
export const LYR = lay(1);
export const LZ = lay(2);
export const EYE = CAD.eye_dia / 2;
export const CRANK_EYE = CAD.crank_eye_dia / 2;
export const BAR_W = LY.bar_width_mm / 2;
export const K_W = LY.k_width_mm / 2;

// ---- shapes in the leg plane (x, z): polygons for plates ------------------------------------

const circle = ([cx, cz], r, n = 28) => Array.from({ length: n }, (_, i) => [cx + r * Math.cos((i / n) * 2 * Math.PI), cz + r * Math.sin((i / n) * 2 * Math.PI)]);
const hull2 = (pts) => G.hullOf(pts);
/** A bar between two eyes: the hull of its two eye circles (radii r0, r1). */
export const barOutline = (p0, p1, r0, r1) => hull2([...circle(p0, r0, 32), ...circle(p1, r1, 32)]);

/** Bar k's centre line: a parabolic bow of sagitta `bow` to the left of A -> E (sim `_bowed_k`). */
export function bowedLine(a, e, bow, n = 12) {
  const dx = e[0] - a[0];
  const dz = e[1] - a[1];
  const len = Math.hypot(dx, dz);
  const nx = -dz / len;
  const nz = dx / len;
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    const off = bow * 4 * t * (1 - t);
    return [a[0] + t * dx + off * nx, a[1] + t * dz + off * nz];
  });
}

/**
 * The outline of a strip of half width w along a centre line with round eyes of radii r0 and r1 at
 * its ends (eyes at least as wide as the strip): the two edges, cut where they enter an eye, joined
 * by the outer arc of each eye.
 */
export function eyedStrip(line, w, r0, r1, n = 40) {
  const dense = [];
  for (let i = 0; i < line.length - 1; i++) {
    for (let q = 0; q < 6; q++) dense.push([line[i][0] + ((line[i + 1][0] - line[i][0]) * q) / 6, line[i][1] + ((line[i + 1][1] - line[i][1]) * q) / 6]);
  }
  dense.push(line[line.length - 1]);
  const a = dense[0];
  const e = dense[dense.length - 1];
  const off = (sign) => dense.map((p, i) => {
    const q0 = dense[Math.max(0, i - 1)];
    const q1 = dense[Math.min(dense.length - 1, i + 1)];
    const len = Math.hypot(q1[0] - q0[0], q1[1] - q0[1]);
    return [p[0] - (sign * (q1[1] - q0[1]) * w) / len, p[1] + (sign * (q1[0] - q0[0]) * w) / len];
  }).filter((p) => Math.hypot(p[0] - a[0], p[1] - a[1]) > r0 && Math.hypot(p[0] - e[0], p[1] - e[1]) > r1);
  const left = off(1);
  const right = off(-1).reverse();
  const arc = (c, r, from, to, away) => {
    const a0 = Math.atan2(from[1] - c[1], from[0] - c[0]);
    let a1 = Math.atan2(to[1] - c[1], to[0] - c[0]);
    const out = Math.atan2(away[1], away[0]);
    let sweep = a1 - a0;
    while (sweep <= 0) sweep += 2 * Math.PI;
    const mid = a0 + sweep / 2;
    if (Math.cos(mid - out) < 0) sweep -= 2 * Math.PI;
    return Array.from({ length: n + 1 }, (_, i) => [c[0] + r * Math.cos(a0 + (sweep * i) / n), c[1] + r * Math.sin(a0 + (sweep * i) / n)]);
  };
  const dirE = [e[0] - dense[dense.length - 2][0], e[1] - dense[dense.length - 2][1]];
  const dirA = [a[0] - dense[1][0], a[1] - dense[1][1]];
  return [...arc(a, r0, right[right.length - 1], left[0], dirA), ...left, ...arc(e, r1, left[left.length - 1], right[0], dirE), ...right];
}

/** A rounded triangle window: the triangle p inset by `inset`, corners rounded to `r`. */
export function windowOf(p, inset, r, n = 8) {
  const cx = (p[0][0] + p[1][0] + p[2][0]) / 3;
  const cz = (p[0][1] + p[1][1] + p[2][1]) / 3;
  // lines of the sides moved inward by inset + r, their corners, then a circle of r at each corner
  const lines = [0, 1, 2].map((i) => {
    const a = p[i];
    const b = p[(i + 1) % 3];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    let nx = -(b[1] - a[1]) / len;
    let nz = (b[0] - a[0]) / len;
    if ((cx - a[0]) * nx + (cz - a[1]) * nz < 0) { nx = -nx; nz = -nz; }
    const d = inset + r;
    return [[a[0] + nx * d, a[1] + nz * d], [b[0] + nx * d, b[1] + nz * d]];
  });
  const cross = (l0, l1) => {
    const [p1, p2] = l0;
    const [p3, p4] = l1;
    const den = (p1[0] - p2[0]) * (p3[1] - p4[1]) - (p1[1] - p2[1]) * (p3[0] - p4[0]);
    const t = ((p1[0] - p3[0]) * (p3[1] - p4[1]) - (p1[1] - p3[1]) * (p3[0] - p4[0])) / den;
    return [p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])];
  };
  const corners = [0, 1, 2].map((i) => cross(lines[(i + 2) % 3], lines[i]));
  return hull2(corners.flatMap((c) => circle(c, r, n * 3)));
}

// ---- drawing a flat plate that lies in the leg plane ---------------------------------------

const toWorld = (F, [x, z], y) => F.p([x, y, z]);

/** Clip a screen segment to a convex screen polygon (Cyrus-Beck); null when outside. */
function clipSeg(a, b, poly) {
  let t0 = 0;
  let t1 = 1;
  const d = [b[0] - a[0], b[1] - a[1]];
  const area = poly.reduce((s, p, i) => s + p[0] * poly[(i + 1) % poly.length][1] - poly[(i + 1) % poly.length][0] * p[1], 0);
  for (let i = 0; i < poly.length; i++) {
    const p = poly[i];
    const q = poly[(i + 1) % poly.length];
    // inward normal of edge p -> q
    const n = area > 0 ? [-(q[1] - p[1]), q[0] - p[0]] : [q[1] - p[1], -(q[0] - p[0])];
    const num = n[0] * (a[0] - p[0]) + n[1] * (a[1] - p[1]);
    const den = n[0] * d[0] + n[1] * d[1];
    if (Math.abs(den) < 1e-12) {
      if (num < 0) return null;
      continue;
    }
    const t = -num / den;
    if (den > 0) t0 = Math.max(t0, t);
    else t1 = Math.min(t1, t);
    if (t0 > t1) return null;
  }
  return [[a[0] + d[0] * t0, a[1] + d[1] * t0], [a[0] + d[0] * t1, a[1] + d[1] * t1]];
}

/**
 * A plate of any outline (and convex windows) in the leg plane, from y0 to y1, drawn the way the
 * kit's `extrude` draws a floor prism: visible side faces by tone, the face toward the camera on
 * top, creases faint, the silhouette as the edge. Returns the solid's SVG; record its audit shape
 * separately (convex pieces).
 */
export function plateSvg(F, P, outline, y0, y1, { holes = [], tone = "hi", lit = false } = {}) {
  const V = G.viewOf(P);
  const Lt = G.lightOf(P);
  const ny = F.v([0, 1, 0]);
  const front = G.dot3(ny, V) > 0 ? y1 : y0;
  const back = front === y1 ? y0 : y1;
  const capN = front === y1 ? ny : G.mul3(ny, -1);
  const shade = (n) => G.bandOf(G.dot3(G.unit3(n), Lt));
  const fill = (d, band) => (band >= 4 ? `<path class="iso-top" d="${d}"/>` : `<path class="iso-shade" data-shade="${band}" d="${d}"/>`);
  const ring = (pts, y) => pts.map((p) => k.iso(toWorld(F, p, y), P));
  const area = (pts) => pts.reduce((s, p, i) => s + p[0] * pts[(i + 1) % pts.length][1] - pts[(i + 1) % pts.length][0] * p[1], 0);
  const ccw = (pts) => (area(pts) > 0 ? pts : [...pts].reverse());
  const sides = [];
  const lines = { crease: [], edge: [] };
  const loop = (pts, hole) => {
    const p = ccw(pts);
    const n = p.length;
    const fr = ring(p, front);
    const bk = ring(p, back);
    const raw = p.map((a, i) => {
      const b = p[(i + 1) % n];
      // outward normal of a CCW loop in (x, z) is (dz, -dx); for a hole it points into the window
      const o = [b[1] - a[1], 0, -(b[0] - a[0])];
      return G.unit3(F.v([hole ? -o[0] : o[0], 0, hole ? -o[2] : o[2]]));
    });
    // A curved edge is sampled finely: smooth each facet's normal over its gently turning
    // neighbours, so tones and the seen/hidden split do not flicker facet by facet.
    const facing = raw.map((w, i) => {
      let sum = [0, 0, 0];
      for (let d = -3; d <= 3; d++) {
        const q = raw[(i + d + n) % n];
        if (G.dot3(q, w) > Math.cos(32 * RAD)) sum = G.add3(sum, q);
      }
      const m = G.unit3(sum);
      return { w: m, seen: G.dot3(m, V) > 1e-9 };
    });
    p.forEach((_, i) => {
      if (!facing[i].seen) return;
      const j = (i + 1) % n;
      sides.push(fill(k.pathOf([fr[i], fr[j], bk[j], bk[i]], true), shade(facing[i].w)));
    });
    if (!hole) {
      for (let i = 0; i < n; i++) {
        const j = (i + 1) % n;
        (facing[i].seen ? lines.crease : lines.edge).push(k.pathOf([fr[i], fr[j]]));
        if (facing[i].seen) lines.edge.push(k.pathOf([bk[i], bk[j]]));
        if (facing[i].seen !== facing[(i - 1 + n) % n].seen) lines.edge.push(k.pathOf([fr[i], bk[i]]));
      }
    } else {
      lines.edge.push(k.pathOf(fr, true));
      for (let i = 0; i < n; i++) {
        const j = (i + 1) % n;
        if (!facing[i].seen) continue;
        const cut = clipSeg(bk[i], bk[j], fr);
        if (cut) lines.crease.push(k.pathOf(cut));
      }
    }
    return { fr, bk };
  };
  const outer = loop(outline, false);
  const inner = holes.map((h) => loop(h, true));
  const capD = [k.pathOf(outer.fr, true), ...inner.map((h) => k.pathOf(h.fr, true))].join("");
  const capBand = shade(capN);
  const cap = capBand >= 4 ? `<path class="iso-top" fill-rule="evenodd" d="${capD}"/>` : `<path class="iso-shade" data-shade="${capBand}" fill-rule="evenodd" d="${capD}"/>`;
  const base = [k.pathOf(outer.bk, true), ...inner.map((h) => k.pathOf(h.bk, true))].join("");
  return `<g class="iso-solid"${lit ? " data-lit" : ""}><path class="iso-fill" fill-rule="evenodd" d="${base}"/>${sides.join("")}${cap}`
    + `<path class="iso-line iso-crease" data-tone="faint" d="${lines.crease.join("")}"/>`
    + `<path class="iso-line iso-edge" data-tone="${tone}" d="${lines.edge.join("")}"/></g>`;
}

/** Audit descriptor of a convex outline in the leg plane, y0 to y1 (a prism along +y). */
export function prismShape(F, outline, y0, y1, name) {
  const A = G.frameAlong(F.p([0, 0, 0]), F.v([0, 1, 0]));
  const uv = outline.map(([x, z]) => {
    const q = G.sub3(F.p([x, 0, z]), A.o);
    return [G.dot3(q, A.u), G.dot3(q, A.v)];
  });
  return { kind: "prism", args: [A, uv, y0, y1, { name }] };
}

/** A turned disc on the leg plane's normal at (x, z), from y0 to y1 (washers, rings, spacers). */
export const discShape = (b, [x, z], r, y0, y1, style, opts = {}) => b.turned([x, y0, z], [0, 1, 0], [[0, r], [y1 - y0, r]], style, { steps: 40, ...opts });

/** The leg-plane drawing of a part: draw with plateSvg and record convex pieces. */
export function plate(b, outline, y0, y1, style = {}, { holes = [], pieces = [outline] } = {}) {
  b.raw(plateSvg(b.F, b.P, outline, y0, y1, { holes, tone: style.tone ?? "hi", lit: style.lit }));
  pieces.forEach((piece, i) => b.shape(prismShape(b.F, piece, y0, y1, `${b.name}.${style.name ?? "plate"}${i}`).kind, ...prismShape(b.F, piece, y0, y1, `${b.name}.${style.name ?? "plate"}${i}`).args));
  for (const [x, z] of outline) b.bound(b.F.p([x, y0, z]), b.F.p([x, y1, z]));
}

/** Flat circles on the face y of a plate at (x, z): a seated bearing's rings, a counterbore. */
export function faceRing(b, [x, z], r, y, n = 40) {
  return k.pathOf(Array.from({ length: n }, (_, i) => k.iso(b.F.p([x + r * Math.cos((i / n) * 2 * Math.PI), y, z + r * Math.sin((i / n) * 2 * Math.PI)]), b.P)), true);
}
export const darkFill = (d) => `<path class="iso-fill" style="fill:var(--anatomy-shade-0)" d="${d}"/>`;
