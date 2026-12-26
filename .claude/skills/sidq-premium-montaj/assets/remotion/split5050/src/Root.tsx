import { Composition } from "remotion";
import { Reel, VIDEO_SECONDS } from "./Reel";
import { Reel2, VIDEO_2_SECONDS } from "./Reel2";
import { Reel3, VIDEO_3_SECONDS } from "./Reel3";

// video-montaj qoidasi: 1080x1920, 9:16, 30 fps
export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="Reel" component={Reel} durationInFrames={30 * VIDEO_SECONDS} fps={30} width={1080} height={1920} />
      <Composition id="Reel2" component={Reel2} durationInFrames={30 * VIDEO_2_SECONDS} fps={30} width={1080} height={1920} />
      <Composition id="Reel3" component={Reel3} durationInFrames={30 * VIDEO_3_SECONDS} fps={30} width={1080} height={1920} />
    </>
  );
};
