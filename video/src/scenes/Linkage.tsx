/** One leg drawn from the solver: bars, two triangles, pivots, and optionally the foot path. */
import React from "react";

import { BARS, Joints, P, TRIANGLES, footPath, solve } from "../jansen";
import { C } from "../kit/theme";

const PATH = footPath(3);

export const Leg: React.FC<{
  deg: number;
  /** px per mm */
  k: number;
  /** flip left-right (a front leg) */
  mirror?: boolean;
  opacity?: number;
  /** 0..1 of the foot path drawn */
  path?: number;
  labels?: boolean;
}> = ({ deg, k, mirror = false, opacity = 1, path = 0, labels = false }) => {
  const J: Joints = solve(deg);
  const sx = mirror ? -k : k;
  const xy = (p: P): [number, number] => [p[0] * sx, -p[1] * k];
  const n = Math.floor(PATH.length * path);
  const pts = PATH.slice(0, n + 1).map((p) => xy(p).join(",")).join(" ");
  const w = 9 * k;
  return (
    <g opacity={opacity}>
      {path > 0 && (
        <polyline points={path >= 1 ? `${pts} ${xy(PATH[0]).join(",")}` : pts} fill="none" stroke={C.red} strokeWidth={1.2 * k} strokeLinecap="round" strokeDasharray={`${1.5 * k} ${2.5 * k}`} />
      )}
      {TRIANGLES.map((tri, i) => (
        <polygon key={i} points={tri.map((j) => xy(J[j]).join(",")).join(" ")} fill={C.orange} stroke={C.orange} strokeWidth={w} strokeLinejoin="round" />
      ))}
      {BARS.map(([a, b]) => {
        const [x1, y1] = xy(J[a]);
        const [x2, y2] = xy(J[b]);
        return <line key={a + b} x1={x1} y1={y1} x2={x2} y2={y2} stroke={a === "O" ? C.blue : C.slate} strokeWidth={a === "O" ? w * 1.25 : w} strokeLinecap="round" />;
      })}
      {(Object.keys(J) as (keyof Joints)[]).map((j) => {
        const [x, y] = xy(J[j]);
        return <circle key={j} cx={x} cy={y} r={j === "O" || j === "B" ? 3.2 * k : 2.2 * k} fill={j === "O" || j === "B" ? C.yellow : C.paper} stroke={C.ink} strokeWidth={0.6 * k} />;
      })}
      {labels && (
        <>
          <text x={xy(J.O)[0]} y={xy(J.O)[1] - 9 * k} textAnchor="middle" fontSize={7 * k} fontWeight={700} fill={C.blueDark}>crank</text>
          <text x={xy(J.G)[0] + 9 * k} y={xy(J.G)[1] + 2 * k} fontSize={7 * k} fontWeight={700} fill={C.red}>foot</text>
        </>
      )}
    </g>
  );
};
