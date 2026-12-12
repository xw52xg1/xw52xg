# TASK_SUMMARY · 2026-12-12

分支：`arena/e920247a-xw52xg`（基于 main 的 `a4002fe5f969861294ef4978cd736b05585632aa`）
用户提示词原文：见 `PROMPTS_AND_BRANCH.md` ｜ 各仓库能力与协作方式：见 `REPO_GUIDE.md`

## 一、完成的任务清单

| # | 任务 | 状态 |
|---|------|------|
| 1 | 克隆 6 个仓库到本分支（craft-anything / rea-video / remotion / hyperframes / Pixelle-Video / stickman-video-director） | ✅ `repos/` 下 6 个浅克隆 |
| 2 | 说明每个仓库单独能做什么 + 组合协作方式 | ✅ `REPO_GUIDE.md`（能力表 + 协作链路图） |
| 3 | 用各个仓库单独生成视频 | ✅ 6 支单仓视频（下表） |
| 4 | 用多个仓库组合生成 1 支视频 | ✅ `combined.mp4`（Remotion 合集，104.8s） |
| 5 | 记录用户提示词与 GitHub 分支 | ✅ `PROMPTS_AND_BRANCH.md` |
| 6 | 汇总完成任务 | ✅ 本文件 |
| 7 | 结果（不含源码）上传 Google Drive，放入以日期命名的大文件夹 `2026-12-12` | ✅ Drive 上传完成 |

## 二、7 支视频成果

| 成片 | 仓库 | 时长 | 生成方式 | 诚实备注 |
|------|------|------|----------|----------|
| `01-remotion.mp4` (sixtools) | remotion-dev/remotion | 10.05s | React 程序化时间轴，headless Chromium 渲染 | 无 |
| `02-hyperframes_demo.mp4` | heygen-com/hyperframes | 10.0s | HTML+GSAP 时间轴 `preview`→`render` | 无 |
| `03-stickman-preview.mp4` | kaomei/stickman-video-director | 13.9s | skill 工作流 B1 手绘风 + autopilot preview | `approve` 独立评审门未过（agent 不能自评），成片以 `pending_independent_review` 状态交付；validate 指纹校验通过 |
| `04-rea-remake.mp4` | JuneYaooo/rea-video | 13.93s | survey→decompose→review→apply-review→code-remake 全链路 | 拆解置信 0.992（code_render 100%）；复刻比对分 0.31–0.43 属工具自定义"quick draft"档；人脸模型下载失败已用 Haar 兜底并披露 |
| `05-pixelle_out.mp4` | ATH-MaaS/Pixelle-Video | 21.76s | fixed 模式离线流水线（无 LLM 调用）+ 竖屏 TTS 中文旁白 | 1080×1920；静态模板跳过图像生成 |
| `06-craft-anything-docs.mp4` | storytold/craft-anything | 12.10s | 沙箱无 Rust（CDN 全被墙），按其引擎规格用文档/截图素材复刻演示 | 明确标注 docs-based 复刻，非引擎真实运行 |
| `combined.mp4` | Remotion 编排其余 6 支 | 104.8s (3141帧) | INTRO + 6×(标题卡+成片) + OUTRO，1280×720@30 | 见下方"合集渲染排障" |

## 三、合集渲染排障记录（Combined）

`<OffthreadVideo>` 多次报 `Compositor error: No frame found at position …`，根因与处置：

1. **素材层**：6 路输入全部重编码为 CFR 30fps / H.264 / GOP≤30 / 无 B 帧（02-hyperframes 与 05-pixelle 原始输出时间戳异常）；SEGS 帧数改为**视频轨精确帧数**（300/300/418/418/652/363，此前用含音频的 format 时长向上取整导致尾帧越界）。
2. **像素层**：05-pixelle 由 1080×1920 缩至 720×1280（组合画面本为 contain 缩放，观感无损），单段缓存需求 2GB→0.9GB。
3. **工具层**：Remotion 4.0.246 → 4.0.549（上游修复多起同类 compositor bug）；显式 `--offthreadvideo-cache-size-in-bytes 2400000000`。
4. **渲染层（决定性）**：整片单进程渲染仍随机触发缓存逐出失败 → 改为 **8 片分段渲染（每片独立进程，缓存/内存压力清零）+ ffmpeg concat 无损拼接**，8/8 片一次成功。
5. **验收**：全片 8 个时间点抽帧 + PIL 像素采样客观比对（intro 暗渐变 / 两张白底线稿 / label4 紫字 / pixelle 紫底黑边 / outro 暗色 / craft 段与源片逐点一致），全部符合。

> 过程教训：工作区图片查看工具在并行读取时出现过"串图"（相同 md5 的文件显示成不同画面），验收最终以 md5 + 像素采样为准。

## 四、环境与依赖（沙箱限制下的自举）

- 预装全无：ffmpeg/浏览器/Rust 均被墙 → 自举 `tools/ffmpeg`(v9) + `tools/ffprobe`、`@sparticuz/chromium` 解包 `/tmp/chromium`、NotoSansSC 字体 9 款（PIL/ffmpeg drawtext 共用）
- Python `.venv`（3.11）：rea-video `[ocr]`、pixelle-video editable、Pillow、imageio-ffmpeg
- 被墙不重试清单：apt / chrome-for-testing / GitHub release / Playwright / jsdelivr / HF 模型 / rustup / edge-tts

## 五、Google Drive 上传

- 目标：硬盘 → `2026-12-12/` 大文件夹（仅结果，无源码）
- 内容：7 支 mp4 + `PROMPTS_AND_BRANCH.md` + `REPO_GUIDE.md` + `TASK_SUMMARY.md` + rea-video 交付物（`VIDEO.md`、`report.html`、`storyboard.jpg`）+ 火柴人接触表 `preview-contact-sheet.png`
