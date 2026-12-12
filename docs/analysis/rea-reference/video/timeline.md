---
videomd: 1
part: timeline
shots: 3
tokens: 435
---

# 时间线

每行一个镜头：`#编号 起-止(秒) | 键 值 | …`。键后带 `~` 的是工具推断，不带的是画面里看得到或直接测得的。
`story` 在叙事里的作用和讲的点 · `seen` 画面里看到的 · `act` 表演（情绪、强度、表情）· `camera` 运镜 · `overlay` 叠加层 · `made~` 制作方式（推断）· `material~` 素材来源（推断）· `remake` 复刻路线 · `flag` 需要复核
某一镜的全部细节在 `video/shots/编号.md`（如 `video/shots/07.md`）。

```videomd-timeline
#01 0.0-2.7 | story 抓注意、用『把创意写成每一帧』直接建立代码即视频的核心概念 | seen 深色网格动态图形开场：左侧是大号中文标题『把创意，写成每一帧』、说明文字和两个代码 API 胶囊标签；右侧三层蓝、绿、珊… | camera 固定 | made~ 代码/模板渲染 93% · 次选 2D 动画 2% | material~ 制作方渲染 | remake 代码渲染 · 段1
#02 2.7-5.5 | story 补信息、解释组件、画面和音频如何在同一帧时间线上协作 | seen 蓝色背景的代码与时间线对照镜头：左侧深色窗口逐行显示 useCurrentFrame、spring 和 Scene 组件… | camera 固定 | made~ 代码/模板渲染 93% · 次选 3D 渲染 3% | material~ 制作方渲染 | remake 代码渲染 · 段1
#03 5.5-8.0 | story 给结论、以一个组件生成多条视频的六格结果收束并证明批量价值 | seen 米白背景的批量输出镜头：上方用等宽大号字展示『1 × COMPONENT → ∞ VIDEOS』，下方六张深色预览卡依次… | camera 固定 | made~ 代码/模板渲染 91% · 次选 屏幕录制/截图 4% | material~ 制作方渲染 | remake 代码渲染 · 段1
```
