import { Composition, registerRoot } from "remotion";
import { DURATION, Reel } from "./Reel";

const base = { fps: 30, width: 1080, height: 1920, durationInFrames: Math.max(1, DURATION), component: Reel };
registerRoot(() => (
  <>
    <Composition id="Reel" {...base} defaultProps={{ guides: false }} />
    <Composition id="Tekshiruv" {...base} defaultProps={{ guides: true }} />
  </>
));
