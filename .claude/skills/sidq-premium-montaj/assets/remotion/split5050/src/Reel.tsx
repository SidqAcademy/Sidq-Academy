import { AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { captionsFromPhrases } from "./script";
import { MUSIC, SFX } from "./sounds";
import { ACCENT, BoxSubtitle, toPages } from "./Subtitles";
import { BeatView, ProfileExample, StripedBg, type Beat } from "./TopMotion";

export const VIDEO = staticFile("video/IMG_4807_cfr.mp4");
export const VIDEO_SECONDS = 34;

// Musiqa: qo'shiqning birinchi 3 soniyasi kesiladi, 4-soniyadan boshlanadi
const MUSIC_SKIP_SECONDS = 3;

// Butun video 50/50: tepada gapga mos motion (har jumlaga bitta beat)
const PROFILE_START = 18.38;
const PROFILE_END = 30.44;
const BEATS: Beat[] = [
  { at: 0, end: 1.6, word: "PROFIL", sub: "Sahifangizga kirgan odam", icon: "search-100_1.png", extra: ["heart-100_2.png", "comment-100_3.png"] },
  { at: 1.6, end: 3.2, word: "Siz kimsiz?", icon: "circled-i-100.png", extra: ["more-60.png"] },
  { at: 3.2, end: 4.37, word: "HA?", sub: "Koʻpchilik shunday deydi", icon: "thumbs-up-100.png" },
  { at: 4.37, end: 4.93, word: "YOʻQ!", icon: "bin-100.png" },
  { at: 4.93, end: 7.2, word: "Yangi odam", sub: "hech narsani bilmaydi", icon: "forward-arrow-100.png", extra: ["next-60.png", "link-100.png"] },
  { at: 7.2, end: 10.24, word: "Bu kim?", sub: "Bu odamdan nima olaman?", icon: "search-100_1.png", extra: ["circled-i-100.png", "more-60.png"] },
  { at: 10.24, end: 11.1, word: "BILMAYDI", icon: "bin-100.png" },
  { at: 11.1, end: 13.36, word: "Chiqib ketadi", icon: "upload-100.png", exit: "up", extra: ["next-60.png"] },
  { at: 13.36, end: 18.38, word: "OPISANIYE", sub: "Instagram profilingizda", icon: "comment-100_3.png", extra: ["heart-100_2.png", "paper-airplane-100_1.png"] },
  { at: PROFILE_START, end: PROFILE_END, profile: true },
  { at: 30.44, end: 34, word: "OBUNA", sub: "har bir inson", icon: "verified.png", keepColor: true, extra: ["heart-100_1.png", "thumbs-up-100.png"] },
];

// Beat almashganda SFX
const BEAT_SFX = [SFX.whoosh1, SFX.popBurst, SFX.popVase, SFX.popBurstSmall, SFX.whoosh2, SFX.select, SFX.popUp, SFX.discordLeave, SFX.whoosh3, SFX.transition, SFX.confirm];

// Qizil flash — "Bilmaydi!" paytlari
const TINTS: [number, number][] = [
  [4.37, 4.93],
  [10.24, 11.1],
];

const pages = toPages(captionsFromPhrases());

// Pastki yarim: odam. Jumla boshlarida yengil punch-in almashadi
const ZOOM_CUTS = [0, 4.93, 7.2, 11.1, 13.36, 18.38, 22.2, 24.18, 30.44];
const BottomPerson: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const zoom = ZOOM_CUTS.filter((c) => c <= t).length % 2 === 0 ? 1.12 : 1.0;
  return (
    <div style={{ position: "absolute", left: 0, top: 960, width: 1080, height: 960, overflow: "hidden" }}>
      <OffthreadVideo
        src={VIDEO}
        muted
        style={{ position: "absolute", left: 0, top: -560, width: 1080, height: 1920, transform: `scale(${zoom})`, transformOrigin: "50% 62%" }}
      />
    </div>
  );
};

export const Reel: React.FC = () => {
  const { fps, durationInFrames } = useVideoConfig();
  const frame = useCurrentFrame();

  const musicVolume = (f: number) =>
    interpolate(f, [0, 0.5 * fps, durationInFrames - fps, durationInFrames], [0, 0.08, 0.08, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Audio src={VIDEO} />
      <Audio src={MUSIC} trimBefore={MUSIC_SKIP_SECONDS * fps} volume={musicVolume} />

      {/* Tepa: motion */}
      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 960, overflow: "hidden" }}>
        <StripedBg />
        {BEATS.map((b, i) => (
          <Sequence key={`b${i}`} from={Math.round(b.at * fps)} durationInFrames={Math.round((b.end - b.at) * fps)} layout="none">
            {b.profile ? <ProfileExample highlightAt={22.2 - PROFILE_START} zoomAt={24.18 - PROFILE_START} /> : <BeatView beat={b} index={i} />}
          </Sequence>
        ))}
      </div>

      {/* Past: odam */}
      <BottomPerson />

      {/* Qizil flash */}
      {TINTS.map(([a, b], i) => (
        <Sequence key={`t${i}`} from={Math.round(a * fps)} durationInFrames={Math.round((b - a) * fps)}>
          <AbsoluteFill style={{ background: ACCENT, mixBlendMode: "multiply", opacity: 0.5 }} />
        </Sequence>
      ))}

      {/* Ajratuvchi qizil chiziq (kirishda chizilib chiqadi) */}
      <div style={{ position: "absolute", left: 0, top: 954, width: 1080 * Math.min(1, frame / 12), height: 12, background: ACCENT }} />

      {/* SFX */}
      {BEATS.map((b, i) => (
        <Sequence key={`sfx${i}`} from={Math.round(b.at * fps)} durationInFrames={fps}>
          <Audio src={BEAT_SFX[i % BEAT_SFX.length]} volume={0.45} />
        </Sequence>
      ))}
      <Sequence from={Math.round(22.2 * fps)} durationInFrames={fps}>
        <Audio src={SFX.ticks} volume={0.45} />
      </Sequence>
      <Sequence from={Math.round(24.18 * fps)} durationInFrames={fps}>
        <Audio src={SFX.whoosh5} volume={0.35} />
      </Sequence>

      {/* Subtitr: markazda, ikki yarim chegarasida */}
      {pages.map((p, i) => {
        const from = Math.round((p.startMs / 1000) * fps);
        // Oxiri keyingi sahifa boshiga aniq tegishi uchun ikkala chegarani alohida yaxlitlaymiz (1 kadrlik bo'shliq bo'lmasin)
        const len = Math.max(1, Math.round((p.endMs / 1000) * fps) - from);
        return (
          <Sequence key={`s${i}`} from={from} durationInFrames={len}>
            <BoxSubtitle page={p} centerY={960} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
