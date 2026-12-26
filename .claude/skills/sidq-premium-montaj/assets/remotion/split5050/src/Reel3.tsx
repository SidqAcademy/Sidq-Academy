import { AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Scene3, type Scene3Id } from "./Scenes3";
import { PHRASES_3, captionsFromPhrases } from "./script";
import { MUSIC, MUSIC_START, MUSIC_VOLUME, SFX } from "./sounds";
import { ACCENT, BoxSubtitle, toPages } from "./Subtitles";
import { StripedBg } from "./TopMotion";

export const VIDEO_3 = staticFile("video/video3_cfr.mp4");
export const VIDEO_3_SECONDS = 42;


// [boshlanish, tugash, sahna, SFX]
const SCENES: [number, number, Scene3Id, string][] = [
  [0, 3.86, "ads", SFX.whoosh1],
  [3.86, 6.68, "result", SFX.popUp],
  [6.68, 9.6, "trust", SFX.transition],
  [9.6, 15.28, "personal", SFX.whoosh2],
  [15.28, 21.0, "expert", SFX.popBurst],
  [21.0, 24.56, "meet", SFX.whoosh3],
  [24.56, 28.56, "buy", SFX.select],
  [28.56, 34.4, "daily", SFX.whoosh4],
  [34.4, 38.24, "strong", SFX.mechanical],
  [38.24, 42.0, "follow", SFX.transition],
];

// Qo'shimcha SFX: [soniya, tovush, balandlik]
const EXTRA_SFX: [number, string, number][] = [
  [0.75, SFX.whoosh5, 0.35], [1.0, SFX.popBurstSmall, 0.35], // nishonga o'q
  [1.4, SFX.popBubble, 0.3], [1.65, SFX.popBubble, 0.3], [1.9, SFX.popBubble, 0.3], // video kartalar
  [7.1, SFX.whoosh8, 0.35], [7.5, SFX.whoosh8, 0.3], // bino ustidan X
  [8.2, SFX.popVase, 0.3], [8.4, SFX.popVase, 0.3], [8.6, SFX.popVase, 0.3], // yuraklar
  [10.6, SFX.popBubble, 0.3], [10.93, SFX.popBubble, 0.3], [11.26, SFX.popBubble, 0.3], [11.95, SFX.popUp, 0.35], // 👍 + "yaxshi odam"
  [18.6, SFX.waterDrop, 0.35], [19.6, SFX.confirm, 0.4], // papka topshiriladi ✓
  [21.9, SFX.click, 0.35], [22.75, SFX.popUp, 0.35], // salom, profil karta
  [26.95, SFX.confirm, 0.4], [27.1, SFX.ticks, 0.3], // sotildi, tangalar
  [29.73, SFX.click, 0.3], [30.9, SFX.click, 0.3], [32.07, SFX.click, 0.3], [33.24, SFX.click, 0.3], // kalendar varag'i
  [37.1, SFX.confirm, 0.4], // qalqon
  [40.3, SFX.click, 0.45], [40.4, SFX.popBurst, 0.35], // obuna tugmasi
];

const ZOOM_CUTS = [0, 3.86, 6.68, 9.6, 13.99, 15.28, 19.75, 21.0, 24.56, 28.56, 30.2, 34.4, 38.24, 40.68];

const pages = toPages(captionsFromPhrases(PHRASES_3));

const BottomPerson: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const zoom = ZOOM_CUTS.filter((c) => c <= t).length % 2 === 0 ? 1.12 : 1.0;
  return (
    <div style={{ position: "absolute", left: 0, top: 960, width: 1080, height: 960, overflow: "hidden" }}>
      <OffthreadVideo
        src={VIDEO_3}
        muted
        style={{ position: "absolute", left: 0, top: -660, width: 1080, height: 1920, transform: `scale(${zoom})`, transformOrigin: "50% 50%" }}
      />
    </div>
  );
};

export const Reel3: React.FC = () => {
  const { fps, durationInFrames } = useVideoConfig();
  const frame = useCurrentFrame();
  const musicVolume = (f: number) =>
    interpolate(f, [0, 3, durationInFrames - fps, durationInFrames], [0, MUSIC_VOLUME, MUSIC_VOLUME, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Audio src={VIDEO_3} />
      {/* qo'shiqning jim intro qismi (0-7.1 s) kesilgan — video boshida darrov beat boshlanadi */}
      <Audio src={MUSIC} trimBefore={Math.round(MUSIC_START * fps)} volume={musicVolume} />

      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 960, overflow: "hidden" }}>
        <StripedBg />
        {SCENES.map(([a, b, id], i) => (
          <Sequence key={id + i} from={Math.round(a * fps)} durationInFrames={Math.round(b * fps) - Math.round(a * fps)} layout="none">
            <Scene3 id={id} dur={b - a} />
          </Sequence>
        ))}
      </div>

      <BottomPerson />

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
