import type { Caption } from "@remotion/captions";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { fontFamily, subtitleFont } from "./font";

// Namunadagi uslub: och kulrang quti, Poppins qalin, qora matn; aytilayotgan so'z eng qora.
// Quti markazda (centerY atrofida), kirishda yengil pop.
export const BoxSubtitle: React.FC<{ page: Page; centerY: number; size?: number }> = ({ page, centerY, size = 66 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (frame / fps) * 1000 + page.startMs;
  const s = spring({ frame, fps, config: { damping: 16, stiffness: 220 }, durationInFrames: 8 });
  // Bitta uzun so'z (masalan "opisaniyasida") ham bir qatorga sig'sin
  const chars = page.words.reduce((a, w) => a + w.text.length + 1, 0);
  const fontSize = chars > 18 ? Math.round(size * 0.88) : size;
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        top: centerY,
        display: "flex",
        justifyContent: "center",
        transform: `translateY(-50%) scale(${0.85 + 0.15 * s})`,
        opacity: s,
      }}
    >
      <div
        style={{
          background: "rgba(242,240,244,0.97)",
          borderRadius: 14,
          padding: `${Math.round(size * 0.2)}px ${Math.round(size * 0.5)}px ${Math.round(size * 0.27)}px`,
          fontFamily: subtitleFont,
          fontWeight: 700,
          fontSize,
          whiteSpace: "nowrap",
          lineHeight: 1.15,
          letterSpacing: -0.5,
          textAlign: "center",
          boxShadow: "0 10px 30px rgba(0,0,0,0.35)",
          maxWidth: 960,
        }}
      >
        {page.words.map((w, i) => {
          const active = t >= w.startMs && t < w.endMs + 60;
          const spoken = t >= w.endMs;
          return (
            <span key={i} style={{ color: active ? "#000" : spoken ? "#2a2930" : "#4a4950" }}>
              {i > 0 ? " " : ""}
              {w.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};

export const ACCENT = "#E0182D";

// So'zlarni 1-3 so'zli "sahifa"larga bo'lamiz: pauza > 350ms yoki 3 so'z bo'lsa yangi sahifa
export type Page = { startMs: number; endMs: number; words: Caption[] };

// maxChars: quti bir qatorda qolishi uchun sahifadagi harflar chegarasi
export const toPages = (captions: Caption[], maxWords = 3, gapMs = 350, maxChars = 22): Page[] => {
  const pages: Page[] = [];
  for (const c of captions) {
    const last = pages[pages.length - 1];
    const word = { ...c, text: c.text.trim() };
    if (!word.text) continue;
    const lastChars = last ? last.words.reduce((a, w) => a + w.text.length + 1, 0) : 0;
    if (
      !last ||
      last.words.length >= maxWords ||
      lastChars + word.text.length > maxChars ||
      word.startMs - last.endMs > gapMs ||
      /[.?!,:]$/.test(last.words[last.words.length - 1].text)
    ) {
      pages.push({ startMs: word.startMs, endMs: word.endMs, words: [word] });
    } else {
      last.words.push(word);
      last.endMs = word.endMs;
    }
  }
  // Har sahifa keyingisi boshlanguncha turadi (miltillamasin)
  for (let i = 0; i < pages.length - 1; i++) {
    pages[i].endMs = Math.min(pages[i + 1].startMs, pages[i].endMs + 600);
  }
  return pages;
};

// Bitta sahifa: so'zlar aytilgan paytda pop bo'lib chiqadi; eng uzun so'z kattaroq
export const SubtitlePage: React.FC<{ page: Page; y: number }> = ({ page, y }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (frame / fps) * 1000 + page.startMs;
  const longest = page.words.reduce((a, w) => (w.text.length > a.text.length ? w : a), page.words[0]);

  return (
    <div
      style={{
        position: "absolute",
        top: y,
        left: 60,
        right: 120,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        alignItems: "baseline",
        columnGap: 22,
        fontFamily,
        textAlign: "center",
      }}
    >
      {page.words.map((w, i) => {
        const shown = t >= w.startMs - 40;
        const s = spring({
          frame: frame - Math.round(((w.startMs - page.startMs) / 1000) * fps),
          fps,
          config: { damping: 14, stiffness: 180 },
          durationInFrames: 10,
        });
        const big = w === longest && page.words.length > 1;
        const active = t >= w.startMs && t < w.endMs + 120;
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              opacity: shown ? 1 : 0,
              transform: `scale(${0.6 + 0.4 * s}) translateY(${(1 - s) * 20}px)`,
              fontSize: big ? 112 : 84,
              fontWeight: big ? 800 : 700,
              color: active && big ? "#fff" : "rgba(255,255,255,0.95)",
              lineHeight: 1.05,
              textShadow: "0 4px 18px rgba(0,0,0,0.55)",
              borderBottom: active && big ? `8px solid ${ACCENT}` : "8px solid transparent",
            }}
          >
            {w.text}
          </span>
        );
      })}
    </div>
  );
};
