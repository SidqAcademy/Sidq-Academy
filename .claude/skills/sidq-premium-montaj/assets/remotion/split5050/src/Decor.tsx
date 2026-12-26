import { Img, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ACCENT } from "./Subtitles";

// Qizil kvadratchalar to'plami (namunadagi kabi), birin-ketin chiqadi
export const RedSquares: React.FC<{ x: number; y: number; layout?: "col" | "row" | "grid" }> = ({
  x,
  y,
  layout = "col",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cells =
    layout === "row"
      ? [[0, 0], [1, 0], [2, 0]]
      : layout === "grid"
        ? [[1, 0], [0, 1], [1, 1], [1, 2]]
        : [[0, 0], [0, 1], [0, 2]];
  const shades = [ACCENT, "#9E0F20", "#FF2A3D", "#B5121F"];
  return (
    <>
      {cells.map(([cx, cy], i) => {
        const s = spring({ frame: frame - i * 2, fps, config: { damping: 12 }, durationInFrames: 8 });
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x + cx * 46,
              top: y + cy * 46,
              width: 38,
              height: 38,
              background: shades[i % shades.length],
              transform: `scale(${s})`,
            }}
          />
        );
      })}
    </>
  );
};

// Oq ikonka (icons8 qora konturini oq qilamiz), pop bo'lib chiqadi va biroz tebranadi
export const PopIcon: React.FC<{ name: string; x: number; y: number; size?: number; tilt?: number; keepColor?: boolean }> = ({
  name,
  x,
  y,
  size = 150,
  tilt = -10,
  keepColor = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 9, stiffness: 160 }, durationInFrames: 14 });
  const wobble = Math.sin(frame / 6) * 4;
  return (
    <Img
      src={staticFile(`icons/${name}`)}
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: size,
        height: size,
        filter: keepColor ? "drop-shadow(0 6px 12px rgba(0,0,0,0.5))" : "invert(1) drop-shadow(0 6px 12px rgba(0,0,0,0.5))",
        transform: `scale(${s}) rotate(${tilt + wobble}deg)`,
      }}
    />
  );
};

// Ingichka ramka + burchakdagi qizil kvadratlar (namunadagi "KUZ" ramkasi kabi)
export const Frame: React.FC<{ x: number; y: number; w: number; h: number }> = ({ x, y, w, h }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 200 }, durationInFrames: 12 });
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, transform: `rotate(-3deg) scale(${0.9 + 0.1 * s})`, opacity: s }}>
      <div style={{ position: "absolute", inset: 0, border: "3px solid rgba(255,255,255,0.9)" }} />
      <div style={{ position: "absolute", right: -22, top: -22, width: 44, height: 44, background: ACCENT }} />
      <div style={{ position: "absolute", left: -22, bottom: -22, width: 44, height: 44, background: ACCENT }} />
    </div>
  );
};
