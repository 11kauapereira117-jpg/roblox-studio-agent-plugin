import {Composition, Still} from "remotion";
import {MazeVideo} from "./MazeVideo";
import {ScreenFreeVideo} from "./ScreenFreeVideo";
import {PinMockup, StoryMaze, TrailChallenge} from "./Stills";
import {FreeVideo} from "./FreeVideo";
import * as S from "./StoreArt";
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
  <Still id="store-logo" component={S.StoreLogo} width={1300} height={300} />
  <Still id="store-hero-square" component={S.HeroSquare} width={1600} height={1600} />
  <Still id="store-hero-wide" component={S.HeroWide} width={2400} height={1000} />
  <Still id="store-inside-1-maze" component={S.PeekMaze} width={1000} height={1250} />
  <Still id="store-inside-2-count" component={S.PeekCount} width={1000} height={1250} />
  <Still id="store-inside-3-trail" component={S.PeekTrail} width={1000} height={1250} />
  <Still id="store-inside-4-chest" component={S.PeekChest} width={1000} height={1250} />
  <Still id="store-full-book" component={S.FullBookArt} width={1600} height={1200} />
  <Still id="store-free-sample" component={S.FreeArt} width={1600} height={1200} />
  <Still id="store-step-1-download" component={S.StepDownload} width={900} height={900} />
  <Still id="store-step-2-print" component={S.StepPrint} width={900} height={900} />
  <Still id="store-step-3-play" component={S.StepPlay} width={900} height={900} />
</>;
