# 提示词与分支记录 · 2026-12-12 六仓库视频复刻实验

## GitHub 分支

- 仓库：`xw52xg1/xw52xg`
- 分支：`arena/e920247a-xw52xg`（从 `main` 的 `a4002fe5f969861294ef4978cd736b05585632aa` 分出）
- 所有克隆的 6 个上游仓库位于 `repos/`（仅本地工作区，未推送源码）

## 用户原始提示词（逐字记录）

> 帮我把下面仓库直接fork或者克隆到你的分支，
> https://github.com/storytold/craft-anything
> https://github.com/JuneYaooo/rea-video，https://github.com/remotion-dev/remotion，
> https://github.com/heygen-com/hyperframes，https://github.com/ATH-MaaS/Pixelle-Video，
> https://github.com/kaomei/stickman-video-director
> 先告诉我每一个仓库单独能干什么事情，以及相互协作的话又能进一步干什么，
> 然后根据这些安装的单独的仓库和技能生成一个视频，然后再这几个的仓库合起来生成一个视频，
> 最后记录我的提示词以及GitHub分支，总结你完成了什么任务，
> 最后把复刻的结果不要上传源码只上传结果以及相关结果都上传硬盘，新建一个日期的大文件夹存放

## 我执行任务用到的关键提示词 / 参数（工作记录）

### 1. 环境（沙箱网络仅允许 npm / PyPI / GitHub 源码）
- `pip install imageio-ffmpeg`（静态 ffmpeg）+ `npm i @ffprobe-installer/ffprobe @ffmpeg-installer/ffmpeg`
- `npm i @sparticuz/chromium puppeteer-core`（npm 内置 Chromium 158，替代被网络策略阻断的 Chrome CDN）
- `pip install --user brotli` 后手动解压 `al2023.tar.br` → `/tmp/chromium-libs/lib`（补 libnss4/libnspr4）
- 中文字体：`npm i @expo-google-fonts/noto-sans-sc` → `~/.fonts` + `/tmp/fonts`

### 2. Remotion（视频 1 + 合集）
- 合成主题：`六大开源视频工具 · 各自独奏 · 协作合奏 —— 一次复刻实验`
- 渲染命令：
  `npx remotion render SixTools out/sixtools.mp4 --browser-executable=/tmp/chromium --gl=swangle`

### 3. HyperFrames（视频 2）
- `npx hyperframes init demo`，手写 `index.html`（GSAP 时间轴 + data-composition 标记）
- 环境变量：`HYPERFRAMES_BROWSER_PATH=/tmp/chromium`、`HYPERFRAMES_FFMPEG_PATH`、`HYPERFRAMES_FFPROBE_PATH`
- 渲染：`npx hyperframes render . -o ../out/hyperframes_demo.mp4`
- 合成文案：`写 HTML，渲染视频 / 为 Agent 而生的开源 AI 视频编辑器 · heygen-com/hyperframes`

### 4. Stickman Video Director（视频 3，B1 极简手绘风）
- 旁白（voice-00，英文）：
  > "Six tools, one agent, one branch. Each one made its own video. Stickman Director draws every stroke by hand. Then all six combined into one film."
- 字幕 = 上述 4 句（按旁白时长比例对齐）
- 场景大字：`6 TOOLS. / 1 AGENT. 1 BRANCH.` → `OWN VIDEO.` → `EVERY STROKE, BY HAND.` → `ONE FILM. / ALL SIX TOGETHER`
- 配乐：音频库 `bgm-easy-lemon`（CC-BY-4.0）+ 环境音床 `fridge-drone`，SFX pop ×2
- 流程：`autopilot.mjs init → validate → preview → (frame review) → render 门禁`（详见总结中的限制说明）

### 5. rea-video（视频 4 = 拆解 + code-remake）
- `rea-video survey preview.mp4 --no-vlm`（agent 看图回答切镜/关键帧）→ `decompose --no-vlm --no-stems --no-asr --lang zh`
- `rea-video review → 填 review_answers.json → apply-review --by arena-agent`（3/3 镜头看图复核并入）
- `rea-video code-remake` → `code/remake.mp4`（工具自带的离线快速草稿，时间线对齐 13.93s）

### 6. Pixelle-Video（视频 5，竖屏 1080×1920）
- 固定文案（split_mode=line，5 段，voice-01 中文）：
  1. 大家好，这是 Pixelle-Video 的全自动流水线。
  2. 输入一个主题，它就能自动写文案、排版画面。
  3. 静态模板跳过图像生成，直接渲染字幕卡片。
  4. 合成语音和背景音乐后，一键输出竖屏短视频。
  5. 六个开源仓库的复刻实验，到此合流。
- 运行参数：`mode=fixed, title=Pixelle-Video 全自动流水线, frame_template=1080x1920/static_default.html, bgm=bgm/default.mp3`
- 离线补丁（沙箱无外网）：TTS shim（edge-tts 被网络阻断 → 喂本地旁白）、frame_html 指定 `PIXELLE_BROWSER=/tmp/chromium`、背景图换 data URI

### 7. Craft Anything（视频 6）
- 无法执行：纯 Rust 引擎，沙箱无 cargo/rustup（static.rust-lang.org 被阻断），GitHub Release 资产域名也被阻断
- 因此按仓库 README/文档截图（`docs/images/*.png`）用 ffmpeg zoompan+xfade+drawtext 制作说明性短片，片内已注明限制

### 8. 合集（Remotion 拼装）
- `Combined` 合成：片头 → 每支视频前 2s 标签卡（工具名+仓库名）→ 6 支视频顺序播放 → 片尾「协作，能走多远？」
- 时间轴：INTRO 150f + 6×(标签 60f + 视频 300/300/418/418/652/363f) + OUTRO 180f = 3141f ≈ 104.8s @30fps 1280×720
- 首次整片渲染反复报 `Compositor error: No frame found at position …`（OffthreadVideo 缓存逐出，3.8GB 小内存触发），处置链：
  1. 六路素材统一重编码 CFR30/H.264/GOP30/无 B 帧；SEGS 帧数改为视频轨精确值（01→300、05→652，原按含音频时长 ceil 导致尾帧越界）
  2. 05-pixelle 1080×1920 → 720×1280（contain 观感不变，单段缓存 2GB→0.9GB）
  3. Remotion 4.0.246 → 4.0.549；`--offthreadvideo-cache-size-in-bytes 2400000000`
  4. **最终方案：分 8 片渲染（每片独立进程，`--frames=a-b`）+ ffmpeg concat 无损拼接**，8/8 一次成功：
     `npx remotion render Combined shards/0000-0399.mp4 --browser-executable=/tmp/chromium --gl=swangle --frames=0-399 --offthreadvideo-cache-size-in-bytes 2400000000`
     `ffmpeg -f concat -safe 0 -i list.txt -c copy out/combined.mp4`
- 验收：8 个时间点抽帧 + PIL 像素采样比对，全部符合（图片查看工具曾出现并行读取串图，以 md5+像素为准）

## 语音注册
- voice-00（英文旁白，stickman 用）、voice-01（中文旁白，Pixelle 用）——用户跳过试音，系统自动分配
