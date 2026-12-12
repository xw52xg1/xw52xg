# 05 · 纸本档案 · 窗中光（签条版）

第五轮。仍然是"自有风格"，落点是**把右侧那条留白做成一条真正的签条**。
上一版（04）为了放中文竖栏，在图右侧留了一条空纸，出图后那条纸是纯平的，
整张右半边显得"光着"。这一版把空纸换成**贴上去的手撕标签**，再加一层排版"设计层"。

## 一、画面结构（一句话）

暖调棉浆纸上开一个撕口当窗 → 窗后是完整厚涂场景 → 纸面上叠压花、金屑、亚麻书脊；
**外侧一条满高手撕签条**（帘纹、麻布胶带、红线、脚边压花），文字全部排在签条上。

## 二、这版的关键改动

| | 04 双语版 | 05 签条版 |
| --- | --- | --- |
| 右侧 | 空纸，约 1/5 宽，无任何道具 | 手撕签条：毛边带纤维、帘纹、上端麻布胶带、边沿四针红线、脚边压花两点金屑、撕口投影 |
| 排版 | 中文 96px 竖栏 + 小英文 + 方章 + 索引 | 中文 **190px**（步进 282）竖栏 + 英文 30px 侧栏 + 方章 180 + 索引 + 圆印 + 材料行 + 脚注 |
| 纸面 | 无 | 签条上双层墨线外框 + 表头「纸本档案 / PAPER ARCHIVE · VOL. IV」+ 两处细分隔线 |
| 问题 | 右半边空洞 | 从顶到底都有内容：表头—标题—方章—索引—圆印—材料行—脚注 |

## 三、提示词里必须写死的一句

> Along the outer edge runs a pasted paper slip: a cream laid-paper label, full height, about one
> fifth of the width, laid over the painting with a crisp shadow under its hand-torn deckled edge;
> visible paper fibres, faint horizontal chain lines, one strip of striped linen tape crossing it
> near the top, four stitches of red thread along the torn edge, a small pressed petal and two gold
> crumbs at its foot. The slip is a designed band of quiet texture with generous unpainted space in
> its middle — never a bare flat rectangle.

以及仍然保留的无字约束：

> The paper and the slip must carry no lettering of any kind — no headlines, no labels, no numbers,
> no stamps, no seal, no signature, no watermark.

最后一句 `the figure never overlaps the slip` 很重要，否则人物会压到签条上，文字没地方放。

## 四、排版层规格（2064×4608 基准）

| 元素 | 字体 | 规格 | 位置 |
| --- | --- | --- | --- |
| 签条墨线双框 | — | 外框 2px α0.66；内框 1px α0.30（内缩 12） | x 1650–2008，y 762–4172 |
| 表头「纸本档案」 | NotoSerifCJKsc | 44px，字距 16 | 居中 x 1876，基线 806 |
| 表头英文 | DejaVuSans | 20px，字距 6，`PAPER ARCHIVE · VOL. IV` | 居中，基线 866 |
| 中文竖栏 | NotoSerifCJKsc | **190px，步进 282** | 首字顶 1080，中心 x 1876 |
| 英文侧栏 | DejaVuSans | 30px，字距 5，旋转 90° | x 1690，y 1080 |
| 朱红方章 | NotoSerifCJKsc 0.72 | 180×180 | 竖栏末字下 60 |
| 索引 | DejaVuSans | 32px，字距 7，`NN / 10` | 方章下 78 |
| 圆印 | — | 双圈 r172 / r154，朱红 α0.44，字 132px α0.40 | 中心 (1830, 3260) |
| 材料行 | NotoSerifCJKsc | 36px，字距 4 | 居中，y 3520 |
| 脚注 | NotoSerifCJKsc 54 / DejaVuSans 24 | `第〇一张` + `sheet 01 of 10` | y 3760 / 3826，上方 3700 处分隔线 |

颜色：正文 `#2b2419`，纸印 `#a6332b` / 反白 `#f4ead8`，线 `rgba(84,66,46,·)`，圆印 `rgba(166,51,43,·)`。

## 五、运行

```bash
python3 work/orig4_prompts.py     # 打印 10 条完整提示词（喂给生图）
python3 work/orig4_typeset.py     # 生成 png688/ + jpg2064/ + manifest.json
python3 work/orig4_preview.py     # 总预览
python3 work/orig4_doc.py         # 记录 docx
python3 work/export_skills_prompts.py   # 提示词回写 skills/prompts/
```

## 六、坑

1. **别把"左右居中"套在整张画布上**：签条只占右侧 1/5，材料行/脚注要按 `X_CN` 居中，
   按 2064/2 居中会跑到人物脸上（这一版第一跑就踩了）。
2. 4 字标题（如「雷先于心」）比方章位置比 5 字低 282px，圆印与材料行用固定 y，
   不要跟着标题走，否则十张的版式不齐。
3. `〇` 在 Noto Serif CJK 里是个空心圆，`第〇一张` 看着像"第◯一张"，这是有意的档案写法。
4. 小字号（<20px）在 688 版里会糊成灰线，材料行的英文副行因此删掉了，只留中文。
5. 生成图里签条宽度在 0.66–0.74 W 之间浮动，排版一律按 0.80–0.97 W 的固定位置走，十张才齐。

## 七、验收

- [ ] 十张齐全，688×1536 与 2064×4608 比例误差 0
- [ ] 签条从顶到底都有元素（表头 / 标题 / 方章 / 索引 / 圆印 / 材料行 / 脚注）
- [ ] 中文竖栏不压撕口、不压压花
- [ ] 图内无任何模型生成的字
- [ ] 英文侧栏方向一致（统一旋转 90°，从下往上读）
