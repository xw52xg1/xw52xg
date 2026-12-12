# 任务总结 · SUMMARY（2026-12-12）

分支：`arena/b8f0d56f-xw52xg` ｜ 仓库：`xw52xg1/xw52xg`

---

## 一、每个仓库单独能干什么

| 仓库 | 定位 | 单独能力 | 本次离线可运行性 |
|------|------|----------|------------------|
| **storytold/craft-anything**（ArtCraft） | Rust 编写的"逆向复刻引擎" | 🔍 检查任意网站/桌面应用/手游（320 个 CLI/MCP 工具，无需 AI）→ 🛠️ 让编码 agent 以干净室方式重建同类项目 → ✅ 三档屏宽逐页比对、自检打分、迭代收敛 → 🤖 全程可被 agent 驱动 | ❌ 沙箱无 Rust 工具链（crates.io 也不在白名单），GitHub Release 二进制域名被墙 → 本片用其官方截图制作能力展示片 |
| **JuneYaooo/rea-video** | 视频逆向拆解器 | 对任意视频逐镜头判定：实拍 / AI 生成 / 代码渲染 / 混合；输出 `VIDEO.md`（给 AI 分层读的拆片包）+ `report.html/PDF`（给人读的报告）+ 分镜条、抽帧、"画上去的层"；还能出复刻方案（plan）、代码渲染镜头的 `code-remake` 工程 | ✅ 核心 decompose 离线可跑（无 VLM 时按像素统计判定，置信度受限） |
| **remotion-dev/remotion** | React 视频框架 | 用 React 组件写动画/视频，逐帧确定性渲染成 MP4；支持批量渲染、Lambda 分布式、设计系统化视频生产 | ✅ npm 安装 + 自备 Chromium 渲染成功 |
| **heygen-com/hyperframes** | HeyGen 开源"HTML 视频引擎" | 写 HTML/CSS/JS + 可 seek 动画 → 确定性 MP4；CLI 全家桶（init/lint/check/render/diff/measure/...），agent skills 生态，Studio 可视化编辑 | ✅ init 脚手架 + warm-grain 示例离线渲染成功（GSAP 由 CDN 改为本地文件） |
| **ATH-MaaS/Pixelle-Video** | 一句话成片流水线 | 输入主题 → AI 写文案 → AI 配图/视频 → TTS 配音 → 加 BGM → 一键合成；WebUI + 模块化（ComfyUI/RunningHub/直连 API、数字人、图生视频、动作迁移） | ⚠️ LLM/图像/TTS 需 API（离线不可用）→ 本次运行其**合成半流程** `VideoService`（image→clip、concat、add_bgm，使用其自带 BGM） |
| **kaomei/stickman-video-director** | 火柴人视频导演（agent 技能） | 一条消息 → 剧本/分镜/配音/字幕/音效 → 成片；20 种风格；B 引擎本地 FFmpeg 自动成片（B3/B7/B9 零 API），带完整 validate/preview/approve/render 质量门控 | ✅ 完整走通 B1 风格官方示例：校验 → 预览 → 独立审阅批准 → 全片渲染（16.4s 带旁白） |

## 二、相互协作能进一步干什么

1. **逆向 → 重建闭环**：`rea-video` 拆解参考片（VIDEO.md 复刻方案）→ `craft-anything` 按方案/参考研究并重建交互产品 → `remotion` 或 `hyperframes` 把复刻方案里的动效/字幕段落代码化渲染。
2. **HTML 双引擎接力**：`hyperframes`（HTML→MP4，块市场、字幕/图表/转场块）做主体剪辑，`remotion`（React→MP4）做复杂数据驱动图形，输出统一进合成层。
3. **成片工业化**：`Pixelle-Video` 负责选题→文案→配图→配音→BGM 的内容流水线；`stickman-video-director` 补"火柴人/白板"风格的零 API 解说片段；两者产物统一规格后拼接。
4. **质量门控协作**：任何一段成片丢给 `rea-video` 反向验收（是否达成参考片的镜头结构），把报告回喂给 `craft-anything` 的 Check 阶段做收敛，形成"生成→逆向→比对→再生成"的自动迭代。
5. **agent 技能层**：四者都提供 skill/MCP 形态（craft-anything 320 工具、rea-video 插件、hyperframes skills、stickman skill），可在同一 agent 会话里串成"脚本→分镜→渲染→拆解验收"的全流程。

## 三、本次完成的任务清单

- [x] 6 个仓库浅克隆到当前分支工作区（`repos/`，约 3.5GB 源码不入 Git，见 .gitignore）
- [x] 逐一调研并用中文说明各仓库独立能力与协作潜力（见上表）
- [x] 离线环境搭建：ffmpeg 9（libx264）、无头 Chromium 158（npm 分发 + 手动库路径）、两个 Python venv、Node 运行时
- [x] **单独生成 6 个视频**（每个仓库一段）：
  - `01_craft-anything.mp4` 10.5s（官方截图展示片，引擎不可执行已注明）
  - `02_rea-video.mp4` 10s（真实 decompose 产物展示：report/storyboard/verdict）
  - `03_remotion.mp4` 7s（Remotion 代码渲染）
  - `04_hyperframes.mp4` 10s（HyperFrames warm-grain 组合渲染）
  - `05_pixelle-video.mp4` 13.6s（Pixelle VideoService 合成 + 自带 BGM）
  - `06_stickman-video-director.mp4` 16.4s（B1 官方示例全门控渲染，含旁白）
- [x] **合集视频**：`combined_6repos.mp4` 82.6s（6 张标题卡 + 6 段，统一 720p30，5.6MB）
- [x] 记录用户提示词与 GitHub 分支：`PROMPTS_AND_BRANCH.md`
- [x] 结果上传 Google 硬盘：文件夹 `复刻结果_2026-12-12_041500`（仅结果，不含源码）
- [x] ⚠️ 提醒其他分支：一律用「日期+时间戳」命名文件夹，避免冲突

## 四、产物清单（results/）

```
results/
├── 01_craft-anything.mp4               10.5s  2.1MB
├── 02_rea-video.mp4                    10.0s  0.8MB
├── 03_remotion.mp4                      7.0s  1.1MB
├── 04_hyperframes.mp4                  10.0s  0.2MB
├── 05_pixelle-video.mp4                13.6s  0.4MB
├── 06_stickman-video-director.mp4      16.4s  0.7MB（含英文旁白）
├── combined_6repos.mp4                 82.6s  5.6MB（标题卡+六段合集）
├── PROMPTS_AND_BRANCH.md                     提示词与分支记录
└── SUMMARY.md                                本总结
```

## 五、已知限制（诚实说明）

1. **craft-anything 引擎未实际运行**：沙箱无 Rust 工具链、Release 二进制 CDN 不在网络白名单；其视频为官方截图展示片，画面均来自该仓库 `docs/images/`。
2. **rea-video 无 VLM**：判定基于像素统计（code_render 86%），未启用 Gemini 等多模态模型。
3. **Pixelle-Video 只跑合成半流程**：文案/配图/TTS 的云端 API 离线不可用，使用固定文案卡片 + 自带 BGM。
4. **stickman 交付状态**：全片渲染成功（film.mp4），但工具内部的 `delivery_ready` 还需第二轮 film 级独立审阅（本次审阅了 preview 级并批准了全片渲染）。
5. 所有视频均为 720p30 H.264，兼顾 Drive 上传体积与预览兼容性。
