import { AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Scene2, type SceneId } from "./Scenes2";
import { PHRASES_2, captionsFromPhrases } from "./script";
import { MUSIC, MUSIC_START, MUSIC_VOLUME, SFX } from "./sounds";
import { ACCENT, BoxSubtitle, toPages } from "./Subtitles";
import { StripedBg } from "./TopMotion";

export const VIDEO_2 = staticFile("video/video2_cfr.mp4");
export const VIDEO_2_SECONDS = 33;


// Har jumlaga sahna: [boshlanish, tugash, sahna, SFX]
const SCENES: [number, number, SceneId, string][] = [
  [0, 2.55, "go", SFX.whoosh1],
  [2.55, 3.78, "shoot", SFX.click],
  [3.78, 5.28, "confused", SFX.popUp],
  [5.28, 6.91, "drain", SFX.discordLeave],
  [6.91, 8.98, "idea", SFX.ticks],
  [8.98, 11.8, "time", SFX.mechanical],
  [11.8, 14.96, "clients", SFX.popBubble],
  [14.96, 17.52, "listen", SFX.popVase],
  [17.52, 19.37, "analyze", SFX.select],
  [19.37, 22.24, "film", SFX.whoosh2],
  [22.24, 24.84, "ready", SFX.confirm],
  [24.84, 28.0, "focus", SFX.popBurst],
  [28.0, 33.0, "solution", SFX.transition],
];

// Qo'shimcha SFX: [soniya, tovush, balandlik]
const EXTRA_SFX: [number, string, number][] = [
  [2.6, SFX.click, 0.35], [3.07, SFX.click, 0.35], [3.54, SFX.click, 0.35], // kamera flash
  [4.0, SFX.popBurstSmall, 0.35], [4.25, SFX.popBurstSmall, 0.35], // "?" lar
  [12.3, SFX.popBubble, 0.3], [12.75, SFX.popBubble, 0.3], [13.4, SFX.select, 0.4], // g'oyalar uchib keladi, lampochka
  [20.0, SFX.click, 0.3], [20.6, SFX.click, 0.3], [21.15, SFX.click, 0.3], [21.7, SFX.click, 0.3], // har mijozga video
  [22.24 + 0.5, SFX.popVase, 0.3], [22.24 + 0.7, SFX.popVase, 0.3], [22.24 + 0.9, SFX.popVase, 0.3],
  [25.9, SFX.whoosh3, 0.35], // SIZ ustidan chiziq
  [30.3, SFX.confirm, 0.35], // ✓ bo'ladi
];

const TINTS: [number, number][] = [[5.28, 6.91]];
const ZOOM_CUTS = [0, 3.78, 5.28, 8.98, 11.8, 14.96, 17.52, 22.24, 24.84, 28.0];

const pages = toPages(captionsFromPhrases(PHRASES_2));

const BottomPerson: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const zoom = ZOOM_CUTS.filter((c) => c <= t).length % 2 === 0 ? 1.12 : 1.0;
  return (
    <div style={{ position: "absolute", left: 0, top: 960, width: 1080, height: 960, overflow: "hidden" }}>
      <OffthreadVideo
        src={VIDEO_2}
        muted
        // odam teparoqda: yuz pastki yarmining yuqori uchdan biriga tushadi
        style={{ position: "absolute", left: 0, top: -660, width: 1080, height: 1920, transform: `scale(${zoom})`, transformOrigin: "50% 50%" }}
      />
    </div>
  );
};

export const Reel2: React.FC = () => {
  const { fps, durationInFrames } = useVideoConfig();
  const frame = useCurrentFrame();
  const musicVolume = (f: number) =>
    interpolate(f, [0, 3, durationInFrames - fps, durationInFrames], [0, MUSIC_VOLUME, MUSIC_VOLUME, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Audio src={VIDEO_2} />
      <Audio src={MUSIC} trimBefore={Math.round(MUSIC_START * fps)} volume={musicVolume} />

      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 960, overflow: "hidden" }}>
        <StripedBg />
        {SCENES.map(([a, b, id], i) => (
          <Sequence key={id + i} from={Math.round(a * fps)} durationInFrames={Math.round(b * fps) - Math.round(a * fps)} layout="none">
            <Scene2 id={id} dur={b - a} />
          </Sequence>
        ))}
      </div>

      <BottomPerson />

      {TINTS.map(([a, b], i) => (
        <Sequence key={`t${i}`} from={Math.round(a * fps)} durationInFrames={Math.round((b - a) * fps)}>
          <AbsoluteFill style={{ background: ACCENT, mixBlendMode: "multiply", opacity: 0.45 }} />
        </Sequence>
      ))}

      <div style={{ position: "absolute", left: 0, top: 954, width: 1080 * Math.min(1, frame / 12), height: 12, background: ACCENT }} />

      {SCENES.map(([a, , id, sfx], i) => (
        <Sequence key={`sfx${i}`} from={Math.round(a * fps)} durationInFrames={2 * fps}>
          <Audio src={sfx} volume={0.45} />
        </Sequence>
      ))}
      {EXTRA_SFX.map(([t, src, v], i) => (
        <Sequence key={`x${i}`} from={Math.round(t * fps)} durationInFrames={fps}>
          <Audio src={src} volume={v} />
        </Sequence>
      ))}

      {pages.map((p, i) => {
        const from = Math.round((p.startMs / 1000) * fps);
        const len = Math.max(1, Math.round((p.endMs / 1000) * fps) - from);
        return (
          <Sequence key={`s${i}`} from={from} durationInFrames={len}>
            <BoxSubtitle page={p} centerY={960} size={48} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
