import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame, RedSquares } from "./Decor";
import { ACCENT } from "./Subtitles";
import { fontFamily } from "./font";

// Tepadagi yarim (1080x960) uchun bitta "beat": katta so'z + harakatlanuvchi ikonkalar
export type Beat = {
  at: number;
  end: number;
  word?: string;
  sub?: string;
  icon?: string; // asosiy ikonka (yon tomondan kirib, suzib turadi)
  extra?: string[]; // fonda suzib o'tadigan kichik ikonkalar
  keepColor?: boolean;
  exit?: "up"; // ikonka yuqoriga uchib ketadi ("chiqib ketadi")
  profile?: boolean; // Instagram profil misoli
};

const iconStyle = (keepColor?: boolean): React.CSSProperties => ({
  position: "absolute",
  filter: keepColor ? "drop-shadow(0 8px 16px rgba(0,0,0,0.5))" : "invert(1) drop-shadow(0 8px 16px rgba(0,0,0,0.5))",
});

// Fon: qora + qiya chiziqlar doimiy siljiydi
export const StripedBg: React.FC = () => {
  const frame = useCurrentFrame();
  const shift = (frame * 1.2) % 480;
  return (
    <div style={{ position: "absolute", inset: 0, background: "#0d0d10", overflow: "hidden" }}>
      {Array.from({ length: 12 }).map((_, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: -520 + i * 160 + shift,
            top: -150,
            width: 70,
            height: 1300,
            background: i % 3 === 0 ? "rgba(224,24,45,0.16)" : "rgba(255,255,255,0.035)",
            transform: "rotate(18deg)",
          }}
        />
      ))}
    </div>
  );
};

export const BeatView: React.FC<{ beat: Beat; index: number }> = ({ beat, index }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const len = Math.round((beat.end - beat.at) * fps);
  const s = spring({ frame, fps, config: { damping: 13, stiffness: 150 }, durationInFrames: 14 });
  const fromLeft = index % 2 === 0;

  // Asosiy ikonka: yondan kiradi, suzadi; "up" bo'lsa oxirida yuqoriga uchib ketadi
  const iconIn = spring({ frame: frame - 3, fps, config: { damping: 11, stiffness: 120 }, durationInFrames: 18 });
  const bob = Math.sin(frame / 7) * 14;
  const flyUp = beat.exit === "up" ? interpolate(frame, [len * 0.45, len], [0, -700], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 0;
  const iconX = fromLeft ? interpolate(iconIn, [0, 1], [-260, 120]) : interpolate(iconIn, [0, 1], [1100, 780]);

  const wordSize = !beat.word ? 0 : beat.word.length > 12 ? 92 : beat.word.length > 8 ? 116 : 150;

  return (
    <>
      {/* Fonda suzib o'tuvchi kichik ikonkalar */}
      {(beat.extra ?? []).map((name, i) => {
        const x = interpolate(frame, [0, len], i % 2 ? [1100, 700] : [-120, 280]) + i * 40;
        const y = 120 + i * 560 + Math.sin((frame + i * 20) / 9) * 20;
        return (
          <Img
            key={i}
            src={staticFile(`icons/${name}`)}
            style={{ ...iconStyle(), left: x, top: y, width: 90, height: 90, opacity: 0.55 * s, transform: `rotate(${frame * (i % 2 ? -1.5 : 1.5)}deg)` }}
          />
        );
      })}

      <Frame x={150} y={300} w={780} h={400} />

      {beat.word ? (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 500 - wordSize * 0.62,
            textAlign: "center",
            fontFamily,
            fontWeight: 800,
            fontSize: wordSize,
            color: "#fff",
            letterSpacing: -2,
            transform: `scale(${0.5 + 0.5 * s}) rotate(${(1 - s) * -8}deg)`,
            opacity: s,
          }}
        >
          {beat.word}
        </div>
      ) : null}

      {beat.sub ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", fontFamily, fontWeight: 500, fontSize: 48, color: "#fff", opacity: s }}>
          <span style={{ background: ACCENT, padding: "6px 20px", borderRadius: 8 }}>{beat.sub}</span>
        </div>
      ) : null}

      {beat.icon ? (
        <Img
          src={staticFile(`icons/${beat.icon}`)}
          style={{
            ...iconStyle(beat.keepColor),
            left: iconX,
            top: 150 + bob + flyUp,
            width: 180,
            height: 180,
            transform: `rotate(${(fromLeft ? -12 : 12) + Math.sin(frame / 10) * 6}deg) scale(${iconIn})`,
          }}
        />
      ) : null}

      <RedSquares x={fromLeft ? 870 : 110} y={730} layout={index % 3 === 0 ? "grid" : index % 3 === 1 ? "row" : "col"} />
    </>
  );
};

// Instagram profil misoli: kichikroq karta markazda, keyin bio qismi qizil ramka bilan ajratiladi
export const ProfileExample: React.FC<{ highlightAt: number; zoomAt: number }> = ({ highlightAt, zoomAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const inS = spring({ frame, fps, config: { damping: 14, stiffness: 120 }, durationInFrames: 18 });
  const hl = spring({ frame: frame - Math.round(highlightAt * fps), fps, config: { damping: 200 }, durationInFrames: 12 });
  const zoom = spring({ frame: frame - Math.round(zoomAt * fps), fps, config: { damping: 200 }, durationInFrames: 20 });

  // Karta: 700px kenglik (rasm 1295x1040 nisbatida)
  const W = 700;
  const H = Math.round((W * 1040) / 1295);
  const scale = (0.7 + 0.3 * inS) * (1 + 0.22 * zoom);
  const shiftY = -70 * zoom; // bio qismini markazga olib chiqish

  return (
    <div
      style={{
        position: "absolute",
        left: (1080 - W) / 2,
        top: (960 - H) / 2 + 10,
        width: W,
        height: H,
        transform: `translateY(${shiftY}px) scale(${scale}) rotate(${(1 - inS) * 6}deg)`,
        opacity: inS,
      }}
    >
      <Img
        src={staticFile("profile.webp")}
        style={{ width: W, height: H, borderRadius: 28, boxShadow: "0 20px 60px rgba(0,0,0,0.6)", border: "4px solid #fff" }}
      />
      {/* Bio (opisaniye) atrofida qizil ramka */}
      <div
        style={{
          position: "absolute",
          left: 16,
          top: Math.round(H * 0.52),
          width: (W - 40) * hl,
          height: Math.round(H * 0.215),
          border: `6px solid ${ACCENT}`,
          borderRadius: 14,
          opacity: hl,
        }}
      />
      {t > highlightAt ? (
        <div
          style={{
            position: "absolute",
            right: -30,
            top: Math.round(H * 0.47),
            background: ACCENT,
            color: "#fff",
            fontFamily,
            fontWeight: 800,
            fontSize: 30,
            padding: "6px 16px",
            borderRadius: 8,
            transform: `scale(${hl}) rotate(6deg)`,
          }}
        >
          OPISANIYE
        </div>
      ) : null}
    </div>
  );
};
