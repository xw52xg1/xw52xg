# SKILL 02｜纸本档案 · 淡彩压印

**一句话**：把"纸与档案"留在画面里，但换掉复古拼贴的整套签名配方——棉浆纸、硫酸纸压片、金箔碎、索引卡、
缝线、活版压印框、单字纸印；人物是细墨线 + 透明水彩薄涂。语气高调、干净、安静。

- 结果：`results/20261212_V3O/`（云盘 `05-纸本档案-自有风格10张_20261212`）
- 提示词：`skills/prompts/round2-paper-archive-watercolor/`
- 定位：为规避"被当成抄袭某位画师"而建立的第一套自有系统

## 何时用

- 想保留纸感与手作气，但不能再出现报纸、邮票、火漆、宝丽来、怀表这一整套（那是 round1 的识别符号）。
- 适合清透、留白多、偏"标本页"的排版。

## 共用提示词（HEAD 摘要，逐字见 `_shared.txt`）

```
One standalone original mixed-media archive-sheet artwork, extremely tall narrow vertical composition
(roughly 43:96). Original visual system, not a vintage newspaper scrapbook: ground of thick cotton-rag
paper; overlapping trimmed rectangular paper panels, slightly rotated on a quiet grid, edges cut clean
with only a few feathered fibrous deckles; translucent tracing-paper pockets holding pressed botanical
specimens and thin fragments of gold leaf; pale ruled index cards with hand-stamped archive numbers;
a visible linen saddle-stitch thread running down one edge; a blind letterpress debossed hairline
border; soft watercolor blooms and faint tide-stain rings; a strip of natural linen and a sliver of
pale woodgrain veneer; one small square paper seal stamped with a single Chinese character.
Typography is limited to two elements only: a very small, widely letterspaced sans-serif archive line
(such as "ARCHIVE 07 / SPECIMEN 03") and that single character seal. No newspaper mastheads, no
headlines, no postage stamps, no wax seals, no polaroid photos, no pocket watches, no French
handwriting. Palette high-key and quiet: moon white, mist grey-green, rattan yellow, indigo, warm
ivory paper, with a single cinnabar accent; flat soft daylight, no heavy sepia staining, no vignette.
The character is anime fan illustration in Genshin Impact style, drawn as a fine ink line with
translucent watercolor wash, visible linework, pigment pooling softly at the edges, a few small opaque
gouache accents, pasted as the topmost layer.
```

## 变量轴

| 槽位 | 取值 |
| --- | --- |
| 角色 | 芙宁娜 / 娜维娅 / 钟离 / 甘雨 / 阿蕾奇诺 / 玛薇卡 / 心海 / 绫华 / 纳西妲 / 那维莱特 |
| 纸面收藏物 | 海玻璃与贝壳、黄铜齿轮、岩片、清心花、黑羽与红线、编织布、海图、和纸与银箔、压叶标本、水纹图 |
| 单字纸印 | 潮 藤 岩 露 烬 焰 汐 雪 芽 渊 |
| 编号 | `ARCHIVE nn / SPECIMEN nn`（自造，非参考帖文案） |

## 负向约束

- 禁：报纸报头、密排小字栏、邮票邮戳、火漆、宝丽来、怀表、花体手写、标语
- 禁：做旧黄化、强暗角（这一套要"高调"）

## 教训（用户反馈）

这一套被评价"不如复刻那套好看"：整体偏灰、平贴、缺纵深、人物没有体积。若要沿用，必须补：
纸窗纵深、暖调暗部、脸部占比提到 1/5、关键部位不透明塑形——见 SKILL 03。

## 出图规格

688×1536 + 2064×4608（q97、4:4:4）；原生 838–841 × 1871–1877，裁切 ≤4px。

## 验收清单

- [ ] 纸面主色只有一个月白基调 + 一个主色
- [ ] 人脸 ≥ 画幅 1/6，眼睛可读
- [ ] 索引卡编号不出乱码（`ARCHIVE`/`SPECIMEN` 偶有字母粘连）
- [ ] 缝线只出现在一侧，不四边围框
