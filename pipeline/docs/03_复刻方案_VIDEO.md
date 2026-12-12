# VIDEO.md · 本片复刻说明

> 格式参考 rea-video 的 `VIDEO.md`：分层，按需读取。
> 适用对象：想用别的引擎（Remotion / HyperFrames / 剪映 / 别的模型）重做这三支片的人或 Agent。

## L1 · 成片清单

| 文件 | 比例 | 时长 | 帧率 | 分辨率 | 旁白 |
|---|---|---|---|---|---|
| `filmA_16x9.mp4` | 16:9 | 31.7s | 30 | 1920×1080 | 女声·voice-00 |
| `filmA_9x16.mp4` | 9:16 | 31.7s | 30 | 1080×1920 | 同上 |
| `filmB_16x9.mp4` | 16:9 | 54.0s | 30 | 1920×1080 | 女声·voice-00 |
| `filmB_9x16.mp4` | 9:16 | 54.0s | 30 | 1080×1920 | 同上 |
| `filmC_16x9.mp4` | 16:9 | 33.6s | 30 | 1920×1080 | 男声·voice-01 |
| `filmC_9x16.mp4` | 9:16 | 33.6s | 30 | 1080×1920 | 同上 |

## L2 · 制作方式判定（每个镜头）

| 影片 | 段落 | 制作方式 | 复刻手段 |
|---|---|---|---|
| A | 开场 / 收束 | 代码生成（2D 线稿 + 粒子） | PIL 逐帧绘制，`stickman()` + 哈希粒子 |
| A | 主题 / 分层 / 成本 | 代码生成（图表/卡片） | 版式模板 + 弹簧入场 |
| B | 六仓库全景 | 代码生成（卡片网格） | 网格 + 每卡"能力签名"小图 |
| B | 六个分镜 | 代码生成（图解） | 专用场景函数 |
| C | 音频/频谱 | 代码生成 + **真实音频数据** | RMS 包络 + FFT 频段 |
| C | 双比例 | 代码生成（版式对比） | 两套独立排版 |

> 结论：三条片 **100% 由代码渲染**，没有使用任何实拍素材、也没有调用视频生成模型。
> 唯一的外部输入是三条 TTS 中文旁白（人声合成），其余（画面、BGM、字幕、转场）全部本地确定性生成。

## L3 · 版式与视觉规范

- 画布：16:9 = 1920×1080；9:16 = 1080×1920
- 安全区：水平 5.5% 边距；正文底部预留 23.5%（字幕带）
- 字阶：大标题 64–74 / 段落 34–40 / 正文 24–28 / 注释 17–22
- 字体：Noto Sans SC（Regular / Bold / Black），拉丁数字配 DM Sans Bold
- 底色：`#0D111B → #07090E` 竖向渐变 + 极淡径向色温 + 96px 网格 + 暗角 0.8 + 颗粒
- 强调色：青 `#4CD7F6` / 紫 `#8B7BF7` / 琥珀 `#FFC247` / 薄荷 `#6BE3A2` / 玫瑰 `#FF7A9E` / 蓝 `#5EA0FF`
- 动效：默认 `easeOutCubic`（0.5–0.9s）；入场用欠阻尼弹簧 `spring(d=9,f=15)`；场景间 0.4s 交叉淡入
- 字幕：单行、居中偏左、左侧 5px 强调条、深色底板 62% 不透明度、关键词着琥珀色

## L4 · 音频规范

- 旁白：TTS 中文，句级对齐（`align.py`：字符权重估算 + 吸附真实停顿）
- BGM：`make_music.py` 纯合成，8 段和弦循环，低通铺底，音量压到 0.16
- 混音：`amix` → `loudnorm I=-16 TP=-1.5 LRA=11` → 48kHz
- 字幕与语音同步误差：句末边界吸附 ±1.1s 内的真实静音中心

## L5 · 若要换成 Remotion 复刻

1. 每个 `scenes.py` 里的场景函数 → 一个 `<Sequence>` + 一个组件；
2. `progress(t, start, dur)` → `interpolate(frame, [s*fps, (s+d)*fps], [0,1])`；
3. `spring()` → `spring({frame, fps, config:{damping:9, stiffness:80}})`；
4. 字体用 `@remotion/google-fonts/NotoSansSC`；
5. 字幕用 `timeline_*.json` 生成 `<Sequence from={start*fps} durationInFrames={...}>`；
6. 音频用 `<Audio src={mixed.wav} />`。

## L6 · 若要换成 HyperFrames 复刻

1. 把 `vkit.py` 的设计令牌直接写成 CSS 变量；
2. 每个场景 = 一个 `.scene` 区块，用 `data-start` / `data-duration` 寻址；
3. `waveform()` → `<canvas>` + `requestAnimationFrame` 按 `window.__timeline` 时间取值；
4. `stickman()` → 内联 SVG，用 CSS 变量控制关节角度；
5. 用 `npx hyperframes render` 出 MP4，逐帧确定性一致。
