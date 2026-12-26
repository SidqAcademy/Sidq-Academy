import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Stick } from "./Character";
import { fontFamily } from "./font";

// Video 2 uchun tepadagi sahnalar (1080x960). Odamcha gapga mos harakat qiladi.
export type SceneId =
  | "go" | "shoot" | "confused" | "drain" | "idea" | "time"
  | "clients" | "listen" | "analyze" | "film" | "ready" | "focus" | "solution";

const RED = "#E0182D";
const GROUND = 860;
const W = 1080;
const H = 960;

const Keyword: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 13, stiffness: 160 }, durationInFrames: 12 });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 60, textAlign: "center", opacity: s, transform: `translateY(${(1 - s) * -30}px) scale(${0.8 + 0.2 * s})` }}>
      <span style={{ fontFamily, fontWeight: 800, fontSize: 60, color: "#fff", background: RED, padding: "8px 26px", borderRadius: 12, letterSpacing: -1 }}>{text}</span>
    </div>
  );
};

// Kichik yordamchi shakllar
export const Q: React.FC<{ x: number; y: number; delay: number; frame: number; fps: number; size?: number }> = ({ x, y, delay, frame, fps, size = 70 }) => {
  const s = spring({ frame: frame - delay, fps, config: { damping: 9, stiffness: 180 }, durationInFrames: 12 });
  return (
    <text x={x} y={y + Math.sin((frame + delay) / 6) * 6} fontSize={size} fontWeight={800} fill="#fff" textAnchor="middle" fontFamily="Montserrat, sans-serif" transform={`translate(${x} ${y}) scale(${s}) translate(${-x} ${-y})`}>
      ?
    </text>
  );
};

export const Bulb: React.FC<{ x: number; y: number; on: boolean; scale?: number }> = ({ x, y, on, scale = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`}>
    {on ? <circle cx={0} cy={0} r={70} fill="rgba(255,214,60,0.25)" /> : null}
    <circle cx={0} cy={0} r={38} fill={on ? "#FFD43B" : "#555"} stroke="#fff" strokeWidth={6} />
    <rect x={-18} y={34} width={36} height={26} rx={5} fill="#bbb" stroke="#fff" strokeWidth={5} />
    {on ? [0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
      <line key={a} x1={Math.cos((a * Math.PI) / 180) * 52} y1={Math.sin((a * Math.PI) / 180) * 52} x2={Math.cos((a * Math.PI) / 180) * 72} y2={Math.sin((a * Math.PI) / 180) * 72} stroke="#FFD43B" strokeWidth={7} strokeLinecap="round" />
    )) : null}
  </g>
);

export const Bubble: React.FC<{ x: number; y: number; text: string; s: number; fill?: string; color?: string }> = ({ x, y, text, s, fill = "#fff", color = "#111" }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-60} y={-46} width={120} height={80} rx={24} fill={fill} />
    <polygon points="-12,32 12,32 -4,54" fill={fill} />
    <text x={0} y={12} fontSize={48} fontWeight={800} textAnchor="middle" fill={color} fontFamily="Montserrat, sans-serif">{text}</text>
  </g>
);

export const Flash: React.FC<{ frame: number; every: number }> = ({ frame, every }) => {
  const k = frame % every;
  const o = k < 4 ? 1 - k / 4 : 0;
  return <rect x={0} y={0} width={W} height={H} fill="#fff" opacity={o * 0.55} />;
};

export const Sparks: React.FC<{ frame: number; cx: number; cy: number }> = ({ frame, cx, cy }) => (
  <>
    {Array.from({ length: 8 }).map((_, i) => {
      const a = (i / 8) * Math.PI * 2 + frame / 15;
      const r = 150 + Math.sin(frame / 4 + i) * 25;
      return <rect key={i} x={cx + Math.cos(a) * r - 9} y={cy + Math.sin(a) * r - 9} width={18} height={18} fill={i % 2 ? RED : "#fff"} transform={`rotate(${frame * 4} ${cx + Math.cos(a) * r} ${cy + Math.sin(a) * r})`} />;
    })}
  </>
);

export const VideoCard: React.FC<{ x: number; y: number; s: number; tick: boolean; n: number }> = ({ x, y, s, tick, n }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-70} y={-110} width={140} height={220} rx={18} fill="#1d1d22" stroke="#fff" strokeWidth={6} />
    <polygon points="-18,-28 -18,28 30,0" fill={RED} />
    <text x={0} y={85} fontSize={34} fontWeight={800} textAnchor="middle" fill="#fff" fontFamily="Montserrat, sans-serif">#{n}</text>
    {tick ? (
      <g transform="translate(52 -100)">
        <circle r={28} fill="#22c55e" />
        <path d="M -12 0 l 9 10 l 16 -18" stroke="#fff" strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      </g>
    ) : null}
  </g>
);

export const Scene2: React.FC<{ id: SceneId; dur: number }> = ({ id, dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const len = Math.round(dur * fps);
  const p = (a: number, b: number) => interpolate(frame, [0, len], [a, b], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const walk = frame / 3.2;

  let svg: React.ReactNode = null;
  let keyword = "";

  switch (id) {
    case "go": {
      // Shijoat bilan kamera ko'tarib yurib keladi
      keyword = "Video olaman!";
      const x = p(-120, 460);
      svg = (
        <>
          <Sparks frame={frame} cx={x + 40} cy={GROUND - 240} />
          <Stick x={x} y={GROUND} scale={1.5} arms="camera" legs="walk" phase={walk} mood="smile" lean={6} />
        </>
      );
      break;
    }
    case "shoot": {
      // Kamerani u yoqdan bu yoqqa ko'tarib yuradi, flash
      keyword = "Kamera qoК»lda";
      const x = 460 + Math.sin(frame / 12) * 200;
      const flip = Math.cos(frame / 12) < 0;
      svg = (
        <>
          <Stick x={x} y={GROUND} scale={1.5} arms="camera" legs="walk" phase={walk} mood="smile" flip={flip} />
          <Flash frame={frame} every={14} />
        </>
      );
      break;
    }
    case "confused": {
      keyword = "Nima gapiraman?";
      svg = (
        <>
          <Stick x={540} y={GROUND} scale={1.5} arms="think" legs="stand" mood="o" lean={Math.sin(frame / 8) * 4} />
          <Q x={420} y={330} delay={2} frame={frame} fps={fps} />
          <Q x={560} y={270} delay={8} frame={frame} fps={fps} size={90} />
          <Q x={690} y={340} delay={14} frame={frame} fps={fps} />
        </>
      );
      break;
    }
    case "drain": {
      keyword = "Shijoat toК»xtaydi";
      const level = p(1, 0.05);
      const sitT = interpolate(frame, [len * 0.3, len * 0.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      svg = (
        <>
          <Stick x={440} y={GROUND} scale={1.5} arms="hang" legs={sitT > 0.5 ? "sit" : "stand"} mood="sad" lean={sitT * 25} />
          <g transform="translate(720 420)">
            <rect x={0} y={0} width={190} height={100} rx={14} fill="none" stroke="#fff" strokeWidth={8} />
            <rect x={190} y={30} width={18} height={40} rx={4} fill="#fff" />
            <rect x={12} y={12} width={166 * level} height={76} rx={8} fill={level > 0.4 ? "#22c55e" : RED} />
          </g>
        </>
      );
      break;
    }
    case "idea": {
      keyword = "GК»oya? Mavzu?";
      const look = Math.floor(frame / 15) % 2 === 0;
      const flick = Math.floor(frame / 4) % 3 === 0;
      svg = (
        <>
          <Stick x={540} y={GROUND} scale={1.5} arms="hang" legs="stand" mood="flat" flip={!look} />
          <Bulb x={540} y={260} on={flick && frame < len * 0.6} />
        </>
      );
      break;
    }
    case "time": {
      keyword = "Vaqt yoК»q в†’ 0 video";
      const ang = frame * 18;
      svg = (
        <>
          <Stick x={330} y={GROUND} scale={1.5} arms="hang" legs="sit" mood="sad" lean={18} />
          <g transform="translate(560 360)">
            <circle r={90} fill="#1d1d22" stroke="#fff" strokeWidth={8} />
            <line x1={0} y1={0} x2={Math.sin((ang * Math.PI) / 180) * 70} y2={-Math.cos((ang * Math.PI) / 180) * 70} stroke={RED} strokeWidth={9} strokeLinecap="round" />
            <line x1={0} y1={0} x2={Math.sin((ang * Math.PI) / 2160) * 45} y2={-Math.cos((ang * Math.PI) / 2160) * 45} stroke="#fff" strokeWidth={9} strokeLinecap="round" />
          </g>
          <g transform="translate(800 520)">
            <rect x={-80} y={-150} width={160} height={290} rx={24} fill="#1d1d22" stroke="#fff" strokeWidth={7} />
            <text x={0} y={10} fontSize={90} fontWeight={800} fill={RED} textAnchor="middle" fontFamily="Montserrat, sans-serif">0</text>
            <text x={0} y={70} fontSize={30} fontWeight={700} fill="#fff" textAnchor="middle" fontFamily="Montserrat, sans-serif">video</text>
          </g>
        </>
      );
      break;
    }
    case "clients": {
      // Mijozlar gapiradi, g'oyalar (pufakchalar) odamchaga uchib keladi, lampochka yonadi
      keyword = "Mavzu вЂ” mijozlardan";
      const fly = (i: number) => interpolate(frame, [12 + i * 14, 34 + i * 14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      const clients = [640, 800, 960];
      svg = (
        <>
          <Stick x={250} y={GROUND} scale={1.45} arms="up" legs="stand" mood="smile" />
          {clients.map((cx, i) => (
            <Stick key={i} x={cx} y={GROUND} scale={0.85} arms="hang" legs="stand" mood="smile" flip color="#d9d9e0" accent="#555" />
          ))}
          {clients.map((cx, i) => {
            const f = fly(i);
            const s = spring({ frame: frame - 4 - i * 14, fps, config: { damping: 10 }, durationInFrames: 10 });
            return <Bubble key={`b${i}`} x={interpolate(f, [0, 1], [cx, 270])} y={interpolate(f, [0, 1], [560, 330]) - Math.sin(f * Math.PI) * 120} text="вЂ¦" s={s * (1 - 0.5 * f)} />;
          })}
          <Bulb x={260} y={250} on={frame > 34 + 2 * 14} scale={0.9} />
        </>
      );
      break;
    }
    case "listen": {
      keyword = "Ular nima soК»raydi?";
      const clients = [620, 790, 960];
      svg = (
        <>
          <Stick x={300} y={GROUND} scale={1.45} arms="listen" legs="stand" mood="o" lean={10} />
          {clients.map((cx, i) => {
            const s = spring({ frame: frame - i * 8, fps, config: { damping: 9 }, durationInFrames: 10 });
            return (
              <React.Fragment key={i}>
                <Stick x={cx} y={GROUND} scale={0.85} arms={i === 1 ? "point" : "hang"} legs="stand" mood="o" flip color="#d9d9e0" accent="#555" />
                <Bubble x={cx} y={540 - (i % 2) * 40} text="?" s={s} fill={RED} color="#fff" />
              </React.Fragment>
            );
          })}
        </>
      );
      break;
    }
    case "analyze": {
      keyword = "5 ta mijoz вЂ” analiz";
      const xs = [380, 510, 640, 770, 900];
      const lens = interpolate(frame, [6, len - 4], [0, 4], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      const lx = interpolate(lens, [0, 4], [xs[0], xs[4]]);
      svg = (
        <>
          <Stick x={170} y={GROUND} scale={1.35} arms="point" legs="stand" mood="flat" />
          {xs.map((cx, i) => (
            <Stick key={i} x={cx} y={GROUND} scale={0.75} arms="hang" legs="stand" mood="smile" flip color="#d9d9e0" accent="#555" label={`${i + 1}`} />
          ))}
          <g transform={`translate(${lx} 600)`}>
            <circle r={78} fill="rgba(255,255,255,0.12)" stroke="#fff" strokeWidth={10} />
            <line x1={55} y1={55} x2={110} y2={110} stroke="#fff" strokeWidth={16} strokeLinecap="round" />
          </g>
        </>
      );
      break;
    }
    case "film": {
      // Kamera bilan har bir mijozning oldidan o'tib, har biriga video oladi
      keyword = "Har biriga video";
      const xs = [300, 470, 640, 810, 980];
      const x = p(120, 960);
      const near = xs.findIndex((cx) => Math.abs(cx - 60 - x) < 18);
      svg = (
        <>
          {xs.map((cx, i) => {
            const done = x > cx - 60;
            return <Stick key={i} x={cx} y={GROUND} scale={0.7} arms={done ? "up" : "hang"} legs="stand" mood="smile" flip color="#d9d9e0" accent="#555" label={done ? "вњ“" : `${i + 1}`} />;
          })}
          <Stick x={x} y={GROUND} scale={1.25} arms="camera" legs="walk" phase={walk} mood="smile" />
          {near >= 0 ? <rect x={0} y={0} width={W} height={H} fill="#fff" opacity={0.35} /> : null}
        </>
      );
      break;
    }
    case "ready": {
      keyword = "5 ta video tayyor!";
      const jump = Math.abs(Math.sin(frame / 5)) * 70;
      svg = (
        <>
          {[0, 1, 2, 3, 4].map((i) => {
            const s = spring({ frame: frame - i * 6, fps, config: { damping: 10 }, durationInFrames: 12 });
            return <VideoCard key={i} x={160 + i * 190} y={330} s={s * 0.95} tick={frame > i * 6 + 14} n={i + 1} />;
          })}
          <Stick x={540} y={GROUND - jump} scale={1.2} arms="up" legs="tuck" mood="smile" />
        </>
      );
      break;
    }
    case "focus": {
      keyword = "Eng asosiysi";
      const cross = interpolate(frame, [len * 0.35, len * 0.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      const s = spring({ frame, fps, config: { damping: 12 }, durationInFrames: 14 });
      svg = (
        <>
          <Stick x={260} y={GROUND} scale={1.45} arms="point" legs="stand" mood="flat" />
          <g transform={`translate(700 520) scale(${s})`}>
            <text x={0} y={40} fontSize={170} fontWeight={800} fill="#fff" textAnchor="middle" fontFamily="Montserrat, sans-serif">SIZ</text>
            <line x1={-200} y1={-40 + 0} x2={-200 + 400 * cross} y2={-40 + 80 * cross} stroke={RED} strokeWidth={22} strokeLinecap="round" />
          </g>
          <text x={700} y={720} fontSize={46} fontWeight={700} fill="#fff" opacity={cross} textAnchor="middle" fontFamily="Montserrat, sans-serif">nima qoК»yganingiz emas</text>
        </>
      );
      break;
    }
    case "solution": {
      // Mijozlarda "?" вЂ” kontent (telefon) вЂ” "вњ“" ga aylanadi, odamcha xursand
      keyword = "Muammo в†’ Yechim";
      const solved = frame > len * 0.45;
      const clients = [700, 850, 1000];
      const ph = spring({ frame, fps, config: { damping: 12 }, durationInFrames: 14 });
      svg = (
        <>
          <Stick x={180} y={GROUND} scale={1.3} arms={solved ? "up" : "point"} legs="stand" mood="smile" />
          <Bulb x={180} y={330} on={solved} scale={0.8} />
          <g transform={`translate(440 520) scale(${ph}) rotate(${Math.sin(frame / 10) * 4})`}>
            <rect x={-85} y={-160} width={170} height={310} rx={26} fill="#1d1d22" stroke="#fff" strokeWidth={7} />
            <polygon points="-22,-30 -22,30 32,0" fill={RED} />
            <text x={0} y={100} fontSize={30} fontWeight={800} fill="#fff" textAnchor="middle" fontFamily="Montserrat, sans-serif">kontent</text>
          </g>
          {clients.map((cx, i) => {
            const s = spring({ frame: frame - i * 6, fps, config: { damping: 9 }, durationInFrames: 10 });
            return (
              <React.Fragment key={i}>
                <Stick x={cx} y={GROUND} scale={0.7} arms={solved ? "up" : "hang"} legs="stand" mood={solved ? "smile" : "sad"} flip color="#d9d9e0" accent="#555" />
                <Bubble x={cx} y={600} text={solved ? "вњ“" : "?"} s={s * 0.8} fill={solved ? "#22c55e" : RED} color="#fff" />
              </React.Fragment>
            );
          })}
        </>
      );
      break;
    }
  }

  return (
    <>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", left: 0, top: 0 }}>
        <line x1={40} y1={GROUND + 6} x2={W - 40} y2={GROUND + 6} stroke="rgba(255,255,255,0.25)" strokeWidth={4} strokeLinecap="round" />
        {svg}
      </svg>
      <Keyword text={keyword} />
    </>
  );
};
