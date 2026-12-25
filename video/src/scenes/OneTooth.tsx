/**
 * The chain setting, in two cards. `tooth`: the robot's own linkage walking twice, chains in step and
 * one tooth back, with what the sliding feet cost (src/scrub.json, written by sim/scrub.py: calculated).
 * `tooth-numbers`: the same comparison on the bench (docs/bench/results.json). A number nobody has
 * measured is shown as not measured, never as a guess.
 */
import React from "react";
import { AbsoluteFill } from "remotion";

import results from "../../../docs/bench/results.json";
import { easeOut, rise, seg, useT } from "../kit/motion";
import { C, FONT, SAFE } from "../kit/theme";
import { Card } from "../kit/types";
import scrub from "../scrub.json";

type Row = { slope: number; forward: number; legs: Record<string, number[]>; load: Record<string, number>; loss: Record<string, number> };
type Way = { mean_mnm: number; peak_mnm: number; rows: Row[] };
const WAYS = scrub.ways as unknown as Record<"0" | "1", Way>;

const SCALE = 2.75;             // pixels per millimetre
const TURN_S = 3.2;             // seconds per crank turn: slow, for the eye
const PER_ROW_MM = (2 * Math.PI) / scrub.poses;
const FULL_MNM = 100;           // the bar's full length

/** One moment between two poses. */
const at = (way: Way, t: number): { row: Row; travel: number } => {
  const n = way.rows.length;
  const x = (t / TURN_S) * n;
  const i = Math.floor(x);
  const f = x - i;
  const a = way.rows[i % n];
  const b = way.rows[(i + 1) % n];
  const mix = (p: number, q: number) => p + (q - p) * f;
  const each = (p: Record<string, number>, q: Record<string, number>) => Object.fromEntries(Object.keys(p).map((k) => [k, mix(p[k], q[k])]));
  const perTurn = way.rows.reduce((s, r) => s + r.forward, 0);
  const done = way.rows.slice(0, i % n).reduce((s, r) => s + r.forward, 0);
  return {
    row: {
      slope: mix(a.slope, b.slope),
      forward: a.forward,
      legs: Object.fromEntries(Object.keys(a.legs).map((k) => [k, a.legs[k].map((v, j) => mix(v, b.legs[k][j]))])),
      load: each(a.load, b.load),
      loss: each(a.loss, b.loss),
    },
    travel: (Math.floor(i / n) * perTurn + done + a.forward * f) * PER_ROW_MM,
  };
};

const NAMES = "OABCDEFG";

const Leg: React.FC<{ p: number[]; near: boolean }> = ({ p, near }) => {
  const j = (n: string) => { const i = NAMES.indexOf(n) * 2; return `${p[i]},${-p[i + 1]}`; };
  const line = (...n: string[]) => <polyline points={n.map(j).join(" ")} fill="none" />;
  const colour = near ? C.orange : "#F0C3A4";
  return (
    <g stroke={colour} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round">
      {line("A", "C")}{line("A", "E")}{line("B", "E")}{line("D", "F")}
      <polygon points={["B", "C", "D"].map(j).join(" ")} fill={colour} fillOpacity={0.35} />
      <polygon points={["E", "F", "G"].map(j).join(" ")} fill={colour} fillOpacity={0.35} />
      <g stroke={near ? C.black : "#8C877F"}>{line("O", "A")}</g>
      {["C", "D", "E", "F"].map((n) => <circle key={n} cx={j(n).split(",")[0]} cy={j(n).split(",")[1]} r={2.2} fill={C.paper} stroke="none" />)}
    </g>
  );
};

/** The hull's outline, a sketch of hardware/cad/hull: keel, two white masses, spine and head. */
const Hull: React.FC<{ axle: number }> = ({ axle }) => {
  const shape = (pts: [number, number][], fill: string) => <polygon points={pts.map(([x, z]) => `${x},${-(axle + z)}`).join(" ")} fill={fill} stroke={C.slate} strokeWidth={1} strokeLinejoin="round" />;
  return (
    <g>
      {shape([[-88, 16], [88, 16], [94, 8], [90, -16], [80, -24], [-80, -24], [-90, -16], [-94, 8]], "#2A2C30")}
      {shape([[-30, 22], [30, 22], [30, 32], [-30, 32]], "#3B3D42")}
      {shape([[22, 16], [90, 16], [96, 24], [80, 40], [34, 44], [22, 34]], C.white)}
      {shape([[-22, 16], [-90, 16], [-97, 26], [-88, 42], [-34, 44], [-22, 34]], C.white)}
      {shape([[96, 4], [122, 4], [126, 12], [122, 27], [98, 27]], C.white)}
      {shape([[116, 11], [123, 11], [122, 21], [116, 21]], C.iceblue)}
    </g>
  );
};

/** One robot from its left side, on a floor that runs under it. */
const Walker: React.FC<{ way: Way; teeth: number; t: number }> = ({ way, teeth, t }) => {
  const { row, travel } = at(way, t);
  const tilt = (Math.atan(row.slope) * 180) / Math.PI;
  const turned = (t / TURN_S) * 360;
  const feet = Object.entries(row.legs).map(([name, p]) => ({ name, x: p[14], z: p[15], loss: row.loss[name] }));
  const floor = 9;                                     // the sole is 9 mm under the foot pivot
  const axle = (row.legs.FL[1] + row.legs.FR[1]) / 2;  // height of the axles, in the robot's own frame
  return (
    <svg viewBox="-150 -152 300 176" width={300 * SCALE} height={176 * SCALE} style={{ overflow: "hidden" }}>
      <g transform={`rotate(${tilt})`}>
        {(["FR", "RR"] as const).map((n) => <Leg key={n} p={row.legs[n]} near={false} />)}
        <Hull axle={axle} />
        {[32, -32].map((x, i) => {
          const dot = ((turned + 90 - (i ? teeth * 36 : 0)) * Math.PI) / 180;
          return (
            <g key={x} transform={`translate(${x} ${-axle})`}>
              <circle r={16.2} fill="#2A2C30" stroke={C.gray} strokeWidth={1} />
              <circle cx={-10 * Math.cos(dot)} cy={-10 * Math.sin(dot)} r={2.6} fill={C.yellow} />
            </g>
          );
        })}
        {(["FL", "RL"] as const).map((n) => <Leg key={n} p={row.legs[n]} near />)}
        {feet.map((f) => (
          <g key={f.name}>
            <rect x={f.x - 13} y={-f.z + 2} width={26} height={7} rx={3} fill={C.black} opacity={f.name.endsWith("L") ? 1 : 0.45} />
            {f.loss > 1 && <rect x={-13 - f.loss * 0.55} y={0} width={26 + f.loss * 1.1} height={4.5} rx={2} fill={C.red} opacity={Math.min(1, 0.35 + f.loss / 40)} transform={`translate(${f.x} ${-f.z + floor}) rotate(${-tilt})`} />}
          </g>
        ))}
        <line x1={-190} x2={190} y1={floor} y2={floor} stroke={C.ink} strokeWidth={1.2} transform={`rotate(${-tilt})`} />
      </g>
      <g stroke={C.gray} strokeWidth={1.2}>
        {Array.from({ length: 14 }, (_, i) => { const x = -170 + (((i * 25 - travel) % 350) + 350) % 350; return <line key={i} x1={x} x2={x - 6} y1={floor + 3} y2={floor + 10} />; })}
      </g>
    </svg>
  );
};

const Panel: React.FC<{ way: Way; teeth: number; title: string; t: number; from: number; dur: number; good: boolean }> = ({ way, teeth, title, t, from, dur, good }) => {
  const now = Object.values(at(way, t).row.loss).reduce((a, b) => a + b, 0);
  const colour = good ? C.green : C.red;
  return (
    <div style={{ width: 844, ...rise(t, from, dur + 1) }}>
      <div style={{ background: C.white, borderRadius: 26, padding: "26px 10px 0", boxShadow: "0 6px 20px rgba(0,0,0,0.10)" }}>
        <div style={{ fontSize: 42, fontWeight: 700, padding: "0 26px" }}>{title}</div>
        <Walker way={way} teeth={teeth} t={t} />
      </div>
      <div style={{ display: "flex", alignItems: "baseline", gap: 18, marginTop: 24 }}>
        <span style={{ fontSize: 88, fontWeight: 900, color: colour, lineHeight: 1 }}>{Math.round(way.mean_mnm)}</span>
        <span style={{ fontSize: 36, fontWeight: 600 }}>mN·m lost to sliding feet</span>
      </div>
      <div style={{ height: 16, borderRadius: 8, background: "#DDD9D0", marginTop: 14, overflow: "hidden" }}>
        <div style={{ height: "100%", width: `${Math.min(100, (now / FULL_MNM) * 100)}%`, background: colour, borderRadius: 8 }} />
      </div>
    </div>
  );
};

const Tag: React.FC<{ text: string; warn?: boolean }> = ({ text, warn = false }) => (
  <span style={{ border: `3px ${warn ? "dashed" : "solid"} ${warn ? C.orangeInk : C.green}`, color: warn ? C.orangeInk : C.green, borderRadius: 999, padding: "6px 24px", fontSize: 30, fontWeight: 700 }}>{text}</span>
);

export const ToothCard: React.FC<{ card: Card; dur: number }> = ({ card, dur }) => {
  const t = useT();
  return (
    <AbsoluteFill style={{ background: C.mist, fontFamily: FONT, color: C.ink }}>
      <div style={{ position: "absolute", left: SAFE.x, right: SAFE.x, top: SAFE.top, display: "flex", justifyContent: "space-between", alignItems: "center", ...rise(t, 0.1, dur + 1) }}>
        <span style={{ fontSize: 76, fontWeight: 900 }}>{card.title}</span>
        <Tag text="Calculated, not measured" warn />
      </div>
      <div style={{ position: "absolute", left: SAFE.x, right: SAFE.x, top: 206, display: "flex", justifyContent: "space-between" }}>
        <Panel way={WAYS["0"]} teeth={0} title="Front and rear in step" t={t} from={0.4} dur={dur} good={false} />
        <Panel way={WAYS["1"]} teeth={1} title="Rear one tooth behind" t={t} from={1.2} dur={dur} good />
      </div>
    </AbsoluteFill>
  );
};

type Test = { battery_v: number | null; runs: { mm: number; s: number }[]; tilt_deg: number | null; stops: number | null };
const speed = (w: Test): number | null => (w.runs.length ? w.runs.reduce((a, r) => a + r.mm / r.s, 0) / w.runs.length : null);
const mean = (...v: (number | null)[]): number | null => { const k = v.filter((x): x is number => x !== null); return k.length ? k.reduce((a, b) => a + b, 0) / k.length : null; };

export const ToothNumbers: React.FC<{ card: Card; dur: number }> = ({ card, dur }) => {
  const t = useT();
  const { walk, stall } = results as { walk: { date: string | null; floor: string | null; one_tooth_back: Test; in_step: Test; one_tooth_back_again: Test }; stall: { date: string | null; front_g: number | null; rear_g: number | null } };
  const [a, b, c] = [walk.in_step, walk.one_tooth_back, walk.one_tooth_back_again];
  const rows: [what: string, unit: string, digits: number, before: number | null, after: number | null][] = [
    ["Speed", "mm/s", 0, speed(a), mean(speed(b), speed(c))],
    ["Largest tilt", "degrees", 1, a.tilt_deg, mean(b.tilt_deg, c.tilt_deg)],
    ["Times it got stuck", "", 0, a.stops, mean(b.stops, c.stops)],
  ];
  const measured = walk.date !== null && rows.every((r) => r[3] !== null && r[4] !== null);
  const motor = mean(stall.front_g, stall.rear_g);
  const cell = (v: number | null, unit: string, digits: number, colour: string) =>
    v === null ? <span style={{ fontSize: 40, color: C.gray, fontWeight: 600 }}>not measured yet</span>
      : <span style={{ fontSize: 96, fontWeight: 900, color: colour }}>{v.toFixed(digits)} <span style={{ fontSize: 38, fontWeight: 600, color: C.muted }}>{unit}</span></span>;
  return (
    <AbsoluteFill style={{ background: C.mist, fontFamily: FONT, color: C.ink }}>
      <div style={{ position: "absolute", left: SAFE.x, right: SAFE.x, top: SAFE.top, display: "flex", justifyContent: "space-between", alignItems: "center", ...rise(t, 0.1, dur + 1) }}>
        <span style={{ fontSize: 76, fontWeight: 900 }}>{card.title}</span>
        {measured ? <Tag text={`Measured, ${walk.date}`} /> : <Tag text="Not measured yet: docs/bench" warn />}
      </div>
      <div style={{ position: "absolute", left: SAFE.x, right: SAFE.x, top: 226, background: C.white, borderRadius: 26, padding: "18px 54px", boxShadow: "0 6px 20px rgba(0,0,0,0.10)" }}>
        <div style={{ display: "grid", gridTemplateColumns: "1.1fr 1fr 1fr", fontSize: 38, fontWeight: 700, padding: "18px 0", color: C.muted }}>
          <span /><span>In step</span><span>One tooth back</span>
        </div>
        {rows.map(([what, unit, digits, before, after], i) => (
          <div key={what} style={{ display: "grid", gridTemplateColumns: "1.1fr 1fr 1fr", alignItems: "center", height: 156, borderTop: `2px solid ${C.mist}`, opacity: easeOut(seg(t, 0.6 + i * 0.5, 1.1 + i * 0.5)) }}>
            <span style={{ fontSize: 48, fontWeight: 700 }}>{what}</span>
            {cell(before, unit, digits, C.ink)}
            {cell(after, unit, digits, C.orangeInk)}
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", left: SAFE.x, bottom: SAFE.bottom, fontSize: 36, fontWeight: 600, color: C.muted, ...rise(t, 2.4, dur + 1) }}>
        {measured && `Same robot, same battery${walk.floor ? `, ${walk.floor}` : ""}. `}
        {motor === null ? "Motors: not measured yet" : `My motors push ${Math.round(motor)} g on a 50 mm lever`}
      </div>
    </AbsoluteFill>
  );
};
