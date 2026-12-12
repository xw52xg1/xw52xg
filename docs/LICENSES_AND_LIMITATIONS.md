# 许可证、素材归属与实际限制

核查日期：**2026-12-12**。本文件记录本次实际运行边界，不把“成功编码”扩张解释为上游样片等效、商业授权或用户创意验收。

## 1. 上游代码与内容许可证

| 项目 | 许可证 / 归属要点 | 本次使用边界 |
| --- | --- | --- |
| Craft Anything | `MIT OR Apache-2.0`，仓库含 `NOTICE`。 | 固定 submodule、官方文档截图/图标和 JetBrains Mono。未修改或再发布上游引擎；Drive 只放能力讲解成片，不放源码。 |
| rea-video | Apache-2.0，仓库含 `NOTICE`。 | editable 安装并离线拆片；`VIDEO.md`、JSON、HTML 和帧图属于本次对自制参考片的分析输出。 |
| Remotion | **特殊分层许可证，不是 MIT**。个人、最多 3 名员工的营利组织、非营利组织，以及尚未商业使用的评估可免费；不符合 Free License 条件的营利组织需要 Company License。亦不得把 Remotion 衍生代码作为竞争产品销售/再许可。 | 本次为 Agent 任务中的评估/演示渲染。使用者投入其他主体或商业项目前，应按实际上下文核对 `third_party/remotion/LICENSE.md`。 |
| HyperFrames | Apache-2.0。 | CLI 0.10.36 实际检查、快照和渲染；项目 HTML 为本任务新写。 |
| GSAP 3.15.0 | npm 声明为 **Standard “no charge” license**，不是 MIT；适用条款以 https://gsap.com/standard-license 为准。 | 仅本地 npm 安装并供 HyperFrames 页面离线加载；Drive 不上传 GSAP 源码。 |
| Pixelle-Video | Apache-2.0，仓库含 `NOTICE`。 | 使用上游横屏模板和 Python 服务，外部媒体/LLM/TTS API 均未启用。 |
| Stickman Video Director | MIT；技能内字体、道具和样片另有各自归属。B1 道具附 Lucide 许可；B10 Poppins 字体附 SIL OFL。 | B10 外部工程保留上游动作与源 AAC，中文本地化仅作本地候选；原样片的批准不自动延伸到本片。 |
| Noto CJK / Noto Sans SC | SIL Open Font License 1.1；Noto CJK 来自 `notofonts/noto-cjk`，Regular/Bold 以 Git blob SHA 固定。 | 字幕、故事板和浏览器中文显示；许可正文见 `docs/licenses/Noto-CJK-LICENSE.txt`。 |
| JetBrains Mono / Caveat / Poppins | 各自随上游附带的 SIL OFL 或对应字体许可。 | 只作为视频排版/绘制字体；相关许可保留在仓库与交付说明中。 |

运行时的 Chromium、FFmpeg/FFprobe、Sharp、Canvas 等依赖均留在构建环境，不作为 Drive 交付物再分发。

## 2. 音乐、音效与配音

- `craft.wav`、`rea.wav`、`remotion.wav`、`hyperframes.wav`、`pixelle.wav`、`combined.wav` 由 `scripts/generate_audio.py` 使用 NumPy 振荡器、包络和确定性噪声合成，不含第三方采样，不是曲库音乐，也不是 AI 配音。
- rea-video 自动报告中的“倾向现成曲库配乐”只是无指纹条件下的概率推断；参考片的已知制作事实是以 NumPy 原创合成，已在 `summary.json` 的 `knownSourceCorrections` 显式纠正。
- **例外**：Stickman B10 中文片按上游 `source/README.md` 指示保留 `landscape-warm-v1/source/audio.m4a`。上游 `timeline.json` 记录其为本地合成的原创音乐、同步 Foley 与低室内环境声、无旁白；该 AAC 不是本轮新生成。此次只作本地复刻候选，未额外取得或承诺公开发布/商业使用许可。
- 全部影片没有真人或 TTS 旁白；中文信息通过屏幕标题、图形标签和语义字幕表达。程序只完成音频流、电平、静音区间和解码检查，**未把信号检测称为人工听审**。

## 3. 每个仓库的实际限制

### Craft Anything
- 本机没有源码要求的 Rust ≥1.97 工具链；未进行庞大 Cargo 构建。
- `v0.7.0` GitHub Release 下载会重定向至 `release-assets.githubusercontent.com`，该主机不在沙箱出站白名单，TLS 连接失败。因此没有取得可校验的 AppImage/tarball，也没有伪造 CLI/GUI 运行结果。
- 独立片是基于已固定源码、README、官方截图与图标的 Remotion 能力讲解；Build 需要本机编码 Agent、Deep 二进制模式和可选 fal.ai 均未实跑。

### rea-video
- 使用 tools-only 离线路径；外部 VLM、OCR、ASR、整片 VLM、说话人和 stems 均关闭。三镜由 Agent 实际查看故事板与逐镜联系表后复核，`apply-review` 已合并。
- 首次 YuNet 人脸模型下载遇到 TLS EOF，工具回退 Haar/跳过；本片没有人物，不影响三镜代码渲染判断。
- NumPy 曾对零方差段发出 `invalid value encountered in divide` 警告；属于上游信号统计警告，未阻断输出。
- 初版故事板因 Linux 无 CJK 字体出现方框；安装 Noto CJK 后重新跑完整拆片与复核，最终故事板中文正常。

### Remotion
- 在 2 CPU / 3.8 GiB 环境中使用单并发、SwiftShader/`swangle` 和 `chromeMode: headless-shell`；不是 GPU 生产渲染 benchmark。
- 动态图形代表代码渲染能力，不应称为视频生成模型输出。

### HyperFrames
- `check` 最终 `ok:true`、0 error、layout 0 issue、contrast 81/81；仍保留 3 条“可拆子组合”结构建议和 1 条元数据/小字号提示（22 个 <19px 元素）。主标题与正文可读，未把小标签全部放大以免破坏版式。
- 软件 GL 环境不支持 BeginFrame 快速路径，CLI 自动回退 screenshot capture；240 帧仍在约 15.6s 内完成。

### Pixelle-Video
- 本次只验证固定文案 + 本地视觉 + 原上游 HTML 模板 + `VideoService` 的真实离线链路；四个 2.5s 镜头为静态 HTML 帧硬切，不声称验证了 LLM 写稿、TTS、AI 图像/视频或 ComfyUI。
- 导入时上游提示默认 `config.yaml`/旧默认模板缺失，以及 `fc-list` 命令不存在；显式模板与 Chromium fontconfig 实际工作正常，中文帧已抽帧核实。上游 demuxer 产生非零起始 PTS，最终规格化已显式归零并验证 240 帧。

### Stickman Video Director
- A · Model Engine 的外部图像/视频模型未调用；B1 的 `gpt-image-2` 样片目标也未声称达成。
- 官方 B1 `doctor` 与只读 `workflow` 已运行；正式 B1 `render` 要求真实旁白和用户对预览另行批准，本任务不伪造批准记录。
- 因此独立片改用官方明确支持无旁白的 **B10** 项目本地代码；它是上游暖色“刷手机与晚餐变凉”样片的 720p/24fps 中文本地化，不是新故事。
- Agent 查看了 9 点联系表和全尺寸结尾帧并修复字重、对比度与吊灯穿字；尚未完成上游六项完整原速播放/独立听审、手机端全片复核与用户验收，状态保持 `local_candidate / pending_user_review`。

## 4. 综合片范围

综合片验证的是：真实参考片 → 真实拆片数据 → 数据驱动讲解/Pixelle 镜头 → 多引擎实际片段在 Remotion 中统一总装。它不是“六个仓库共享同一个内部 API”的声称；Craft 与 B10 的具体边界如上。所有嵌入片段均为带源区间标注的节选（并非六支完整原片顺序拼接），均静音后由综合片连续原创配乐覆盖；B10 节选源片 `9.5–15.5s` 以保留结尾 payoff，完整 16 秒中文片独立交付。
