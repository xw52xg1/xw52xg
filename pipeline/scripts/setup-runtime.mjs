import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
import chromium, {inflate, setupLambdaEnvironment} from '@sparticuz/chromium';

const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const pipelineDir = path.resolve(here, '..');
const rootDir = path.resolve(pipelineDir, '..');
const toolsDir = path.join(rootDir, '.tools');
const binDir = path.join(toolsDir, 'bin');
fs.mkdirSync(binDir, {recursive: true});

// Prefer the current FFmpeg bundled by imageio-ffmpeg; fall back to npm's static build.
let ffmpegSource = require('@ffmpeg-installer/ffmpeg').path;
const venvFfmpegDir = path.join(rootDir, '.venv', 'lib', 'python3.11', 'site-packages', 'imageio_ffmpeg', 'binaries');
if (fs.existsSync(venvFfmpegDir)) {
  const candidate = fs.readdirSync(venvFfmpegDir).find((name) => name.startsWith('ffmpeg-'));
  if (candidate) ffmpegSource = path.join(venvFfmpegDir, candidate);
}
const ffprobeSource = require('@ffprobe-installer/ffprobe').path;
const ffmpeg = path.join(binDir, 'ffmpeg');
const ffprobe = path.join(binDir, 'ffprobe');
const installBinary = (source, destination) => {
  const temporary = `${destination}.tmp-${process.pid}`;
  fs.copyFileSync(source, temporary);
  fs.chmodSync(temporary, 0o755);
  fs.renameSync(temporary, destination);
};
installBinary(ffmpegSource, ffmpeg);
installBinary(ffprobeSource, ffprobe);

// Sparticuz Chromium ships the AL2023 shared libraries; Debian 12 can run them explicitly.
chromium.setGraphicsMode = false;
const executablePath = await chromium.executablePath();
const al2023Archive = path.join(pipelineDir, 'node_modules', '@sparticuz', 'chromium', 'bin', 'al2023.tar.br');
await inflate(al2023Archive);
setupLambdaEnvironment('/tmp/al2023/lib');

// Local CJK and display fonts. No browser request goes to Google Fonts.
const fontSource = path.join(pipelineDir, 'node_modules', '@fontsource', 'noto-sans-sc');
const publicFonts = path.join(pipelineDir, 'public', 'fonts');
fs.mkdirSync(publicFonts, {recursive: true});
fs.cpSync(path.join(fontSource, 'files'), path.join(publicFonts, 'files'), {recursive: true});
const fontCss = ['400.css', '700.css', '900.css']
  .map((name) => fs.readFileSync(path.join(fontSource, name), 'utf8'))
  .join('\n');
fs.writeFileSync(path.join(publicFonts, 'noto-sans-sc.css'), fontCss);
for (const cjkName of ['NotoSansCJKsc-Regular.otf', 'NotoSansCJKsc-Bold.otf']) {
  const cjkFont = path.join(toolsDir, 'fonts', cjkName);
  if (!fs.existsSync(cjkFont)) continue;
  fs.copyFileSync(cjkFont, path.join(publicFonts, cjkName));
  // Sparticuz's isolated fontconfig only scans FONTCONFIG_PATH (/tmp/fonts).
  if (process.env.FONTCONFIG_PATH) {
    fs.mkdirSync(process.env.FONTCONFIG_PATH, {recursive: true});
    fs.copyFileSync(cjkFont, path.join(process.env.FONTCONFIG_PATH, cjkName));
  }
}
for (const [source, target] of [
  ['third_party/craft-anything/assets/fonts/JetBrainsMono-Regular.ttf', 'JetBrainsMono-Regular.ttf'],
  ['third_party/stickman-video-director/skills/directing-stickman-videos/assets/fonts/Caveat.ttf', 'Caveat.ttf'],
]) {
  fs.copyFileSync(path.join(rootDir, source), path.join(publicFonts, target));
}

// Copy only the licensed assets used by the films into Remotion's public folder.
const vendorDir = path.join(pipelineDir, 'public', 'vendor');
const assets = {
  'craft/project-website.png': 'third_party/craft-anything/docs/images/project-website.png',
  'craft/make.png': 'third_party/craft-anything/docs/images/make.png',
  'craft/icon.png': 'third_party/craft-anything/assets/app-icon/hicolor/256x256/apps/ai.storyteller.craft-anything.png',
  'stickman/idea-bulb.png': 'third_party/stickman-video-director/skills/directing-stickman-videos/assets/b1/idea-bulb-crayon.png',
  'stickman/clapper.png': 'third_party/stickman-video-director/skills/directing-stickman-videos/assets/b1/clapper-crayon.png',
  'stickman/script.png': 'third_party/stickman-video-director/skills/directing-stickman-videos/assets/b1/script-page-crayon.png',
  'stickman/open-source.png': 'third_party/stickman-video-director/skills/directing-stickman-videos/assets/b1/open-source-crayon.png',
  'stickman/camera.png': 'third_party/stickman-video-director/skills/directing-stickman-videos/assets/b1/camera-handdrawn.png',
  'stickman/calendar.png': 'third_party/stickman-video-director/skills/directing-stickman-videos/assets/b1/calendar-crayon.png',
};
for (const [target, source] of Object.entries(assets)) {
  const destination = path.join(vendorDir, target);
  fs.mkdirSync(path.dirname(destination), {recursive: true});
  fs.copyFileSync(path.join(rootDir, source), destination);
}

// HyperFrames also runs fully offline: hydrate its ignored local GSAP/font/audio assets.
const hyperAssets = path.join(pipelineDir, 'hyperframes-projects', 'standalone', 'assets');
if (fs.existsSync(path.dirname(hyperAssets))) {
  fs.mkdirSync(hyperAssets, {recursive: true});
  fs.copyFileSync(path.join(pipelineDir, 'node_modules', 'gsap', 'dist', 'gsap.min.js'), path.join(hyperAssets, 'gsap.min.js'));
  fs.cpSync(publicFonts, path.join(hyperAssets, 'fonts'), {recursive: true});
  const score = path.join(pipelineDir, 'public', 'audio', 'hyperframes.wav');
  if (fs.existsSync(score)) fs.copyFileSync(score, path.join(hyperAssets, 'audio.wav'));
}

const runtime = {
  chromium: executablePath,
  chromiumArgs: chromium.args,
  ffmpeg,
  ffprobe,
  ldLibraryPath: process.env.LD_LIBRARY_PATH,
  fontconfigPath: process.env.FONTCONFIG_PATH,
  rootDir,
  pipelineDir,
};
fs.writeFileSync(path.join(toolsDir, 'runtime.json'), JSON.stringify(runtime, null, 2));
const shellQuote = (value) => `'${String(value).replaceAll("'", "'\\''")}'`;
const envLines = [
  `export ROOT_DIR=${shellQuote(rootDir)}`,
  `export PATH=${shellQuote(binDir + ':' + rootDir + '/.venv/bin') + ':"$PATH"'}`,
  `export LD_LIBRARY_PATH=${shellQuote(process.env.LD_LIBRARY_PATH)}`,
  `export FONTCONFIG_PATH=${shellQuote(process.env.FONTCONFIG_PATH)}`,
  `export FFMPEG=${shellQuote(ffmpeg)}`,
  `export FFPROBE=${shellQuote(ffprobe)}`,
  `export HYPERFRAMES_FFMPEG_PATH=${shellQuote(ffmpeg)}`,
  `export HYPERFRAMES_FFPROBE_PATH=${shellQuote(ffprobe)}`,
  `export HYPERFRAMES_BROWSER_PATH=${shellQuote(executablePath)}`,
  `export HYPERFRAMES_NO_TELEMETRY=1`,
  `export HYPERFRAMES_SKIP_SKILLS=1`,
  `export DO_NOT_TRACK=1`,
  `export ORT_DISABLE_TELEMETRY=1`,
  `export PIXELLE_VIDEO_ROOT=${shellQuote(path.join(pipelineDir, '.cache', 'pixelle'))}`,
  `export AUTOPILOT_FONT=${shellQuote(path.join(toolsDir, 'fonts', 'NotoSansCJKsc-Bold.otf'))}`,
  '',
];
fs.writeFileSync(path.join(toolsDir, 'env.sh'), envLines.join('\n'));
console.log(JSON.stringify(runtime, null, 2));
