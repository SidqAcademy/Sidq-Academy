import { loadFont as inter } from "@remotion/google-fonts/Inter";
import { loadFont as bebas } from "@remotion/google-fonts/BebasNeue";
import { loadFont as poppins } from "@remotion/google-fonts/Poppins";
import { loadFont as passion } from "@remotion/google-fonts/PassionOne";
import { AbsoluteFill, Audio, Easing, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import raw from "../montaj.json";

type Scene = { at: number; src?: string; xf?: number };
type Badge = { type: "badge"; icon: string; at: number; to: number; check?: number; go?: number };
type Count = { type: "count"; at: number; to: number; pre?: string; a: number; b?: number; bAt?: number; post?: string; postAt?: number };
type Card = { type: "card"; at: number; to: number; pre?: string; n: number; end: number; post?: string };
type Follow = { type: "follow"; at: number; press: number; to: number; text: string; done: string };
type Layer = Badge | Count | Card | Follow;
type Cfg = {
  seg: number[][]; eyeSrc: number; eyeOut: number; xf: number;
  scenes: Scene[]; hook: { to: number; top: string; bottom: string } | null;
  caps: (string | number)[][]; layers: Layer[]; sounds: (string | number)[][]; gain: number;
  music: { src: string; drop: number; face: number; hook: number; under: number } | null;
};
const C = raw as unknown as Cfg;

const ls = { subsets: ["latin", "latin-ext"] as ("latin" | "latin-ext")[] };
const INTER = inter("normal", { weights: ["500", "600", "700"], ...ls }).fontFamily;
const BEBAS = bebas("normal", { weights: ["400"], ...ls }).fontFamily;
const POPPINS = poppins("normal", { weights: ["600", "700"], ...ls }).fontFamily;
const PASSION = passion("normal", { weights: ["700"], ...ls }).fontFamily;
const WINE = "#8f1f2a";
const DARK = "#3c0916";
const GLOW = "0 0 3px rgba(0,0,0,.7), 0 0 9px rgba(0,0,0,.6), 0 2px 18px rgba(0,0,0,.5), 0 0 40px rgba(0,0,0,.4)";

export const DURATION = C.seg.reduce((s, [a, b]) => s + b - a, 0);
// Asl video soniyasi -> montajdagi kadr
const F = (t: number) => {
  const f = Math.round(t * 30);
  let acc = 0;
  for (const [a, b] of C.seg) {
    if (f < a) return acc;
    if (f < b) return acc + f - a;
    acc += b - a;
  }
  return acc;
};
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const prog = (f: number, from: number, dur: number, easing = Easing.out(Easing.cubic)) => interpolate(f, [from, from + dur], [0, 1], { ...clamp, easing });
const pop = (f: number, from: number) => interpolate(f, [from, from + 5, from + 9], [0.8, 1.06, 1], { ...clamp, easing: Easing.out(Easing.quad) });
const fmt = (n: number) => String(n).replace(/\B(?=(\d{3})+$)/g, " ");

// Yuz doim bir xil kattalikda; kadr chetida bo'shliq qolmaydigan eng kichik masshtab
const Z = Math.max(1, (1920 - C.eyeOut) / (1920 - C.eyeSrc), C.eyeOut / C.eyeSrc) + 0.005;
const SceneView: React.FC<{ s: Scene; start: number }> = ({ s, start }) => {
  if (s.src) {
    return <OffthreadVideo muted src={staticFile(`video/${s.src}.mp4`)} style={{ width: 1080, height: 1920, objectFit: "cover" }} />;
  }
  const left = Math.min(0, Math.max(1080 - 1080 * Z, 540 - (s.xf ?? C.xf) * Z));
  return <OffthreadVideo muted src={staticFile("video/cut.mp4")} trimBefore={start} style={{ position: "absolute", width: 1080 * Z, height: 1920 * Z, maxWidth: "none", left, top: C.eyeOut - C.eyeSrc * Z }} />;
};

const Typed: React.FC<{ text: string; from: number }> = ({ text, from }) => {
  const f = useCurrentFrame();
  return (
    <>
      {[...text].map((c, i) => {
        const p = prog(f, from + i * 1.1, 6);
        return <span key={i} style={{ display: "inline-block", whiteSpace: "pre", opacity: p > 0 ? 1 : 0, transform: `scale(${0.25 + 0.75 * p})`, transformOrigin: "50% 78%" }}>{c}</span>;
      })}
    </>
  );
};

const fit = (text: string, w: number, max: number) => Math.min(max, w / ([...text].length * 0.48));
const Hook: React.FC<{ top: string; bottom: string }> = ({ top, bottom }) => {
  const f = useCurrentFrame();
  const b = prog(f, 10, 8, Easing.out(Easing.back(1.4)));
  const base: React.CSSProperties = { position: "absolute", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: PASSION, fontWeight: 700, lineHeight: 1, whiteSpace: "nowrap", borderRadius: 18 };
  return (
    <div style={{ position: "absolute", left: 150, width: 780, top: 1180, height: 230, transform: `scale(${pop(f, -2)})` }}>
      <div style={{ ...base, left: 0, width: 780, top: 0, height: 128, background: "#a3242b", color: "#fff", fontSize: fit(top, 750, 92) }}><Typed text={top} from={0} /></div>
      <div style={{ ...base, left: 12, width: 756, top: 118, height: 112, background: "#fff", color: "#a3161d", fontSize: fit(bottom, 728, 84), opacity: Math.min(1, b * 2), transform: `translateY(${(1 - b) * -60}px)` }}><Typed text={bottom} from={14} /></div>
    </div>
  );
};

const ICONS: Record<string, string> = {
  doc: "M6 2.5h8l4.5 4.5v14.5H6z M14 2.5V7h4.5 M9 12h6.5 M9 16h6.5",
  send: "M21 3 10.5 13.5 M21 3l-6.5 18-4-7.5L3 9.5z",
  clock: "M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18z M12 7v5l3.5 2",
  pin: "M12 21.5s7-6.2 7-11.5a7 7 0 1 0-14 0c0 5.3 7 11.5 7 11.5z M12 7.5a2.5 2.5 0 1 0 0 5a2.5 2.5 0 1 0 0-5z",
  star: "M12 3l2.7 5.7 6.3.8-4.6 4.3 1.2 6.2L12 17l-5.6 3 1.2-6.2L3 9.5l6.3-.8z",
};
const BadgeView: React.FC<{ l: Badge }> = ({ l }) => {
  const f = useCurrentFrame();
  const s = F(l.at);
  const m = l.check === undefined ? 0 : prog(f, F(l.check), 6);
  const g = l.go === undefined ? 0 : prog(f, F(l.go), 12, Easing.in(Easing.cubic));
  const st: React.CSSProperties = { position: "absolute" };
  return (
    <div style={{ position: "absolute", left: 465, top: 1050, width: 150, height: 150, borderRadius: 75, background: WINE, border: "3px solid rgba(255,255,255,.35)", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${pop(f, s) * prog(f, s, 4)})` }}>
      <svg viewBox="0 0 24 24" width={88} height={88} style={{ ...st, opacity: 1 - m, transform: `translate(${g * 30}px, ${-g * 30}px) scale(${1 - m * 0.5})` }} fill="none" stroke="#fff" strokeWidth={1.8} strokeLinejoin="round" strokeLinecap="round"><path d={ICONS[l.icon]} /></svg>
      <svg viewBox="0 0 24 24" width={96} height={96} style={st} fill="none" stroke="#fff" strokeWidth={2.8} strokeLinejoin="round" strokeLinecap="round"><path d="M5 12.5 10 17.5 19.5 7" strokeDasharray={22} strokeDashoffset={22 * (1 - m)} opacity={m > 0 ? 1 : 0} /></svg>
    </div>
  );
};

const step = (n: number) => Math.max(1, 10 ** (String(Math.round(n)).length - 3));
const CountView: React.FC<{ l: Count }> = ({ l }) => {
  const f = useCurrentFrame();
  const s = F(l.at);
  const q = (v: number, n: number) => (v >= 1 ? n : Math.round((v * n) / step(n)) * step(n));
  const a = q(prog(f, s + 4, 14, Easing.inOut(Easing.quad)), l.a);
  const bs = F(l.bAt ?? l.at + 0.8);
  const second = l.b === undefined ? 0 : prog(f, bs, 5);
  const b = l.b === undefined ? 0 : l.a + q(prog(f, bs + 2, 12, Easing.inOut(Easing.quad)), l.b - l.a);
  const p = prog(f, F(l.postAt ?? l.at + 1), 5);
  const full = fmt(l.a) + (l.b === undefined ? "" : "–" + fmt(l.b));
  const size = Math.min(224, 780 / (full.length * 0.385));
  return (
    <div style={{ position: "absolute", left: 150, width: 780, top: 520, color: "#fff", textShadow: GLOW, textAlign: "center", fontFamily: INTER, whiteSpace: "nowrap" }}>
      <div style={{ fontSize: 60, fontWeight: 600, opacity: prog(f, s, 5) }}>{l.pre}</div>
      <div style={{ fontFamily: BEBAS, fontSize: size, lineHeight: 1.02, display: "flex", justifyContent: "center", transform: `scale(${pop(f, s + 2)})`, opacity: prog(f, s + 2, 4) }}>
        <span style={{ whiteSpace: "pre" }}>{fmt(a)}</span>
        {second > 0 ? <span style={{ opacity: second, whiteSpace: "pre" }}>–{fmt(b)}</span> : null}
      </div>
      <div style={{ fontSize: 84, fontWeight: 700, opacity: p, transform: `translateY(${(1 - p) * 36}px)` }}>{l.post}</div>
    </div>
  );
};

const CardView: React.FC<{ l: Card }> = ({ l }) => {
  const f = useCurrentFrame();
  const s = F(l.at);
  const e = Math.max(F(l.end), s + 12);
  const p = prog(f, s, 9, Easing.out(Easing.back(1.3)));
  const v = prog(f, s + 4, e - s - 4, Easing.inOut(Easing.quad));
  const n = v >= 1 ? l.n : Math.round((v * l.n) / step(l.n)) * step(l.n);
  const tilt = interpolate(f, [s, F(l.to)], [-16, -6], clamp);
  return (
    <div style={{ position: "absolute", left: 170, top: 1110, width: 740, perspective: 1500 }}>
      <div style={{ transform: `translateY(${(1 - p) * 620}px) rotateY(${tilt}deg) rotateX(5deg)`, background: WINE, borderRadius: 40, border: "3px solid rgba(255,255,255,.3)", boxShadow: `14px 12px 0 ${DARK}`, padding: "34px 0", color: "#fff", fontFamily: INTER, textAlign: "center", whiteSpace: "nowrap" }}>
        <div style={{ fontSize: 48, fontWeight: 500 }}>{l.pre}</div>
        <div style={{ fontSize: 112, fontWeight: 700, fontVariantNumeric: "tabular-nums", lineHeight: 1.12 }}>{fmt(n)}</div>
        <div style={{ fontSize: 52, fontWeight: 600 }}>{l.post}</div>
      </div>
    </div>
  );
};

const FollowView: React.FC<{ l: Follow }> = ({ l }) => {
  const f = useCurrentFrame();
  const s = F(l.at);
  const c = F(l.press);
  const press = interpolate(f, [c, c + 3, c + 7], [1, 0.92, 1], clamp);
  const ring = prog(f, c + 2, 10);
  const on = f >= c + 3;
  return (
    <div style={{ position: "absolute", left: 180, width: 720, top: 1290, height: 136 }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 68, border: "4px solid #fff", opacity: f > c + 2 ? (1 - ring) * 0.8 : 0, transform: `scale(${1 + ring * 0.06}, ${1 + ring * 0.25})` }} />
      <div style={{ position: "absolute", inset: 0, borderRadius: 68, background: on ? DARK : WINE, border: "3px solid rgba(255,255,255,.4)", display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: INTER, fontWeight: 700, fontSize: 64, whiteSpace: "nowrap", transform: `scale(${pop(f, s) * press})`, opacity: prog(f, s, 4) }}>{on ? l.done : l.text}</div>
    </div>
  );
};

const LayerView: React.FC<{ l: Layer }> = ({ l }) =>
  l.type === "badge" ? <BadgeView l={l} /> : l.type === "count" ? <CountView l={l} /> : l.type === "card" ? <CardView l={l} /> : <FollowView l={l} />;

const Caption: React.FC = () => {
  const f = useCurrentFrame();
  let i = -1;
  while (i + 1 < C.caps.length && f >= F(C.caps[i + 1][0] as number)) i++;
  if (i < 0 || !C.caps[i][1]) return null;
  const [t, text, y] = C.caps[i] as [number, string, number | undefined];
  const s = F(t);
  let hot = false;
  const words = text.split(" ").map((w) => {
    if (w.startsWith("*")) hot = true;
    const h = hot;
    if (w.endsWith("*")) hot = false;
    return [w.replace(/\*/g, ""), h] as const;
  });
  const size = Math.min(54, (54 * 21) / text.replace(/\*/g, "").length);
  return (
    <div style={{ position: "absolute", left: 150, width: 780, top: y ?? 1290, display: "flex", justifyContent: "center", transform: "translateY(-50%)" }}>
      <div style={{ display: "flex", gap: size * 0.28, padding: "17px 28px 15px", borderRadius: 18, background: "rgba(232,226,230,.97)", boxShadow: "0 4px 22px rgba(0,0,0,.28)", fontFamily: POPPINS, fontSize: size, lineHeight: 1.2, whiteSpace: "nowrap", opacity: 0.4 + 0.6 * prog(f, s - 1, 3), transform: `scale(${0.92 + 0.08 * prog(f, s - 1, 6, Easing.out(Easing.back(2)))})` }}>
        {words.map(([w, h], k) => (
          <span key={k} style={{ display: "inline-block", fontWeight: h ? 700 : 600, color: h ? "#0b0b0c" : "#3d383c", opacity: prog(f, s - 1 + k * 2, 3), transform: `translateX(${(1 - prog(f, s - 1 + k * 2, 6)) * 22}px)` }}>{w}</span>
        ))}
      </div>
    </div>
  );
};

const Music: React.FC<{ m: NonNullable<Cfg["music"]> }> = ({ m }) => {
  const face = F(m.face);
  const start = Math.round(m.drop * 30) - face; // zarba yuz chiqqan kadrga tushadi
  const from = Math.max(0, -start);
  return (
    <Sequence from={from}>
      <Audio src={staticFile(`music/${m.src}`)} trimBefore={Math.max(0, start)} volume={(g) => interpolate(g + from, [0, 4, Math.max(5, face - 5), Math.max(6, face - 1), DURATION - 18, DURATION], [0, m.hook, m.hook, m.under, m.under, 0], clamp)} />
    </Sequence>
  );
};

export const Reel: React.FC<{ guides: boolean }> = ({ guides }) => {
  const f = useCurrentFrame();
  const starts = C.scenes.map((s, i) => (i ? F(s.at) : 0));
  const end = (t: number) => (F(t) >= DURATION - 2 ? DURATION : F(t));
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <Audio src={staticFile("video/cut.mp4")} />
      {C.music ? <Music m={C.music} /> : null}
      {C.scenes.map((s, i) => (
        <Sequence key={i} from={starts[i]} durationInFrames={Math.max(1, (starts[i + 1] ?? DURATION) - starts[i])}><SceneView s={s} start={starts[i]} /></Sequence>
      ))}
      {C.layers.map((l, i) => (f >= F(l.at) && f < end(l.to) ? <AbsoluteFill key={i}><LayerView l={l} /></AbsoluteFill> : null))}
      {C.hook && f < F(C.hook.to) ? <Hook top={C.hook.top} bottom={C.hook.bottom} /> : null}
      <Caption />
      {C.sounds.map(([t, n, v], i) => (
        <Sequence key={`x${i}`} from={F(t as number)} durationInFrames={38}><Audio src={staticFile(`sfx/${n}.wav`)} volume={(v as number) * C.gain} /></Sequence>
      ))}
      {guides ? <div style={{ position: "absolute", left: 150, top: 230, width: 780, height: 1365, outline: "4px solid #0f0" }} /> : null}
    </AbsoluteFill>
  );
};
