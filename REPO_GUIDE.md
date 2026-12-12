# 六仓库能力说明与协作方案 · 2026-12-12

## 一、每个仓库单独能干什么

### 1. storytold/craft-anything（ArtCraft）
**一句话**：看清任意网站 / 应用 / 游戏是怎么做的，再让 AI 给你造一个自己的版本。
- 纯 Rust 的"净室复刻"引擎：把目标指给它，它用真实的检查工具（反汇编、网络、字符串、截图对比）研究原作，让编码 agent 新建一个项目，再逐项比对原作与复刻结果并反复收敛。
- 输出：可运行的复刻项目 + 相似度检查清单（每个页面有多像、还差什么）。
- 定位：**逆向 → 复刻**工程工具，不直接产视频。

### 2. JuneYaooo/rea-video
**一句话**：逆向拆解一条视频是怎么做出来的。
- 逐镜头判断：实拍 / AI 生成 / 3D 渲染 / 2D 动画 / 代码模板渲染 / 录屏 / 定格……；标出后期包装层（逐句字幕、花字、贴纸、音效卡点）、真实素材、声音来源（人声/BGM/音效、BPM）。
- 输出标准的 **VIDEO.md 拆片包**（timeline / rhythm / sound / packaging / 复刻方案），外加 `code-remake` 离线代码复刻草稿；配 VLM 或能看图的 agent 做看图复核。
- 定位：**分析 → 复刻计划**，是整条工作流的"输入端"。

### 3. remotion-dev/remotion
**一句话**：用 React 组件写视频，程序化渲染成 MP4。
- 把视频当成代码：`<Composition>` 声明时长/分辨率，组件里用 hooks 做动画，支持导入任意素材片段（OffthreadVideo）、批量渲染、数据驱动视频。
- 定位：**代码 → 视频**的通用渲染底座，最适合做片头片尾、动态图形、拼装合成。

### 4. heygen-com/hyperframes
**一句话**：写 HTML，渲染视频，为 Agent 而生的开源 AI 视频编辑器。
- 用 HTML + GSAP 时间轴描述画面（`data-composition` / `data-start` / clip），CLI 一键 `render` 成 MP4；有 blocks 目录、lint、音频对齐/响度工具、预览 Studio。
- 定位：**网页技术 → 视频**，比 Remotion 更贴近"设计稿即视频"，适合 UI 演示、字幕动效、社交媒体短片。

### 5. ATH-MaaS/Pixelle-Video
**一句话**：输入一个主题，全自动产出短视频。
- 流水线：写文案 → 生成配图/视频 → TTS 解说 → 加 BGM → 合成；带 WebUI、模板库（1080×1920/1920×1080）、静态模板（免图像生成）、资产库流水线、ComfyUI/直连 API 两种媒体后端。
- 定位：**主题 → 成片**的一键式内容工厂，适合批量口播/知识类短视频。

### 6. kaomei/stickman-video-director
**一句话**：发一条消息，拿回一部火柴人成片。
- Agent Skill：20 种风格（极简手绘、白板、像素剧场、希腊神话、动感 meme……），A 模型引擎（出分镜与视频模型提示词）+ B 代码引擎（本地 FFmpeg 出配音、字幕、音效混音的成片，B3/B7/B9 零 API 纯代码）。
- 内置：姿态图集、音频库（BGM/SFX/环境音）、严格的 validate/preview/approve/render 门禁与验收模板。
- 定位：**选题 → 风格化动画成片**，无脸频道的量产工具。

## 二、相互协作能进一步干什么

```
            ┌──────────────── rea-video（逆向）────────────────┐
            │  拆解参考片 → VIDEO.md（节奏/声音/包装/复刻方案）  │
            └──────┬───────────────────────────────┬───────────┘
                   │ 复刻计划                       │ 复刻计划
        ┌──────────▼──────────┐          ┌─────────▼──────────┐
        │ remotion（代码复刻） │          │ hyperframes（HTML）│
        │ 按 rhythm.md 重写镜头│          │ 按 packaging 层还原 │
        └──────────┬──────────┘          └─────────┬──────────┘
                   │                                │
        ┌──────────▼────────────────────────────────▼─────────┐
        │ stickman（风格化动画段落）＋ pixelle（口播/图解段落）  │
        └──────────────────────┬──────────────────────────────┘
                               │ 六段素材
                    ┌──────────▼──────────┐
                    │ remotion 拼装合集    │ → 片头/标签卡/片尾 + OffthreadVideo
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │ craft-anything       │ 反向闭环：把参考网站也复刻成可运行工程
                    └─────────────────────┘
```

协作增益（本次实验逐条验证）：
1. **rea-video → 其它所有工具**：它输出的 `video/rhythm.md`（切点/关键帧）和 `packaging/subtitles.srt` 就是给 Remotion/HyperFrames 的施工图；VIDEO.md 原话建议"参考 HyperFrames、Remotion 写代码重做"。
2. **remotion = 总装车间**：本次合集（片头、每支视频的标签卡、片尾、6 段视频按时间线拼接）就是 Remotion `OffthreadVideo` 完成的——这正是 rea-video 建议的协作方式。
3. **hyperframes ↔ remotion**：HTML/GSAP 描述的画面可先在 hyperframes 快速迭代，再把同一视觉用 Remotion 组件化做批量/数据驱动版本，反之 Remotion 的设计稿也可作为 hyperframes 的 HTML 参考。
4. **pixelle ↔ stickman**：pixelle 负责"口播+图解"竖屏段落，stickman 负责"手绘动画"横屏段落——同一主题两种质感，混剪成一支内容丰富的成片。
5. **craft-anything 闭环**：rea-video 告诉你参考片怎么做的 → craft-anything 把参考网站/应用照此复刻成工程 → 再用 remotion/hyperframes 把复刻过程录制成片。
6. **声音协作**：stickman 的音频库（BGM/SFX/环境音）可直接供给 pixelle/hyperframes 的 `bgm_path`/audio 轨，避免各工具重复找素材。

## 三、本次实验产出（6 支单片 + 1 支合集）

| # | 视频 | 生成工具/仓库 | 时长 | 说明 |
|---|------|--------------|------|------|
| 1 | sixtools | remotion | 10.1s | React 合成渲染（标题→六卡→协作横幅） |
| 2 | hyperframes_demo | hyperframes | 10.0s | HTML+GSAP → MP4（代码窗/进度条） |
| 3 | preview | stickman B1 | 13.9s | 火柴人手绘风，旁白+字幕+BGM+SFX |
| 4 | remake | rea-video code-remake | 13.9s | 对视频 3 的离线代码复刻草稿（对齐时间线） |
| 5 | pixelle_out | Pixelle-Video | 21.8s | 竖屏静态模板流水线（文案→排版→TTS→BGM） |
| 6 | craft-anything-docs | ffmpeg（仓库素材） | 12.1s | craft-anything 无法执行时的文档说明片 |
| 7 | combined | remotion 总装 | ~105s | 片头+6 段标签卡+6 段视频+片尾 |

详细限制与复核记录见 `TASK_SUMMARY.md`。
