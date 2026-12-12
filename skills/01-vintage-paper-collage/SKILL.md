# SKILL 01｜复古纸艺拼贴（参考帖复刻）

**一句话**：竖幅 43:96 的旧纸拼贴壁纸——奶油/茶染纸、手撕毛边、老报纸报头、邮票邮戳、火漆、怀表、宝丽来小照，
人物作为最上层"剪贴照片"压在上面，茶褐色调 + 一个克制主色。

- 结果：`results/20261212_V3R/`（云盘 `04-01复古纸艺帖-复刻10张_20261212`）
- 提示词：`skills/prompts/round1-vintage-paper-collage/01.txt … 10.txt`（完整逐字），`_shared.txt`（共用段）
- 出处：2026-12-12 按用户给的 01 复古纸艺帖原片 2 张复刻

## 何时用

- 想要"旧纸、报纸、印章、手写体"的复古拼贴质感，且明确是**风格复刻/内部比对**。
- 不要用于对外发布：这一轮的版式与部分英文（如 `A brighter day for a kinder world`）直接来自参考帖，
  属于他人作品的识别性表达。

## 共用提示词（HEAD）

```
One standalone vintage paper-craft scrapbook collage wallpaper, extremely tall narrow vertical
composition (roughly 43:96). Anime fan illustration in Genshin Impact style of …

[逐张角色段]

The collage world around them: layered cream and tea-stained sepia paper sheets with torn ragged
deckled edges; a cut-out antique newspaper with the serif masthead "…" and columns of tiny illegible
print; aged letter paper with faint handwritten cursive; postage stamps with postmark cancellation
circles; a deep red wax seal; an antique pocket-watch face; printed botanical plates; pressed dried
flowers and eucalyptus sprigs; swatches of plaid tweed and cream lace; silver filigree corners; two
small white-bordered photo prints clipped with brass clips. A short hand-lettered line reads "…".
Palette: ivory, ecru, sepia, walnut brown, faded ink, one restrained accent.
```

## 共用收尾（TAIL）

```
Painterly rendering, fine paper grain and slight print misregistration over everything, soft layered
paper shadows, gentle vignette, shallow depth. Full bleed to all edges, no outer frame, no UI,
no watermark, no signature, no duplicated figure.
```

## 变量轴（逐张改的四个槽）

| 槽位 | 取值示例 |
| --- | --- |
| 角色与服装 | 芙宁娜（靛蓝舞台外套 / 白蕾丝）、娜维娅（棕格纹裙 / 宽檐帽）…… |
| 姿态与取景 | 坐姿托腮正面、膝上半身、倚桌、回眸过肩 |
| 纸面主道具 | 节目单、茶单、账簿、电报、赛马卡、旧年鉴 |
| 主色与那句手写 | 靛蓝 / 香槟金 / 深紫 / 樱粉 / 深海蓝 / 丁香紫 / 朱红 / 鎏金 / 冰蓝 / 朱砂 |

## 负向约束

- 不用现代字体、UI、二维码、水印、签名
- 人物不要全身站姿统一（十张至少有坐、站、倚三种）
- 不要让纸框四边围成相框（只做局部压边）

## 出图规格

688×1536 基线；3× Lanczos → 2064×4608 JPEG q97 / 4:4:4；原生 838–841 × 1870–1875，裁切 ≤6px。

## 验收清单

- [ ] 十张版式互不重复（报头压顶 / 三角茶单 / 竖条报纸 / 上部神签 / 俯身推牌 / 图版墙 / 年鉴雪景 / 账簿铺顶 / 节目单纵贯 / 正面近身）
- [ ] 人脸高度 12%–20%
- [ ] 纸纹理与套印错位在人物之上，统一质感
- [ ] 无乱码英文报头（放大到 100% 检查）

## 已知风险

模型会把报头文字写出错字或假英文；发布前必须放大逐字检查。文案含参考帖原句时不可对外使用。
