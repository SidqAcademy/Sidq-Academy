import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Stick } from "./Character";
import { Bubble, Bulb, Sparks, VideoCard } from "./Scenes2";

// Video 3 tepadagi sahnalar (1080x960). Qizil kalit so'z yorlig'i YO'Q — faqat harakat.
export type Scene3Id =
  | "ads" | "result" | "trust" | "personal" | "expert" | "meet" | "buy" | "daily" | "strong" | "follow";

const RED = "#E0182D";
const GREEN = "#22c55e";
const GROUND = 860;
const W = 1080;
const H = 960;
const FONT = "Montserrat, sans-serif";
const GREY = { color: "#d9d9e0", accent: "#555" };

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// Nishon (target)
const Target: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[110, 80, 50, 22].map((r, i) => (
      <circle key={r} r={r} fill={i % 2 ? "#fff" : RED} stroke="#fff" strokeWidth={6} />
    ))}
  </g>
);

const Building: React.FC<{ x: number; y: number; crossed: number }> = ({ x, y, crossed }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-110} y={-330} width={220} height={330} fill="#1d1d22" stroke="#fff" strokeWidth={7} />
    {[0, 1, 2, 3].map((r) => [0, 1, 2].map((c) => <rect key={`${r}${c}`} x={-80 + c * 60} y={-300 + r * 70} width={38} height={44} rx={4} fill="#3a3a44" />))}
    <text x={0} y={-350} fontSize={34} fontWeight={800} fill="#fff" textAnchor="middle" fontFamily={FONT}>KOMPANIYA</text>
    {crossed > 0 ? (
      <g stroke={RED} strokeWidth={22} strokeLinecap="round">
        <line x1={-130} y1={-300} x2={-130 + 260 * Math.min(1, crossed * 2)} y2={-300 + 280 * Math.min(1, crossed * 2)} />
        {crossed > 0.5 ? <line x1={130} y1={-300} x2={130 - 260 * (crossed * 2 - 1)} y2={-300 + 280 * (crossed * 2 - 1)} /> : null}
      </g>
    ) : null}
  </g>
);

const Heart: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M0 18 C -40 -12 -28 -46 0 -28 C 28 -46 40 -12 0 18 Z" fill={RED} stroke="#fff" strokeWidth={4} />
);

const Thought: React.FC<{ x: number; y: number; s: number; children: React.ReactNode; w?: number; h?: number }> = ({ x, y, s, children, w = 300, h = 170 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <circle cx={-w / 2 + 30} cy={h / 2 + 40} r={12} fill="#fff" />
    <circle cx={-w / 2 + 55} cy={h / 2 + 12} r={18} fill="#fff" />
    <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={h / 2} fill="#fff" />
    {children}
  </g>
);

const Folder: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -60 -40 h 45 l 12 14 h 63 v 70 h -120 Z" fill="#FFD43B" stroke="#fff" strokeWidth={5} />
    <line x1={-40} y1={0} x2={40} y2={0} stroke="#9a7b10" strokeWidth={6} />
    <line x1={-40} y1={18} x2={20} y2={18} stroke="#9a7b10" strokeWidth={6} />
  </g>
);

const Medal: React.FC<{ x: number; y: number; s: number; rot: number }> = ({ x, y, s, rot }) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${rot})`}>
    <polygon points="-30,-90 -8,-30 -42,-30" fill={RED} />
    <polygon points="30,-90 8,-30 42,-30" fill={RED} />
    <circle r={62} fill="#FFD43B" stroke="#fff" strokeWidth={8} />
    <polygon points="0,-36 10,-11 37,-11 15,5 23,31 0,15 -23,31 -15,5 -37,-11 -10,-11" fill="#fff" />
  </g>
);

const Coin: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <circle r={34} fill="#FFD43B" stroke="#fff" strokeWidth={5} />
    <text y={14} fontSize={40} fontWeight={800} textAnchor="middle" fill="#9a7b10" fontFamily={FONT}>$</text>
  </g>
);

export const Scene3: React.FC<{ id: Scene3Id; dur: number }> = ({ id, dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const len = Math.round(dur * fps);
  const sp = (delay: number, damping = 11) => spring({ frame: frame - delay, fps, config: { damping, stiffness: 170 }, durationInFrames: 14 });
  const walk = frame / 3.2;
  let svg: React.ReactNode = null;

  switch (id) {
    case "ads": {
      // Rahbar: "target + videolar bo'lsa bas" — nishon va video kartalari chiqadi
      const t = sp(4);
      const arrow = interpolate(frame, [18, 30], [0, 1], clamp);
      svg = (
        <>
          <Stick x={220} y={GROUND} scale={1.45} arms="point" legs="stand" mood="smile" label="RAHBAR" />
          <Target x={560} y={360} s={t} />
          {arrow > 0 ? (
            <g transform={`translate(${interpolate(arrow, [0, 1], [1000, 600])} ${interpolate(arrow, [0, 1], [200, 330])}) rotate(-17)`}>
              <line x1={0} y1={0} x2={170} y2={0} stroke="#fff" strokeWidth={10} strokeLinecap="round" />
              <polygon points="-6,0 24,-16 24,16" fill="#fff" />
            </g>
          ) : null}
          {[0, 1, 2].map((i) => (
            <VideoCard key={i} x={760 + i * 120} y={640} s={sp(40 + i * 8) * 0.62} tick={false} n={i + 1} />
          ))}
        </>
      );
      break;
    }
    case "result": {
      // "Natija yetadi deb o'ylaydi" — o'tirib orzu qiladi, fikrida grafik o'sadi
      const s = sp(2);
      const g = interpolate(frame, [8, len - 8], [0, 1], clamp);
      svg = (
        <>
          <Stick x={300} y={GROUND} scale={1.45} arms="think" legs="sit" mood="smile" label="RAHBAR" />
          <Thought x={640} y={330} s={s} w={380} h={240}>
            {[0, 1, 2, 3].map((i) => {
              const hgt = 30 + i * 35 * g;
              return <rect key={i} x={-120 + i * 62} y={80 - hgt} width={42} height={hgt} rx={6} fill={i === 3 ? GREEN : "#555"} />;
            })}
            <polyline points={`-110,60 -45,${40 - 30 * g} 20,${30 - 60 * g} 90,${10 - 95 * g}`} fill="none" stroke={GREEN} strokeWidth={8} strokeLinecap="round" />
          </Thought>
        </>
      );
      break;
    }
    case "trust": {
      // Odamlar kompaniya binosiga emas — odamchaga (sizga) ishonadi
      const crossed = interpolate(frame, [10, 34], [0, 1], clamp);
      const turn = frame > 40;
      const xs = [520, 640, 760];
      svg = (
        <>
          <Building x={900} y={GROUND} crossed={crossed} />
          <Stick x={180} y={GROUND} scale={1.45} arms={turn ? "up" : "hang"} legs="stand" mood="smile" label="SIZ" />
          {xs.map((cx, i) => (
            <Stick key={i} x={cx - (turn ? 60 : 0)} y={GROUND} scale={0.8} arms="hang" legs="stand" mood="smile" flip={turn} {...GREY} />
          ))}
          {turn
            ? xs.map((cx, i) => {
                const f = interpolate(frame, [44 + i * 6, 66 + i * 6], [0, 1], clamp);
                return <Heart key={`h${i}`} x={interpolate(f, [0, 1], [cx - 60, 320 + i * 70])} y={interpolate(f, [0, 1], [560, 300 - (i % 2) * 50]) - Math.sin(f * Math.PI) * 120} s={1.3 * (f > 0 ? 1 : 0)} />;
              })
            : null}
        </>
      );
      break;
    }
    case "personal": {
      // Shaxsiyat yoritiladi: projektor nuri, odamcha qo'l silkitadi, mijozlarda "yaxshi odam" fikri
      const light = interpolate(frame, [0, 10], [0, 1], clamp);
      const wave = Math.floor(frame / 8) % 2 === 0;
      const xs = [700, 850, 1000];
      svg = (
        <>
          <polygon points={`300,40 ${300 - 200 * light},${GROUND} ${300 + 200 * light},${GROUND}`} fill="rgba(255,236,150,0.18)" />
          <circle cx={300} cy={40} r={26} fill="#FFD43B" opacity={light} />
          <Stick x={300} y={GROUND} scale={1.45} arms={wave ? "up" : "swing"} legs="stand" mood="smile" />
          {xs.map((cx, i) => (
            <React.Fragment key={i}>
              <Stick x={cx} y={GROUND} scale={0.78} arms="hang" legs="stand" mood="smile" flip {...GREY} />
              <Bubble x={cx} y={560} text="👍" s={sp(30 + i * 10, 9) * 0.85} fill="#fff" />
            </React.Fragment>
          ))}
          <Thought x={850} y={270} s={sp(70)} w={330} h={120}>
            <text y={16} fontSize={44} fontWeight={800} textAnchor="middle" fill="#111" fontFamily={FONT}>yaxshi odam</text>
          </Thought>
        </>
      );
      break;
    }
    case "expert": {
      // Ekspertlik: medal taqiladi, mijoz papkasini (ishini) topshiradi
      const m = sp(4, 8);
      const give = interpolate(frame, [len * 0.35, len * 0.75], [0, 1], clamp);
      const done = give >= 1;
      svg = (
        <>
          <Stick x={280} y={GROUND} scale={1.45} arms={done ? "up" : "point"} legs="stand" mood="smile" label="EKSPERT" />
          <Medal x={500} y={300} s={m * 0.9} rot={Math.sin(frame / 7) * 8} />
          <Stick x={interpolate(give, [0, 1], [880, 620])} y={GROUND} scale={0.85} arms="hang" legs={give > 0 && !done ? "walk" : "stand"} phase={walk} mood="smile" flip {...GREY} />
          <Folder x={interpolate(give, [0, 1], [820, 400])} y={interpolate(give, [0, 1], [600, 560]) - Math.sin(give * Math.PI) * 80} />
          {done ? (
            <g transform={`translate(400 440) scale(${sp(Math.round(len * 0.75), 9)})`}>
              <circle r={40} fill={GREEN} />
              <path d="M -17 0 l 12 13 l 22 -25" stroke="#fff" strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
            </g>
          ) : null}
        </>
      );
      break;
    }
    case "meet": {
      // Birinchi ko'rgan odam keladi, salomlashadi, keyin "kim ekan" — lupa bilan biladi
      const x = interpolate(frame, [0, 26], [1080, 680], clamp);
      const shake = frame > 26 && frame < 52;
      const know = frame > 52;
      svg = (
        <>
          <Stick x={380} y={GROUND} scale={1.4} arms={shake ? "point" : "swing"} legs="stand" mood="smile" label="SIZ" />
          <Stick x={x} y={GROUND} scale={1.1} arms={know ? "magnify" : shake ? "point" : "hang"} legs={frame < 26 ? "walk" : "stand"} phase={walk} mood={know ? "o" : "smile"} flip {...GREY} />
          {shake ? <Bubble x={470} y={430} text="👋" s={sp(26, 9)} /> : null}
          {know ? (
            <g transform={`translate(780 330) scale(${sp(54)})`}>
              <rect x={-150} y={-90} width={300} height={180} rx={20} fill="#fff" />
              <circle cx={-85} cy={-10} r={42} fill="#d9d9e0" />
              <circle cx={-85} cy={-22} r={16} fill="#888" />
              <rect x={-75 - 30} y={6} width={40} height={20} rx={10} fill="#888" />
              {[0, 1, 2].map((i) => <rect key={i} x={-20} y={-40 + i * 34} width={140 - i * 25} height={16} rx={8} fill={i === 0 ? RED : "#bbb"} />)}
            </g>
          ) : null}
        </>
      );
      break;
    }
    case "buy": {
      // Xizmatga qiziqadi -> sotib oladi: tangalar uchib keladi, "SOTILDI ✓"
      const curious = frame < len * 0.45;
      const bought = frame > len * 0.6;
      svg = (
        <>
          <Stick x={300} y={GROUND} scale={1.4} arms={bought ? "up" : "point"} legs="stand" mood="smile" />
          <g transform={`translate(540 400) scale(${sp(2)})`}>
            <rect x={-110} y={-120} width={220} height={200} rx={20} fill="#1d1d22" stroke="#fff" strokeWidth={7} />
            <text y={-40} fontSize={36} fontWeight={800} fill="#fff" textAnchor="middle" fontFamily={FONT}>XIZMAT</text>
            <rect x={-80} y={0} width={160} height={50} rx={25} fill={bought ? GREEN : RED} />
            <text y={36} fontSize={30} fontWeight={800} fill="#fff" textAnchor="middle" fontFamily={FONT}>{bought ? "SOTILDI ✓" : "SOTIB OLISH"}</text>
          </g>
          <Stick x={820} y={GROUND} scale={0.95} arms={curious ? "think" : "point"} legs="stand" mood={curious ? "o" : "smile"} flip {...GREY} />
          {curious ? <Bulb x={820} y={540} on={Math.floor(frame / 6) % 2 === 0} scale={0.6} /> : null}
          {bought
            ? [0, 1, 2, 3].map((i) => {
                const f = interpolate(frame, [len * 0.6 + i * 5, len * 0.6 + i * 5 + 18], [0, 1], clamp);
                return <Coin key={i} x={interpolate(f, [0, 1], [820, 320])} y={interpolate(f, [0, 1], [600, 520]) - Math.sin(f * Math.PI) * 180} s={f > 0 && f < 1 ? 1 : 0} />;
              })
            : null}
          {bought ? <Sparks frame={frame} cx={300} cy={560} /> : null}
        </>
      );
      break;
    }
    case "daily": {
      // Har kuni bitta video: kalendar varaqlari almashadi, har kunga bitta video tushadi
      const dayLen = Math.max(18, Math.floor(len / 5));
      const day = Math.min(4, Math.floor(frame / dayLen));
      const days = ["DU", "SE", "CHO", "PA", "JU"];
      const flip = interpolate(frame % dayLen, [0, 6], [0, 1], clamp);
      svg = (
        <>
          <Stick x={210} y={GROUND} scale={1.35} arms="camera" legs="stand" mood="smile" />
          <g transform="translate(540 300)">
            <rect x={-95} y={-110} width={190} height={200} rx={18} fill="#fff" />
            <rect x={-95} y={-110} width={190} height={60} rx={18} fill={RED} />
            <rect x={-95} y={-70} width={190} height={20} fill={RED} />
            <g transform={`scale(1 ${flip})`}>
              <text y={50} fontSize={80} fontWeight={800} fill="#111" textAnchor="middle" fontFamily={FONT}>{day + 1}</text>
            </g>
            <text y={-66} fontSize={34} fontWeight={800} fill="#fff" textAnchor="middle" fontFamily={FONT}>{days[day]}</text>
          </g>
          {Array.from({ length: day + 1 }).map((_, i) => (
            <VideoCard key={i} x={420 + i * 130} y={640} s={spring({ frame: frame - i * dayLen - 4, fps, config: { damping: 10 }, durationInFrames: 12 }) * 0.55} tick n={i + 1} />
          ))}
          <rect x={0} y={0} width={W} height={H} fill="#fff" opacity={(frame % dayLen) < 3 ? 0.3 : 0} />
        </>
      );
      break;
    }
    case "strong": {
      // Ishonch mustahkamlanadi: shkala to'ladi, qalqon paydo bo'ladi
      const fill = interpolate(frame, [6, len * 0.75], [0.1, 1], clamp);
      const full = fill >= 1;
      svg = (
        <>
          <Stick x={260} y={GROUND} scale={1.45} arms={full ? "up" : "point"} legs={full ? "tuck" : "stand"} mood="smile" />
          <g transform="translate(560 220)">
            <text x={210} y={-20} fontSize={40} fontWeight={800} fill="#fff" textAnchor="middle" fontFamily={FONT}>ISHONCH</text>
            <rect x={0} y={0} width={420} height={70} rx={35} fill="none" stroke="#fff" strokeWidth={7} />
            <rect x={10} y={10} width={400 * fill} height={50} rx={25} fill={fill > 0.6 ? GREEN : "#FFD43B"} />
            <text x={210} y={50} fontSize={34} fontWeight={800} fill="#111" textAnchor="middle" fontFamily={FONT}>{Math.round(fill * 100)}%</text>
          </g>
          <g transform={`translate(770 560) scale(${0.35 + 0.65 * fill + (full ? 0.08 * Math.sin(frame / 4) : 0)})`} opacity={0.4 + 0.6 * fill}>
            <path d="M 0 -130 L 110 -90 L 100 30 Q 80 110 0 140 Q -80 110 -100 30 L -110 -90 Z" fill={RED} stroke="#fff" strokeWidth={8} />
            <path d="M -40 0 l 28 30 l 55 -62" opacity={full ? 1 : 0} stroke="#fff" strokeWidth={16} fill="none" strokeLinecap="round" strokeLinejoin="round" />
          </g>
        </>
      );
      break;
    }
    case "follow": {
      // Telefon: profil va "Obuna bo'lish" tugmasi — odamcha bosadi, "✓ Obunasiz"
      const pressed = frame > len * 0.55;
      const press = interpolate(frame, [len * 0.45, len * 0.55], [0, 1], clamp);
      const ph = sp(2);
      svg = (
        <>
          <g transform={`translate(640 470) scale(${ph}) rotate(${Math.sin(frame / 12) * 2})`}>
            <rect x={-170} y={-370} width={340} height={700} rx={40} fill="#1d1d22" stroke="#fff" strokeWidth={8} />
            <circle cx={0} cy={-230} r={70} fill="#d9d9e0" />
            <circle cx={0} cy={-250} r={26} fill="#888" />
            <rect x={-38} y={-215} width={76} height={36} rx={18} fill="#888" />
            {[0, 1, 2].map((i) => <rect key={i} x={-120 + i * 85} y={-130} width={70} height={16} rx={8} fill="#666" />)}
            <rect x={-130} y={-80} width={260} height={74} rx={18} fill={pressed ? "#444" : RED} transform={`scale(${1 - 0.08 * Math.sin(press * Math.PI)})`} />
            <text y={-31} fontSize={34} fontWeight={800} fill="#fff" textAnchor="middle" fontFamily={FONT}>{pressed ? "✓ Obunasiz" : "+ Obuna boʻlish"}</text>
            {[0, 1, 2, 3, 4, 5].map((i) => (
              <rect key={i} x={-130 + (i % 3) * 90} y={30 + Math.floor(i / 3) * 140} width={80} height={130} rx={8} fill={i % 2 ? "#33333b" : "#2a2a31"} />
            ))}
          </g>
          <Stick x={220} y={GROUND} scale={1.4} arms={pressed ? "up" : "point"} legs={pressed ? "tuck" : "stand"} mood="smile" />
          {pressed ? <Sparks frame={frame} cx={640} cy={430} /> : null}
          {pressed ? [0, 1, 2].map((i) => <Heart key={i} x={900 + i * 40} y={300 - ((frame - len * 0.55) * (3 + i)) % 260} s={0.9} />) : null}
        </>
      );
      break;
    }
  }

  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", left: 0, top: 0 }}>
      <line x1={40} y1={GROUND + 6} x2={W - 40} y2={GROUND + 6} stroke="rgba(255,255,255,0.25)" strokeWidth={4} strokeLinecap="round" />
      {svg}
    </svg>
  );
};
