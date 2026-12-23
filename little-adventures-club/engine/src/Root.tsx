import {Composition, Still} from "remotion";
import {MazeVideo} from "./MazeVideo";
import {ScreenFreeVideo} from "./ScreenFreeVideo";
import {PinMockup, StoryMaze, TrailChallenge} from "./Stills";
import {FreeVideo} from "./FreeVideo";
import c from "./timing-try-it-for-free.json";
import a from "./timing-can-you-help-fox.json";
import b from "./timing-screen-free-adventure.json";
const v = {fps: 30, width: 1080, height: 1920};
export const RemotionRoot: React.FC = () => <>
  <Composition id="can-you-help-fox" component={MazeVideo} durationInFrames={Math.round(a.duration * 30)} {...v} />
  <Composition id="screen-free-adventure" component={ScreenFreeVideo} durationInFrames={Math.round(b.duration * 30)} {...v} />
  <Composition id="try-it-for-free" component={FreeVideo} durationInFrames={Math.round(c.duration * 30)} {...v} />
  <Still id="fb-trail-challenge" component={TrailChallenge} width={1080} height={1350} />
  <Still id="pin-40-activities" component={PinMockup} width={1000} height={1500} />
  <Still id="story-maze" component={StoryMaze} width={1080} height={1920} />
</>;
