import React from 'react';
import {Composition} from 'remotion';
import '@fontsource/noto-sans-sc/400.css';
import '@fontsource/noto-sans-sc/700.css';
import '@fontsource/noto-sans-sc/900.css';
import './styles.css';
import {RemotionDemo} from './compositions/RemotionDemo';
import {CraftDemo} from './compositions/CraftDemo';
import {ReaDemo} from './compositions/ReaDemo';
import {StickmanDemo} from './compositions/StickmanDemo';
import {CombinedFilm, CombinedCover} from './compositions/CombinedFilm';

export const RemotionRoot: React.FC = () => <>
  <Composition id="StandaloneRemotion" component={RemotionDemo} durationInFrames={192} fps={24} width={1280} height={720} />
  <Composition id="StandaloneCraft" component={CraftDemo} durationInFrames={240} fps={24} width={1280} height={720} />
  <Composition id="StandaloneRea" component={ReaDemo} durationInFrames={240} fps={24} width={1280} height={720} />
  {/* Optional storyboard previs only; the delivered B10 film is built by pipeline/stickman-projects/b10-warm-zh. */}
  <Composition id="StickmanB1StoryboardPrevis" component={StickmanDemo} durationInFrames={288} fps={24} width={1280} height={720} />
  <Composition id="CombinedFilm" component={CombinedFilm} durationInFrames={1152} fps={24} width={1280} height={720} />
  <Composition id="CombinedCover" component={CombinedCover} durationInFrames={1} fps={24} width={1280} height={720} />
</>;
