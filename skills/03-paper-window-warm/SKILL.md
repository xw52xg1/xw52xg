# SKILL 03｜纸本档案 · 窗中光（暖调厚涂）

**一句话**：在纸上撕出一个窗口，窗后是完整绘制的场景（歌剧院包厢、茶室、石室、云海、壁炉、工坊……），
纸层压在最前并带投影；人物是"细线 + 水彩 + 关键部位水粉塑形"，暖调、有纵深、有体积。

- 结果：`results/20261212_V3O2/`（云盘 `06-纸本档案-窗中光10张_20261212`）
- 提示词：`skills/prompts/round3-paper-window/`
- 定位：用户说 round2 "不如复刻那套好看" 之后的第二修，也是目前"好看 + 原创"平衡最好的一套

## 何时用

- 想要复古拼贴那种厚度与氛围，但不能用那套元素时——这是默认首选。
- 需要"一张图有一个世界"的纵深，而不是平贴的标本页。

## 共用提示词（HEAD 摘要，逐字见 `_shared.txt`）

```
One standalone mixed-media archive painting, extremely tall narrow vertical composition (roughly 43:96).
Own visual language — a paper archive with a cut window, not a newspaper scrapbook: ground of warm oat
cotton-rag paper; a torn-open window in the paper reveals a fully painted scene behind it, which gives
real depth; the paper layers sit in front with soft cast shadows; translucent vellum pockets holding
pressed specimens; crumbs of gold leaf; a linen-bound spine with visible stitching down one edge;
small colour swatch strips and a blind-embossed hairline border; a faint frottage of woodgrain; one
small square paper seal stamped with a single Chinese character.
Typography is limited to one tiny typeset line in wide letterspacing (such as "PLATE 03 / NOTE 07")
plus that single seal — nothing else: no newspaper mastheads, no headlines, no columns of small print,
no slogans, no postage stamps, no wax seals, no polaroids, no pocket watches, no cursive handwriting.
Rendering must be warm, rich and luminous rather than pale: cream and oat paper against deep umber
shadow, one saturated colour story per sheet, directional warm light with soft falloff, painterly depth
and clear tonal contrast.
The figure is anime fan illustration in Genshin Impact style, drawn with a fine ink line, translucent
watercolor wash and soft opaque gouache modelling over the face, hands and key fabric folds… painted
inside the paper window and close to the front paper layer.
```

## 变量轴

| 槽位 | 取值 |
| --- | --- |
| 角色 | 芙宁娜 / 娜维娅 / 钟离 / 甘雨 / 阿蕾奇诺 / 玛薇卡 / 心海 / 绫华 / 纳西妲 / 那维莱特 |
| 纸窗后的场景 | 歌剧包厢＋海 / 午后茶室 / 夜晚石室 / 云上露台 / 壁炉书房 / 锻造庭院 / 水下神殿 / 雪夜茶屋 / 玻璃温室 / 雨窗书房 |
| 色调 | 琥珀＋靛 / 蜜色 / 青铜 / 云蓝 / 烬红 / 熔橙 / 水青 / 雪蓝 / 苔绿 / 靛青 |
| 编号 | `PLATE nn / NOTE nn`（自造，逐条列在 docx） |

## 负向约束

同 SKILL 02，另加"不要发飘：必须给到深褐暗部与方向光"。

## 出图规格

688×1536 + 2064×4608（q97、4:4:4）；原生 839–843 × 1866–1875，裁切 ≤3px。

## 验收清单

- [ ] 纸窗形状、朝向、开口位置十张不重复（椭圆 / 纵长 / 不规则 / 窄缝）
- [ ] 窗外场景能读懂（不是模糊色块）
- [ ] 人物受光方向与窗外光源一致
- [ ] 编号不出乱码

## 英文口径（重要）

只用 `PLATE nn / NOTE nn`。参考帖的 `The Daily Chronicle`、`Good News Today`、`Art for a Quieter World.`、
`To the Brighter Tomorrow.` 等一律不用；round1 里那句 `A brighter day for a kinder world` 属于参考帖文案，
后续各轮都不再出现。`work/orig2_prompts.py` 的 `audit()` 会自动搜这些串。
