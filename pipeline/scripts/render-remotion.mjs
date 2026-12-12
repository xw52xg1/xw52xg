import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';

const here = path.dirname(fileURLToPath(import.meta.url));
const pipelineDir = path.resolve(here, '..');
const rootDir = path.resolve(pipelineDir, '..');
const runtime = JSON.parse(fs.readFileSync(path.join(rootDir, '.tools', 'runtime.json'), 'utf8'));
process.env.LD_LIBRARY_PATH = runtime.ldLibraryPath;
process.env.FONTCONFIG_PATH = runtime.fontconfigPath;

const outputs = {
  StandaloneRemotion: '01-reference_remotion.mp4',
  StandaloneCraft: '01_craft-anything_clean-room.mp4',
  StandaloneRea: '02_rea-video_breakdown.mp4',
  StickmanB1StoryboardPrevis: '06b_stickman_B1-storyboard-previs.mp4',
  CombinedFilm: '07_six-repos_combined-film.mp4',
};
const ids = process.argv.slice(2);
if (!ids.length) {
  console.error('Usage: node scripts/render-remotion.mjs <CompositionId> [more ids...]');
  process.exit(2);
}
const outDir = path.join(pipelineDir, 'out');
fs.mkdirSync(outDir, {recursive: true});
console.log('Bundling Remotion compositions…');
const serveUrl = await bundle({
  entryPoint: path.join(pipelineDir, 'src', 'index.ts'),
  publicDir: path.join(pipelineDir, 'public'),
  onProgress: (p) => { if (p % 25 === 0) console.log(`bundle ${p}%`); },
});
const browserOptions = {
  browserExecutable: runtime.chromium,
  chromeMode: 'headless-shell',
  chromiumOptions: {gl: 'swangle', enableMultiProcessOnLinux: false, headless: true},
};
for (const id of ids) {
  const composition = await selectComposition({serveUrl, id, ...browserOptions});
  console.log(`Selected ${id}: ${composition.width}x${composition.height} @ ${composition.fps}fps, ${composition.durationInFrames} frames`);
  if (id === 'CombinedCover') {
    const outputLocation = path.join(outDir, 'combined-cover.png');
    await renderStill({serveUrl, composition, output: outputLocation, ...browserOptions});
    console.log(`Rendered ${outputLocation}`);
    continue;
  }
  const outputLocation = path.join(outDir, outputs[id] || `${id}.mp4`);
  let last = -10;
  await renderMedia({
    serveUrl,
    composition,
    codec: 'h264',
    audioCodec: 'aac',
    audioBitrate: '192k',
    outputLocation,
    imageFormat: 'jpeg',
    jpegQuality: 96,
    crf: id === 'CombinedFilm' ? 19 : 18,
    x264Preset: 'veryfast',
    concurrency: 1,
    enforceAudioTrack: true,
    overwrite: true,
    timeoutInMilliseconds: 90_000,
    ...browserOptions,
    onProgress: ({progress}) => {
      const pct = Math.floor(progress * 100);
      if (pct >= last + 10) { last = pct; console.log(`${id}: ${pct}%`); }
    },
  });
  console.log(`Rendered ${outputLocation} (${fs.statSync(outputLocation).size} bytes)`);
}
