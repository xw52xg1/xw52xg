# 可复现命令台账

所有命令从仓库根目录 `/home/user/xw52xg` 执行；路径写入脚本时使用相对仓库根目录解析，迁移目录后无需改源码。资源约束为 2 CPU / 约 3.8 GiB，Remotion 与 HyperFrames 均保持单 worker/低内存方式。

## 0. 固定源码、安装与离线运行时

```bash
git submodule update --init --depth 1
python3 -m venv .venv
.venv/bin/pip install -e ./third_party/rea-video -e ./third_party/Pixelle-Video
(cd pipeline && npm ci --ignore-scripts)
npm install --prefix third_party/stickman-video-director/skills/directing-stickman-videos \
  --ignore-scripts --no-package-lock --no-audit --no-fund

bash scripts/fetch_cjk_fonts.sh
.venv/bin/python scripts/generate_audio.py
node pipeline/scripts/setup-runtime.mjs
source .tools/env.sh
```

`fetch_cjk_fonts.sh` 验证 Noto 官方 Git blob SHA；`setup-runtime.mjs` 准备 FFmpeg 9.0.2、AL2023 Chromium 共享库、Chromium、Remotion/HyperFrames 本地字体、GSAP 和授权 vendor 素材。无需 Google Fonts、遥测或付费 API。

## 1. Remotion：参考片

```bash
node pipeline/scripts/render-remotion.mjs StandaloneRemotion
cp pipeline/out/01-reference_remotion.mp4 pipeline/public/clips/remotion.mp4
```

输出：1280×720、24fps、192 帧、8.000s、H.264/AAC。

## 2. rea-video：真实离线拆片 + Agent 看图复核

```bash
rm -rf pipeline/.cache/rea/reference
rea-video decompose pipeline/public/clips/remotion.mp4 \
  -o pipeline/.cache/rea/reference --lang zh \
  --no-vlm --no-whole --no-ocr --no-packaging --no-stems \
  --no-asr --no-speakers --no-moments --no-survey
rea-video review pipeline/.cache/rea/reference
# Agent 已先查看 storyboard.jpg 与 shots/shot_00{1,2,3}.jpg；
# scripts/review_reference.py 写入逐镜观察并调用真实 apply-review。
.venv/bin/python scripts/review_reference.py
rea-video summary pipeline/.cache/rea/reference/breakdown.json
.venv/bin/python scripts/export_rea_analysis.py
```

`export_rea_analysis.py` 拒绝导出未满 3/3 复核的结果。它将真实摘要写入 `pipeline/public/analysis/summary.json`，将证据持久化到 `docs/analysis/rea-reference/` 和 `deliverables/2026-12-12/analysis/rea-reference/`。

## 3. Remotion：Craft 能力片 + rea-video 数据片

```bash
node pipeline/scripts/render-remotion.mjs StandaloneCraft StandaloneRea
cp pipeline/out/01_craft-anything_clean-room.mp4 pipeline/public/clips/craft.mp4
cp pipeline/out/02_rea-video_breakdown.mp4 pipeline/public/clips/rea.mp4
```

**Craft 限制**：这两条由 Remotion 渲染。Craft Rust 引擎未在本沙箱运行；其片段使用上游官方截图、图标和已审计功能数据，并在画面页脚注明 `CAPABILITY RECREATION · NOT GUI CAPTURE · NOT A VIDEO ENGINE`。

## 4. HyperFrames：HTML/GSAP 可寻址时间线

```bash
cd pipeline
npx hyperframes doctor --json
npx hyperframes check hyperframes-projects/standalone --json
npx hyperframes snapshot hyperframes-projects/standalone --at 1.2,4.2,7.6
npx hyperframes render hyperframes-projects/standalone \
  --fps 24 --quality standard --low-memory-mode \
  --output out/04_hyperframes_html-to-mp4.mp4
cp out/04_hyperframes_html-to-mp4.mp4 public/clips/hyperframes.mp4
cd ..
```

首次 `check` 拦截了无 `id` 音频（会静音）和卡片遮挡；修复后 `ok:true`、0 error、layout 0 issue、contrast 81/81。保留的非阻塞建议见 `docs/evidence/hyperframes-check.json`。

## 5. Pixelle-Video：真实模板与合成服务

```bash
source .tools/env.sh
.venv/bin/python scripts/render_pixelle.py
```

脚本将沙箱 Chromium 路径注入 `HTMLFrameGenerator` 子类，其余模板替换、截图与视频服务均调用上游实现：

- `HTMLFrameGenerator.generate_frame()` × 4（原模板 `1920x1080/image_wide_darktech.html`）
- `VideoService.create_video_from_image(fps=24)` × 4
- `VideoService.concat_videos(method="demuxer", bgm_path=原创配乐, bgm_mode="once")`
- 最后做 1920×1080 → 1280×720 缩放、`setpts/asetpts=PTS-STARTPTS` 时间戳归零，并以 `volume=2.0` 精确补偿上游将 BGM 与静音画面轨等权 `amix` 造成的 6 dB 衰减；严格得到 240 帧。
- 六条本轮原创配乐在 PCM 阶段归一到平均 `-22.5 dBFS`；稀疏编曲允许安全增益但保留峰值余量，不做动态压限。

未调用 LLM、TTS、ComfyUI 或外部图像/视频 API。实际调用和 SHA 记录在 `pipeline/pixelle-projects/standalone/run-manifest.json`。

## 6. Stickman Video Director：B10 外部本地化工程

```bash
source .tools/env.sh
node third_party/stickman-video-director/skills/directing-stickman-videos/scripts/autopilot.mjs doctor --style B1
node third_party/stickman-video-director/skills/directing-stickman-videos/scripts/autopilot.mjs workflow --style B1 --ratio 16:9
.venv/bin/python pipeline/stickman-projects/b10-warm-zh/build_landscape.py \
  --output "$PWD/pipeline/out/06_stickman-video-director_B10-zh.mp4"
cp pipeline/out/06_stickman-video-director_B10-zh.mp4 pipeline/public/clips/stickman.mp4
```

B10 不使用 B1 manifest renderer，而按技能文档运行其项目本地 Python/Pillow/NumPy/FFmpeg 工程。这里复制上游 `assets/b10/landscape-warm-v1/source/` 到外部目录后改编：1920×1080/60fps → 1280×720/24fps，英文字幕 → 中文语义字幕，Poppins → Noto Sans CJK SC Bold，调整顶部遮罩和吊灯位置；保留原动作 cue 和上游 `audio.m4a`。

它是**上游暖色样片的中文本地化复刻候选**，不是新故事、B1 等效生成或用户已验收样片；不伪造 `approve` / `accept` 记录。

## 7. 封面、48 秒综合片与验收

```bash
(cd pipeline && npm run typecheck)
.venv/bin/python scripts/make_covers.py
node pipeline/scripts/render-remotion.mjs CombinedFilm CombinedCover
.venv/bin/python scripts/make_covers.py
.venv/bin/python scripts/verify_and_stage.py
```

综合片 `CombinedFilm` 为 1152 帧 / 48.000s，嵌入六个 `public/clips/*.mp4` 的实际视频流节选，窗口右上角标明源区间/原片长度，统一使用 `combined.wav` 并静音嵌入音轨。B10 取源片 `9.5–15.5s`，包含放下手机、端起饭碗和结尾 payoff；完整 16 秒独立片另附。`verify_and_stage.py` 执行 ffprobe、全解码、音频电平、单文件大小、SHA256、联系表和非源码 staging 检查。
