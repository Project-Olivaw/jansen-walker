/** The explainer, drawn in code: one leg, then the four-leg gait, then the drive. 22 s. */
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

import { Leg } from "./Linkage";
import { presence, rise, seg, useT } from "../kit/motion";
import { C, FONT, H, SAFE, W } from "../kit/theme";

const Headline: React.FC<{ t: number; from: number; to: number; top: string; bottom: string; accent: string }> = ({ t, from, to, top, bottom, accent }) => (
  <div style={{ position: "absolute", left: SAFE.x, top: 300, width: 800, fontFamily: FONT, color: C.ink }}>
    <div style={{ fontSize: 92, fontWeight: 900, lineHeight: 1.04, ...rise(t, from, to) }}>{top}</div>
    <div style={{ fontSize: 92, fontWeight: 900, lineHeight: 1.04, color: accent, ...rise(t, from + 0.35, to) }}>{bottom}</div>
  </div>
);

const Ground: React.FC<{ y: number; x0: number; x1: number }> = ({ y, x0, x1 }) => (
  <line x1={x0} y1={y} x2={x1} y2={y} stroke={C.gray} strokeWidth={6} strokeLinecap="round" />
);

export const HowItWorks: React.FC = () => {
  const t = useT();
  const turn = t * 200; // degrees: a bit over half a turn per second
  const a = presence(t, 0, 9);
  const b = presence(t, 9, 16);
  const c = presence(t, 16, 22.5);
  const k1 = 5.2;
  const k2 = 3.3;
  return (
    <AbsoluteFill style={{ background: C.mist }}>
      {/* 1: one leg and its foot path */}
      <svg width={W} height={H} style={{ position: "absolute", opacity: a, fontFamily: FONT }}>
        <g transform={`translate(1500 ${420})`}>
          <Ground y={99 * k1} x0={-420} x1={320} />
          <Leg deg={-turn} k={k1} mirror path={seg(t, 1.2, 4.2)} labels />
        </g>
      </svg>
      <Headline t={t} from={0.3} to={9} top="One turn of the crank" bottom="= one step" accent={C.red} />
      {/* 2: four legs, diagonal pairs */}
      <svg width={W} height={H} style={{ position: "absolute", opacity: b }}>
        <g transform={`translate(1330 ${470})`}>
          <Ground y={99 * k2} x0={-560} x1={560} />
          <Leg deg={180 - (turn + 180)} k={k2} mirror opacity={0.28} />
          <g transform={`translate(${-64 * k2} 0)`}><Leg deg={turn + 180} k={k2} opacity={0.28} /></g>
          <rect x={-97 * k2 - 32 * k2} y={-30 * k2} width={194 * k2} height={51 * k2} rx={30} fill={C.gray} stroke={C.ink} strokeWidth={4} transform={`translate(${32 * k2 - 64 * k2 / 2 + 0} 0)`} />
          <g transform={`translate(0 0)`}><Leg deg={180 - turn} k={k2} mirror /></g>
          <g transform={`translate(${-64 * k2} 0)`}><Leg deg={turn} k={k2} /></g>
        </g>
      </svg>
      <Headline t={t} from={9.2} to={16} top="Diagonal legs" bottom="move together" accent={C.blue} />
      {/* 3: the drive */}
      <div style={{ position: "absolute", right: SAFE.x, top: 230, width: 860, height: 600, background: C.paper, borderRadius: 28, border: `4px solid ${C.blue}`, display: "flex", alignItems: "center", justifyContent: "center", opacity: c, transform: `scale(${0.94 + 0.06 * seg(t, 16, 16.6)})` }}>
        <Img src={staticFile("manual/a3.png")} style={{ maxWidth: "92%", maxHeight: "90%" }} />
      </div>
      <Headline t={t} from={16.2} to={22.5} top="2 motors, 2 chains" bottom="no servos" accent={C.orange} />
    </AbsoluteFill>
  );
};
