# 六仓库协作出片 · Six-Repo Video Forge

在固定分支 `arena/bf2680d3-xw52xg` 中，将六个上游仓库以 **pin 过的 Git submodule** 接入，完成 6 支独立演示片与 1 支 48 秒综合片。统一交付规格为 **1280×720、24fps、H.264 / AAC、中文字幕/屏幕语义文字**；未调用付费生成 API。

> **真实性边界**：rea-video、Remotion、HyperFrames、Pixelle-Video、Stickman Video Director 都运行了各自实际代码或 CLI。Craft Anything 因沙箱网络与 Rust 工具链限制未能启动引擎，其独立片是明确标注的 **Remotion 能力复刻讲解片**，不是 Craft GUI 实录，也不是 Craft 自己渲染的视频。

## 1. 六个仓库单独能做什么？

| 仓库 | 单独能力与定位 | 本次实际使用与独立片 |
| --- | --- | --- |
| [storytold/craft-anything](https://github.com/storytold/craft-anything) | 早期 alpha 的纯 Rust 净室复刻工作台：用 `Study → Build → Check → Ready` 研究网站、应用、游戏或二进制目标；约 320 个 CLI/MCP 工具。Inspect/Check 强调证据，Build 需本机编码 Agent；**不是视频引擎**。 | 审计固定源码、官方界面图和字体；生成 10s `01_craft-anything_clean-room.mp4`。该片是能力复刻，未运行 Rust/GUI。 |
| [JuneYaooo/rea-video](https://github.com/JuneYaooo/rea-video) | 把已有 MP4 逆向为镜头切点、制作方式、运动/音频证据、`VIDEO.md`、`breakdown.json`、HTML 报告和故事板；支持 tools-only 离线流程，也可接 VLM/OCR/ASR。 | editable 安装后真实执行 `decompose → review → apply-review → summary`；Agent 看图复核 3/3 镜，融合置信度 0.925。生成 10s `02_rea-video_breakdown.mp4`。 |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) | 用 React/TypeScript 以帧为单位编写参数化视频，统一组件、数据、视频、字体和音频，输出 MP4/静帧。 | `4.0.549` 实际渲染 8s 参考片、Craft/Rea 讲解片和 48s 综合片；参考片为 `01-reference_remotion.mp4`。 |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | 用 HTML/CSS/JS 与 `data-*` / GSAP 可寻址时间线制作视频；提供 `doctor`、`check`、`snapshot`、`render`，由 Chrome + FFmpeg 编码。 | CLI `0.10.36` + 本地 GSAP `3.15.0`；修复音频 ID 和遮挡后，`check` 0 error、对比度 81/81，通过真实 CLI 输出 10s `04_hyperframes_html-to-mp4.mp4`。 |
| [ATH-MaaS/Pixelle-Video](https://github.com/ATH-MaaS/Pixelle-Video) | 将主题/文案组织为分镜，经 HTML 模板截图、图像/视频/TTS 适配与 FFmpeg 合成自动出片；固定文案和静态模板可完全离线。 | 真实调用 `HTMLFrameGenerator.generate_frame × 4`、`VideoService.create_video_from_image × 4`、`concat_videos + BGM`，输出 10s `05_pixelle-video_html-pipeline.mp4`。 |
| [kaomei/stickman-video-director](https://github.com/kaomei/stickman-video-director) | 火柴人/白板导演技能：A · Model Engine 产出分镜与视频模型提示词/片段；B · Code Engine 本地渲染角色动作、语义字幕、音乐和音效。B10 默认无旁白，以动作和道具状态讲因果。 | 安装 Skill 依赖并通过官方 `doctor`；把 B10 暖色横屏可编辑工程复制到外部目录，做 720p/24fps/中文字体与字幕本地化，实际运行 Pillow/NumPy/FFmpeg 输出 16s `06_stickman-video-director_B10-zh.mp4`。 |

## 2. 协作后能进一步做什么？

单独看，这些工具分别解决“研究软件、看懂视频、写帧代码、写 HTML 动效、跑分镜流水线、导演角色故事”。协作后形成一条可检查、可交接的制作链：

1. **Remotion 生成已知参考片**：先做出 8 秒、3 个硬切镜头的代码视频，作为可验证输入。
2. **rea-video 把参考片变成规格**：检测出 `0–2.667s / 2.667–5.500s / 5.500–8.000s`，Agent 看图复核后输出 `VIDEO.md + JSON + HTML + 故事板`。
3. **下游直接消费真实数据**：Rea 独立片、Pixelle 第 1 镜和综合片均读取本次导出的 `summary.json`；打包时导入，缺失即失败，不用伪造分析结果兜底。
4. **专门工具各做擅长的一段**：Craft 提供配套网页/控制台净室复刻方法；Stickman B10 验证无旁白角色表演与语义字幕；Pixelle 组织模板分镜和混音；HyperFrames 提供无需 React 的可编辑 HTML 镜头。
5. **Remotion 总装真实输出**：48 秒综合片嵌入六支实际 MP4 的**带区间标注节选**，而不是六张静态 Logo；统一连续原创配乐、字幕、封面、数据摘要和交付清单。B10 综合片槽位取 `9.5–15.5s` 以保留放下手机与结尾 payoff，完整 16 秒片单独交付。

真实数据交接为 `Remotion MP4 → rea-video → summary.json / VIDEO.md → Pixelle + Remotion`，六路媒体最终由 `Remotion CombinedFilm` 汇总。Craft 与 B10 在总装中承担已明确标注的能力展示，不伪称它们消费了并未消费的输入。

## 3. 仓库布局

```text
third_party/                    # 六个固定 SHA 的上游 submodule（不上传到 Drive）
pipeline/src/                   # Remotion 组件、真实分析数据导入、48s 总装
pipeline/hyperframes-projects/  # 离线 HTML/GSAP 工程
pipeline/pixelle-projects/      # Pixelle 实际调用清单
pipeline/stickman-projects/     # 外部 B10 中文本地化工程与说明
pipeline/scripts/               # 可寻址浏览器/FFmpeg/字体与 Remotion 渲染
scripts/                        # 配乐、拆片复核、Pixelle、验收与交付脚本
docs/                           # 原始任务、分支、复现、报告、许可证和拆片证据
deliverables/2026-12-12/        # 持久化非源码交付 staging（Git 忽略；Drive 上传源）
```

## 4. 快速复现

环境要求：Linux x86_64、Node ≥22.19、Python 3.11、GitHub CLI（仅用于获取固定 Noto 字体）、约 4 GB 可用内存。所有浏览器渲染保持单并发。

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

逐仓库命令、拆片复核和总装顺序见 [docs/REPRODUCE.md](docs/REPRODUCE.md)。

## 5. 交付与限制

- [原始提示词与 Git 分支](docs/ORIGINAL_PROMPT_AND_BRANCH.md)
- [任务完成报告](docs/TASK_REPORT.md)
- [验收报告与媒体清单](docs/QA_REPORT.md)
- [许可证、素材归属与实际限制](docs/LICENSES_AND_LIMITATIONS.md)
- [Google Drive 非源码交付索引](docs/DRIVE_DELIVERY.md)
- [rea-video 复核后的 VIDEO.md](docs/analysis/rea-reference/VIDEO.md)

Google Drive 只上传 `deliverables/2026-12-12/` 中的非源码结果：MP4、封面/联系表、拆片报告与帧图、音频和说明文档。**不上传 `third_party/`、`pipeline/src`、Node/Python 依赖或任何仓库源码。**
