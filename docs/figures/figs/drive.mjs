// The drive unit as figure parts: a coupler with its sprocket on each end of a TT motor shaft, the
// 627ZZ that sits in the chassis wall, the crank keyed into the coupler, and a printed chain that
// ties a front sprocket to the rear one on the same side. Robot frame (params.toml): x forward,
// y left, z up; the axles at x = +-32, the sprockets' mid planes at y = +-21. Numbers from
// params.toml and the CAD table (params.mjs).
import * as k from "../kit/vendor/anatomy/kit/iso-kit.mjs";
import { builder } from "../kit/core/part.mjs";
import { bearing } from "../kit/parts/hardware.mjs";
import { CAD, CRANK_EYE, P_, barOutline, darkFill, faceRing, plate } from "./walker.mjs";

const RAD = Math.PI / 180;
const DR = P_.drive;
export const AX = P_.chassis.axle_spacing_mm / 2;
export const SY = DR.sprocket_plane_y_mm;
const PITCH = DR.chain_pitch_mm;
const TEETH = DR.sprocket_teeth;
export const PR = PITCH / (2 * Math.sin(Math.PI / TEETH));                     // pitch radius (walker_params pitch_rad)
const ROOT = PR - DR.chain_roller_diameter_mm / 2 - CAD.roller_clear;           // root_rad
const TIP = PR * Math.cos(Math.PI / TEETH) + CAD.link_out - CAD.link_spine_thk - 0.4; // tip_rad
const TOOTH = CAD.chain_inner_wid - 0.6;                                        // tooth_thk
const WALL_Y = P_.chassis.inner_width_mm / 2 + P_.chassis.wall_mm;             // wall's outer face
const BOSS_Y = P_.chassis.inner_width_mm / 2 - CAD.brg_boss;                   // bearing boss face, inside
// The coupler starts at the gearbox face plus coupler_gap; the kit's TT part draws a 1.8 mm boss there,
// so the figure starts the coupler at the boss's end. The shaft (kit: 8.5 mm past the boss) sits in
// the coupler's bore, recorded as a ring around it.
const GEAR_Y = P_.motor.thickness_mm / 2 + 1.85;
const BORE = P_.motor.shaft_diameter_mm / 2 + 0.1;
const LY = P_.layers;
const CRANK = [WALL_Y + LY.wall_to_crank_gap_mm, WALL_Y + LY.wall_to_crank_gap_mm + LY.crank_arm_thickness_mm];

/** y from the robot's centre line outward on side s (+1 left, -1 right). */
const out = (s, y) => s * y;
const span = (s, y0, y1) => (s > 0 ? [y0, y1] : [-y1, -y0]);

/**
 * Coupler pieces along y (outward on side s), split where the chain's plates cross so each piece
 * sorts on its own: "socket" gearbox to the sprocket, "sprocket" disc and teeth, "hub" to the bearing.
 */
export function coupler(P, opts = {}) {
  const { x = AX, s = 1, phi = 0, piece = "sprocket", lit = false } = opts;
  const b = builder(P, { at: [x, opts.y ?? 0, opts.z ?? 0] }, opts.name ?? `coupler-${piece}`);
  const r = CAD.coupler_body_dia / 2;
  const t0 = SY - TOOTH / 2;
  const t1 = SY + TOOTH / 2;
  // a turned piece, recorded as a ring round the motor shaft (`bore`) or as a solid
  const turned = (y0, y1, radius, name, bore = 0) => {
    const [a, c] = span(s, y0, y1);
    const A = b.turned([0, a, 0], [0, 1, 0], [[0, radius], [c - a, radius]], { tone: "mid", name }, { steps: 48, record: !bore });
    if (bore) b.shape("body", A, [[0, bore], [0, radius], [c - a, radius], [c - a, bore]], { name: `${b.name}.${name}` });
  };
  b.mat("print-black", () => {
    if (piece === "socket") {
      turned(GEAR_Y, t0, r, "socket", BORE);
    }
    if (piece === "sprocket") {
      const [y0, y1] = span(s, t0, t1);
      turned(t0, t1, ROOT, "disc", BORE);
      for (let i = 0; i < TEETH; i++) plate(b, toothOf(phi + (i + 0.5) * (360 / TEETH)), y0, y1, { tone: "hi", lit, name: `tooth${i}` });
      // the timing dot on the sprocket's outer face, `phi` + 90: "dot up" when phi is 0
      const face = s > 0 ? y1 : y0;
      const dot = faceRing(b, [0.62 * ROOT * Math.cos((phi + 90) * RAD), 0.62 * ROOT * Math.sin((phi + 90) * RAD)], 1.1, face, 16);
      b.raw(darkFill(dot)).line(dot, { tone: "hi" });
    }
    if (piece === "hub") turned(t1, BOSS_Y, r, "hub");
  });
  return b.done();
}

/** One tooth centred at angle a (degrees): from the root circle out to the tip, clear of the barrels. */
function toothOf(a) {
  const pt = (deg, rad) => [rad * Math.cos(deg * RAD), rad * Math.sin(deg * RAD)];
  const half = 180 / TEETH;
  return [pt(a - half * 0.62, ROOT - 0.6), pt(a - half * 0.24, TIP), pt(a + half * 0.24, TIP), pt(a + half * 0.62, ROOT - 0.6)];
}

/** The 627ZZ in the wall (the wall itself is left out of the figure), its shields toward the camera. */
export function axleBearing(P, opts = {}) {
  const { x = AX, s = 1, spin = 0 } = opts;
  const w = P_.bearings.axle_width_mm;
  const face = s > 0 ? BOSS_Y : -(BOSS_Y + w);
  return bearing(P, { at: [x, face, opts.z ?? 0], bore: P_.bearings.axle_bore_mm, od: P_.bearings.axle_od_mm, width: w, axis: [0, 1, 0], spin, name: opts.name ?? "brg" });
}

/** The crank outside the wall: arm, the ring that clamps the bearing's inner race, arrow, screw. */
export function crankArm(P, opts = {}) {
  const { x = AX, s = 1, deg = 0, lit = false } = opts;
  const b = builder(P, { at: [x, 0, opts.z ?? 0] }, opts.name ?? "crank");
  const A = [P_.linkage.m * P_.linkage.scale_mm_per_unit * Math.cos(deg * RAD), P_.linkage.m * P_.linkage.scale_mm_per_unit * Math.sin(deg * RAD)];
  const [y0, y1] = span(s, CRANK[0], CRANK[1]);
  const outer = s > 0 ? y1 : y0;
  b.mat("print-black", () => {
    const [r0, r1] = span(s, BOSS_Y + P_.bearings.axle_width_mm, CRANK[0]);
    b.turned([0, r0, 0], [0, 1, 0], [[0, CAD.axle_ring_dia / 2], [r1 - r0, CAD.axle_ring_dia / 2]], { tone: "mid", name: "ring" }, { steps: 40 });
    plate(b, barOutline([0, 0], A, CRANK_EYE, CRANK_EYE), y0, y1, { tone: "hi", lit, name: "arm" });
    // the arrow moulded into the outer face, pointing from the axle to the crank pin
    const u = [Math.cos(deg * RAD), Math.sin(deg * RAD)];
    const v = [-u[1], u[0]];
    const at = (a, c) => [u[0] * a + v[0] * c, u[1] * a + v[1] * c];
    const arrow = [at(4, -0.7), at(8.5, -0.7), at(8.5, -2), at(11.5, 0), at(8.5, 2), at(8.5, 0.7), at(4, 0.7)];
    const d = k.pathOf(arrow.map(([ax, az]) => k.iso(b.F.p([ax, outer + 0.01 * s, az]), P)), true);
    if (s > 0) b.raw(darkFill(d)).line(d, { tone: "mid" });
    const bore = faceRing(b, [0, 0], CAD.axle_cbore_dia / 2, outer);
    if (s > 0) b.raw(darkFill(bore)).line(bore + faceRing(b, [0, 0], 2.6, outer), { tone: "mid" });
  });
  if (s > 0) {
    b.mat("brass", () => {
      const ins = faceRing(b, A, 2.3, outer);
      b.raw(darkFill(ins)).line(ins + faceRing(b, A, 1.5, outer), { tone: "mid" });
    });
  }
  return b.done();
}

/**
 * The barrels' centres of one chain in the x-z plane for sprocket angle phi (degrees, both sprockets
 * turn together): 6 on the front sprocket, 7 along the bottom, 6 on the rear sprocket, 7 along the
 * top. The front and rear axles are 8 pitches apart, so the runs between seats at the same angle are
 * straight and evenly pitched.
 */
export function barrels(phi) {
  const step = 360 / TEETH;
  let a = (((phi % step) + step) % step) + 72;    // the seat angle in [72, 108)
  if (a >= 108) a -= step;
  const seat = (cx, ang) => [cx + PR * Math.cos(ang * RAD), PR * Math.sin(ang * RAD)];
  const pts = [];
  for (let i = 0; i <= 5; i++) pts.push(seat(AX, a - i * step));                    // front, top to bottom
  const fb = seat(AX, a - 180);
  for (let i = 1; i <= 7; i++) pts.push([fb[0] - i * PITCH, fb[1]]);              // bottom run, toward the rear
  for (let i = 5; i >= 0; i--) pts.push(seat(-AX, a + i * step));                 // rear, bottom to top
  const rt = seat(-AX, a);
  for (let i = 1; i <= 7; i++) pts.push([rt[0] + i * PITCH, rt[1]]);              // top run, toward the front
  return pts;
}

/** All link plates of one chain on one face ("front": outboard of the teeth, "back": inboard). */
export function chainPlates(P, opts = {}) {
  const { s = 1, phi = 0, face = "front", lit = false } = opts;
  const b = builder(P, { at: [0, 0, opts.z ?? 0] }, opts.name ?? `chain-${face}`);
  const pins = barrels(phi);
  const thick = CAD.link_plate_thk;
  const yin = face === "front" ? SY + TOOTH / 2 : SY - TOOTH / 2 - thick;
  const [y0, y1] = span(s, yin, yin + thick);
  const order = pins.map((_, i) => i).sort((i, j) => (i % 2) - (j % 2));      // inner plates, then outer
  b.mat("print-black", () => {
    for (const i of order) {
      const p = pins[i];
      const q = pins[(i + 1) % pins.length];
      plate(b, barOutline(p, q, CAD.link_end_rad, CAD.link_end_rad), y0, y1, { tone: "hi", lit, name: `plate${i}` });
    }
  });
  return b.done();
}
