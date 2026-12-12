# 提示词与分支记录 · PROMPTS & BRANCH

- **日期（UTC）**：2026-12-12
- **GitHub 仓库**：`xw52xg1/xw52xg`
- **工作分支**：`arena/b8f0d56f-xw52xg`（基于 `main` 的 `a4002fe5f969861294ef4978cd736b05585632aa`）
- **执行环境**：Arena.ai Agent Mode 沙箱（Linux x86_64，2 核 / 3.8GB，Node 22 / Python 3.11，离线白名单：github.com / codeload / api.github.com / registry.npmjs.org / pypi.org / files.pythonhosted.org）

---

## 1. 用户原始提示词（原文记录）

> 帮我把下面仓库直接 fork 或者克隆到你的分支，https://github.com/storytold/craft-anything ，https://github.com/JuneYaooo/rea-video ，https://github.com/remotion-dev/remotion ，https://github.com/heygen-com/hyperframes ，https://github.com/ATH-MaaS/Pixelle-Video ，https://github.com/kaomei/stickman-video-director 先告诉我每一个仓库单独能干什么事情，以及相互协作的话又能进一步干什么，然后根据这些安装的单独的仓库和技能生成一个视频，然后再这几个的仓库合起来生成一个视频，最后记录我的提示词以及 GitHub 分支，总结你完成了什么任务，最后把复刻的结果不要上传源码只上传结果以及相关结果都上传硬盘，新建一个日期的大文件夹存放，不要冲突了，提醒其他分支时间戳命名

---

## 2. 执行过程中使用的关键提示词 / 命令记录

### 2.1 克隆（浅克隆到当前分支工作区 `repos/`）

```bash
git clone --depth 1 https://github.com/storytold/craft-anything.git
git clone --depth 1 https://github.com/JuneYaooo/rea-video.git
git clone --depth 1 https://github.com/remotion-dev/remotion.git
git clone --depth 1 https://github.com/heygen-com/hyperframes.git
git clone --depth 1 https://github.com/ATH-MaaS/Pixelle-Video.git
git clone --depth 1 https://github.com/kaomei/stickman-video-director.git
```

### 2.2 各仓库"单独生成一个视频"的实际执行命令

| # | 仓库 | 关键命令 / 路径 | 产物 |
|---|------|----------------|------|
| 01 | craft-anything | 无 Rust 工具链、Release 资产域名 `objects.githubusercontent.com` 被墙 → 用仓库自带官方截图 `docs/images/*.png` + ffmpeg Ken Burns 制作能力展示片 | `results/01_craft-anything.mp4` (10.5s) |
| 02 | rea-video | `pip install -e repos/rea-video`；`rea-video decompose sample.mp4 --no-vlm --no-ocr --no-stems --no-moments --lang en`；再用其 `report.html / storyboard.jpg` 制作展示片 | `results/02_rea-video.mp4` (10s) |
| 03 | remotion | `npm i remotion @remotion/cli react react-dom`；自写 `src/Main.tsx`（210 帧 / 30fps / 1280×720）；`npx remotion render src/index.ts Main out/remotion-demo.mp4 --browser-executable=/tmp/chromium --gl=swangle` | `results/03_remotion.mp4` (7s) |
| 04 | hyperframes | `npx hyperframes init demo-hyperframes --example warm-grain --non-interactive --skip-skills`；GSAP CDN→本地化；`HYPERFRAMES_BROWSER_PATH=/tmp/chromium HYPERFRAMES_FFMPEG_PATH=... npx hyperframes render -f 24 -w 1 --quality draft` | `results/04_hyperframes.mp4` (10s) |
| 05 | Pixelle-Video | `pip install -e repos/Pixelle-Video`；用其 `VideoService`（`create_video_from_image → concat_videos → add_bgm`）+ 自带 `bgm/default.mp3` 离线合成 | `results/05_pixelle-video.mp4` (13.6s) |
| 06 | stickman-video-director | `npm ci`（skill 运行时）；为示例项目补 `motion` 元数据过运动门控；`autopilot.mjs validate → preview → approve --visual-review review.json → render`（完整 B1 门控流程） | `results/06_stickman-video-director.mp4` (16.4s，含旁白) |

### 2.3 合集视频

```bash
# 6 段统一 1280x720@30fps(yuv420p/aac) + 6 张标题卡（PIL 生成）
ffmpeg -f concat -safe 0 -i combined_list.txt -c copy results/combined_6repos.mp4
```

- 产物：`results/combined_6repos.mp4`（82.6s，标题卡 + 六段，5.6MB）

### 2.4 沙箱环境适配（离线关键决策）

- **ffmpeg/ffprobe**：`@ffmpeg-installer/ffmpeg` + `@ffprobe-installer/ffprobe`（npm），后换用 pixelle 依赖中的 `imageio-ffmpeg`（ffmpeg 9.0.2，含 libx264）。
- **无头浏览器**：Google Chrome 下载源（storage.googleapis.com / cdn.playwright.dev）被墙 → 使用 npm 包 `@sparticuz/chromium`（Chromium 158 二进制随包分发），手动解压 `al2023.tar.br` 系统库并设 `LD_LIBRARY_PATH`；供 Remotion（`--browser-executable`）、HyperFrames（`HYPERFRAMES_BROWSER_PATH`）、rea-video 报告截图（puppeteer-core）共用。
- **TTS / LLM / 图像生成 API**：全部离线不可用 → stickman 用自带 `narration.m4a`，Pixelle 走离线合成半流程，rea-video 关闭 VLM/OCR/分轨。

---

## 3. 分支与上传

- 本分支：`arena/b8f0d56f-xw52xg`
- **Google 硬盘（Drive）结果文件夹**：`复刻结果_2026-12-12_041500`（日期 + 时间戳，避免与其他分支冲突）
- ⚠️ **提醒其他分支**：上传/新建文件夹时一律采用「日期 + 时间戳」命名（如 `复刻结果_YYYY-MM-DD_HHMMSS`），防止多分支并发上传互相覆盖或混杂。
