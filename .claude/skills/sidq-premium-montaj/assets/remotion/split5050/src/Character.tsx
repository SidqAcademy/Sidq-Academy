import React from "react";

// Oddiy chiziqli odamcha (SVG). Koordinatalar: oyoq ostidagi nuqta (0,0), balandligi ~300.
// Burchaklar gradusda: 0 = pastga, 90 = oldinga (o'ngga), 180 = tepaga.
export type Arms = "hang" | "swing" | "camera" | "think" | "listen" | "magnify" | "point" | "up";
export type Legs = "stand" | "walk" | "sit" | "tuck";
export type Mood = "smile" | "sad" | "o" | "flat";

const rad = (d: number) => (d * Math.PI) / 180;
const step = (p: [number, number], ang: number, len: number): [number, number] => [p[0] + Math.sin(rad(ang)) * len, p[1] + Math.cos(rad(ang)) * len];

export const Stick: React.FC<{
  x: number;
  y: number;
  scale?: number;
  arms?: Arms;
  legs?: Legs;
  mood?: Mood;
  phase?: number; // yurish fazasi (radian)
  lean?: number; // tana egilishi (gradus, + oldinga)
  flip?: boolean;
  color?: string;
  accent?: string;
  label?: string;
}> = ({ x, y, scale = 1, arms = "hang", legs = "stand", mood = "smile", phase = 0, lean = 0, flip = false, color = "#fff", accent = "#E0182D", label }) => {
  const s = Math.sin(phase);
  const sit = legs === "sit";
  const hip: [number, number] = [0, sit ? -70 : -110];
  const bob = legs === "walk" ? -Math.abs(Math.cos(phase)) * 8 : 0;
  hip[1] += bob;
  const t = rad(lean);
  const up = (p: [number, number], len: number): [number, number] => [p[0] + Math.sin(t) * len, p[1] - Math.cos(t) * len];
  const neck = up(hip, 116);
  const shoulder = up(hip, 96);
  const head = up(hip, 152);

  // Oyoqlar
  let L: [number, number, number, number];
  if (legs === "walk") L = [28 * s, 28 * s - 18 * Math.max(0, s), -28 * s, -28 * s - 18 * Math.max(0, -s)];
  else if (legs === "sit") L = [85, 5, 95, 0];
  else if (legs === "tuck") L = [40, -30, -20, -60];
  else L = [-13, -8, 13, 8];
  const kneeA = step(hip, L[0], 58);
  const footA = step(kneeA, L[1], 58);
  const kneeB = step(hip, L[2], 58);
  const footB = step(kneeB, L[3], 58);

  // Qo'llar: [orqa yuqori, orqa past, old yuqori, old past]
  const A: Record<Arms, [number, number, number, number]> = {
    hang: [-12, -6, 12, 6],
    swing: [-28 * s, -28 * s + 25, 28 * s, 28 * s + 25],
    camera: [95, 140, 105, 150],
    think: [-15, -5, 150, 222],
    listen: [-15, -5, 125, 205],
    magnify: [-20, -10, 80, 100],
    point: [-15, -8, 90, 90],
    up: [-135, -160, 135, 160],
  };
  const a = A[arms];
  const elbowA = step(shoulder, a[0] + lean, 52);
  const handA = step(elbowA, a[1] + lean, 50);
  const elbowB = step(shoulder, a[2] + lean, 52);
  const handB = step(elbowB, a[3] + lean, 50);

  const line = (p: [number, number], q: [number, number], k: string) => (
    <line key={k} x1={p[0]} y1={p[1]} x2={q[0]} y2={q[1]} stroke={color} strokeWidth={13} strokeLinecap="round" />
  );
  const poly = (pts: [number, number][], k: string) => (
    <polyline key={k} points={pts.map((p) => p.join(",")).join(" ")} fill="none" stroke={color} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" />
  );

  const mouth =
    mood === "smile" ? (
      <path d={`M ${head[0] - 2} ${head[1] + 10} q 12 12 24 0`} stroke="#111" strokeWidth={4} fill="none" strokeLinecap="round" />
    ) : mood === "sad" ? (
      <path d={`M ${head[0] - 2} ${head[1] + 18} q 12 -10 24 0`} stroke="#111" strokeWidth={4} fill="none" strokeLinecap="round" />
    ) : mood === "o" ? (
      <circle cx={head[0] + 10} cy={head[1] + 14} r={6} fill="#111" />
    ) : (
      <line x1={head[0] - 1} y1={head[1] + 14} x2={head[0] + 21} y2={head[1] + 14} stroke="#111" strokeWidth={4} strokeLinecap="round" />
    );

  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -scale : scale} ${scale})`}>
      {poly([footA, kneeA, hip], "la")}
      {poly([footB, kneeB, hip], "lb")}
      {line(hip, neck, "body")}
      {poly([shoulder, elbowA, handA], "aa")}
      {/* qizil sharf — brend aksenti */}
      <line x1={neck[0] - 18} y1={neck[1] + 6} x2={neck[0] + 18} y2={neck[1] + 6} stroke={accent} strokeWidth={12} strokeLinecap="round" />
      <circle cx={head[0]} cy={head[1]} r={34} fill={color} />
      <circle cx={head[0] + 4} cy={head[1] - 6} r={4.5} fill="#111" />
      <circle cx={head[0] + 20} cy={head[1] - 6} r={4.5} fill="#111" />
      {mouth}
      {poly([shoulder, elbowB, handB], "ab")}
      {arms === "camera" ? (
        <g transform={`translate(${handB[0] - 6} ${handB[1] - 30})`}>
          <rect x={0} y={0} width={70} height={48} rx={8} fill="#222" stroke={color} strokeWidth={5} />
          <circle cx={35} cy={24} r={14} fill="#111" stroke={color} strokeWidth={5} />
          <rect x={10} y={-10} width={18} height={10} rx={2} fill={color} />
          <circle cx={58} cy={10} r={4} fill={accent} />
        </g>
      ) : null}
      {arms === "magnify" ? (
        <g transform={`translate(${handB[0]} ${handB[1]})`}>
          <line x1={0} y1={0} x2={22} y2={-22} stroke={color} strokeWidth={10} strokeLinecap="round" />
          <circle cx={46} cy={-46} r={34} fill="rgba(255,255,255,0.15)" stroke={color} strokeWidth={9} />
        </g>
      ) : null}
      {label ? (
        <text x={head[0]} y={head[1] - 50} textAnchor="middle" fontSize={44} fontWeight={800} fill={accent} fontFamily="Montserrat, sans-serif" transform={flip ? `scale(-1 1) translate(${-2 * head[0]} 0)` : undefined}>
          {label}
        </text>
      ) : null}
    </g>
  );
};
