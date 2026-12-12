# SKILL 04｜纸本档案 · 窗中光（双语版：中英排版）

**一句话**：沿用 SKILL 03 的纸窗与暖调厚涂，但**图内一个字都不许有**——在纸面外侧留出空白边，
出图后用真实字体排上中文竖栏、英文侧栏、朱红单字纸印与 `nn / 10` 索引。中英都清楚、可校对、可替换。

- 结果：`results/20261212_V3O3/`（云盘 `07-纸本档案-双语版10张_20261212`）
- 提示词：`skills/prompts/round4-paper-window-bilingual/`
- 定位：需要"有中文有英文"时的标准做法；也是唯一能保证中文不出乱码的方案

## 为什么图内不留字

模型渲染中文字形极易崩坏（笔画粘连、造字），英文长句也常拼错。把文字交回排版层之后：
中文用真正的思源宋体、英文用真正的无衬线，字号字距可控，改文案只需改一行数据，不用重出图。

## 共用提示词（HEAD 关键差异）

```
… ground of warm oat cotton-rag paper; a torn-open window in the paper reveals a fully painted scene
behind it … faint frottage of woodgrain.
The paper must carry no lettering of any kind — no headlines, no labels, no numbers, no stamps,
no seal, no signature, no watermark; keep one quiet margin of plain paper along the outer edge, about
one fifth of the width, free of props and gold leaf, reserved as empty space.
… warm, rich and luminous … fine ink line, translucent watercolor wash and soft opaque gouache
modelling over the face, hands and key fabric folds …
```

收尾段：`Half-body or knee-up framing, face about one fifth of the frame height … Leave the reserved
margin clean and empty.`

## 排版规格（在 2064×4608 上排，再降采样到 688）

| 元素 | 字体 | 字号 | 颜色 | 位置 |
| --- | --- | --- | --- | --- |
| 中文竖栏 | NotoSerifCJKsc-Regular | 96 | `#2b2419` | 右侧留白，中心 x≈1935，首字 y≈700，字距 116 |
| 英文侧栏（旋转 90° 竖排） | DejaVuSans | 27，字距 6 | `#3b3128` | x≈1792，与中文同起 y≈700 |
| 纸印 | NotoSerifCJKsc | 0.72×印面 | 字 `#f4ead8`，底 `#a6332b` | 中文末字下方 +40，印面 128×128 |
| 索引 | DejaVuSans | 26，字距 4 | `#4a3f33` | 纸印下方 +60，`nn / 10` |

实现：`work/orig3_typeset.py`（先 3× 放大到 2064 宽，再叠加文字，最后 JPEG q97 / 4:4:4 并降采样出 688 PNG）。

## 文案槽（可整套替换，十张的对应关系）

| # | 角色 | 中文竖栏 | 英文侧栏 | 纸印 |
| --- | --- | --- | --- | --- |
| 01 | 胡桃 | 灯下无旧事 | nothing under the lantern is old | 灯 |
| 02 | 刻晴 | 雷先于心 | thunder arrives before the thought | 雷 |
| 03 | 雷电将军 | 永恒一瞬 | eternity takes only a moment | 恒 |
| 04 | 八重神子 | 签上无真言 | the fortune never tells the truth | 签 |
| 05 | 夜兰 | 骰子比人真 | the dice are more honest than we are | 骰 |
| 06 | 申鹤 | 雪不问来路 | snow never asks where you came from | 雪 |
| 07 | 凝光 | 金亦有记性 | gold remembers every hand | 金 |
| 08 | 优菈 | 霜长过誓言 | frost outlasts every vow | 霜 |
| 09 | 神里绫人 | 茶凉得正好 | the tea cools at exactly the right moment | 茶 |
| 10 | 提纳里 | 叶各有其名 | every leaf keeps its own name | 叶 |

文案全部自写，不复用参考帖英文，也不与 round1–3 重复。

## 出图与生产节奏

- 单轮最多生成 10 张；本套第 10 张（提纳里）因触顶顺延到下一轮补。
- 排版不重出图，改文案/换角色也不影响已出的图。
- 出图时给到"外侧留白约五分之一"的指令，实测十张都自动把留白放在右侧，正好统一排版位置。

## 验收清单

- [ ] 图内真的一字不剩（放大检查是否有残留标签）
- [ ] 中文竖栏字序、字形正确（思源宋体，无需人工修字）
- [ ] 英文旋转方向一致（自上而下），字距舒展
- [ ] 纸印朱红不压住人物、索引在印下方
- [ ] 十张文字块起止 y 值一致，系列感成立

## 审核提示

涉及"酒""赌桌""暴露姿态"的描述最容易被拦截；改写成"蓝玻璃瓶/纸牌/高领长外套"等中性词即可。本套 05 号曾被拦一次。
