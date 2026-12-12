---
videomd: 1
name: remotion
description: 一支 8 秒三镜的 Remotion 能力演示，以『概念 → 同帧时间线 → 批量输出』解释代码生成视频的价值。 制作方式（推断）：代码/模板渲染 100%
source:
  file: remotion.mp4
  sha256: de617571dc0261fbbaab08716bcf06073eadd67db1595964f287e6e1707bc668
  duration: 8.0
  size: 1280x720
  fps: 24.0
  aspect: '16:9'
shots: 3
lang: zh
made_mix:
  code_render: 1.0
confidence: 0.925
readers:
- tools
- agent
open_questions: 2
generator:
  name: rea-video
  version: 0.1.0
---

# remotion.mp4

**结论**（推断）：代码/模板渲染 100%；声音：BGM 120.2BPM（待确认，倾向现成曲库配乐） + 可能的音效 1 处（信号候选，待确认）
**讲什么**：一支 8 秒三镜的 Remotion 能力演示，以『概念 → 同帧时间线 → 批量输出』解释代码生成视频的价值。
**叙事线**：#01 抓注意 → #02 补信息 → #03 给结论
**制作方式**（推断，按时长）：代码/模板渲染 100%
**复刻**：代码渲染/录屏 3 镜 → 1 个代码工程

## 下一步

- 复刻：生成、拼接和验收由 Capsule Cinema 负责。`rea-video remake <本目录>` 会交给它，能自动做的先做掉，其余原片占位；`remake/status.md` 逐镜写了还要做什么。拿到新镜头写进 `remake/mine.json` 再跑一次
- 代码渲染镜头建议让编程能力强的模型（如 Claude Opus 5.5 及以上、Gemini 4 系列）按 `video/rhythm.md` 的节奏和关键帧写代码重做，可以参考 HyperFrames、Remotion；`rea-video code-remake <本目录>` 只出粒子 / 数据可视化这类画面的快速草稿

## 不确定点

- 声音没有 AI 听过（复核只看了画面）：人声是真人还是 TTS 是按波形推断的；音效是从混音里按突然变响的点找的，人声的爆破音、配乐的鼓点也可能被算进去。可以在「声音」里试听分轨和每处音效核对
- 背景音乐来源待确认：更像现成曲库配乐（60%），确认方法见「声音」

## 地图

先读本页；要细节时只打开需要的文件。每行是 `路径 | 约 token | 里面有什么 · 什么时候读`，路径相对本目录。

```videomd-map
video/timeline.md | 449 | 时间线：一行一个镜头 · 想知道某段讲什么、哪镜要复核、某镜怎么做
video/content.md | 174 | 内容与结构 · 要讲什么、叙事线、结构时间轴、台词
video/cast.md | 210 | 角色、场景与道具 · 做角色参考图、写首帧提示词
video/sound.md | 427 | 声音 · 人声、BGM、音效、节拍和来源
video/rhythm.md | 142 | 节奏与关键帧 · 切点和转场的时间、镜头长度、画面变化曲线、每镜关键帧
video/remake.md | 2665 | 复刻方案 · 生成单元、拍摄场次、代码合成、要准备的真实素材、表演与情绪
video/shots/*.md | 602 | 逐镜细节，token 是每个文件的平均值 · 核实某一镜：看得到的、推断和依据、提示词、帧图
breakdown.json | 14902 | 完整原始数据 · 程序读取；模型一般不用打开
shots/ | - | 每镜的联系表和首尾帧 · 看图核实
storyboard.jpg | - | 全片故事板 · 一眼看全片
sfx/ | - | 每处音效的试听片段 · 找同款音效
frames/ | - | 画面场景：每场景原尺寸帧、画上去那一层的抠图和采样点、测量值 · 复刻代码渲染画面
audio.png | - | 声音波形和节拍图 · 看节奏
```

## 读法

- 每行一个镜头：`#编号 起-止(秒) | 键 值 | …`。键后带 `~` 的是工具推断，不带的是画面里看得到或直接测得的。
- `story` 在叙事里的作用和讲的点 · `seen` 画面里看到的 · `act` 表演（情绪、强度、表情）· `camera` 运镜 · `overlay` 叠加层 · `made~` 制作方式（推断）· `material~` 素材来源（推断）· `remake` 复刻路线 · `flag` 需要复核
- 某一镜的全部细节在 `video/shots/编号.md`（如 `video/shots/07.md`）。
- 「看到的」可以对着截图核实；「推断」是工具和看图模型的判断，依据写在每镜文件的「判断依据」里，两者对不上时以截图为准。
