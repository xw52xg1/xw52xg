# 06 · 纸本档案 · 窗中光（档案夹版）

第六轮。用户的原话是"右边不能光文字"，所以这一版的核心不是再加字，而是**让卡纸承载实物**：
从画面里截一小张照片贴上去、贴三枚取色卡、加方章，卡纸下半留给压花与手撕纸片。

## 一、画面结构

暖调棉浆纸上开一个撕口当窗 → 窗后是完整厚涂场景 → 纸面叠压花、金屑、亚麻书脊；
**外侧一张满高的手撕卡纸**（约四分之一宽）→ 卡纸上贴照片、色卡、印章与文字。
卡纸被分成两段：上半"标签区"（排字与贴片），下半"标本区"（压花、金屑、两张手撕纸片）。

## 二、和前两版的差别

| | 04 双语版 | 05 签条版 | 06 档案夹版 |
| --- | --- | --- | --- |
| 右侧宽度 | 约 1/5，纯空纸 | 约 1/5，手撕签条 | **约 1/4**，手撕卡纸 |
| 右栏内容 | 只有文字 | 文字＋线框＋印章 | 文字 ＋ **场景小照片 ＋ 三枚取色卡** ＋ 印章，下半留给压花与纸片 |
| 问题 | 空白 | 只有字，仍有"文字墙"感 | 实物与文字各占一半，卡纸看起来是"用过的" |

## 三、提示词里必须写死的两句

> Along the outer edge runs a pasted card: a cream laid-paper label, full height, about one quarter
> of the width … one strip of striped linen tape crossing it near the top, red thread stitches along
> the torn edge, two small blank paper scraps pasted at an angle near its foot, a pressed petal and
> two crumbs of gold leaf.

> The paper window and the figure stay within the left three quarters; the pasted card keeps its
> length calm and unpainted; the figure never overlaps the card.

无字约束照旧：`no lettering of any kind`。卡纸下方那两片纸片与压花是**出图时就生成**的，
排版层不用再加东西，正好当"标本区"。

## 四、排版层：卡纸当档案卡用

| 元素 | 规格 | 说明 |
| --- | --- | --- |
| 双层墨线框 | 外 2px α0.64 / 内 1px α0.28 | x 1650–2008，y 786–4400，框住整张卡纸 |
| 表头 | 中文 40/14；`PAPER ARCHIVE` 18/5 | 基线 846 / 896 |
| 场景小照片 | 画心 276×330，卡边 12，细线 1，投影 60x8+6+10，旋转 −2.4° | 从该张画的 0.25–0.51 W / 0.16–0.32 H 截取，等于"这张画的一张样片" |
| 中文竖栏 | 150px，步进 214 | 首字顶 1420，中心 x 1829 |
| 方章 | 150×150 | 竖栏末字下 56 |
| 索引 | `NN / 10` 30/6 | 方章下 74 |
| 取色卡 | 三枚 84px 见方，卡边 6，细线 1，旋转 ±1.5° | 颜色由 `palette()` 从该张画面量化取色（排除纸白） |
| 材料行 | 30/2 | y 2952，写这张用到的纸面材料 |
| 脚注 | `第〇一张` 52/6 ＋ `sheet 01 of 10` 22/3 | 上方 3016 处一道细线 |
| 英文侧栏 | 28/5，旋转 90° | x 1688，与竖栏同起 1420 |

## 五、坑（这一轮新踩的）

1. **照片别用 `-resize WxH!` 硬拉**：截取区按画心比例算高度（`ph = pw * 330 / 276`），否则人脸会被压扁。
2. **表头英文别太长**：`PAPER ARCHIVE · VOL. V` 在 358px 宽的卡纸上会出界，改成 `PAPER ARCHIVE`。
3. **材料行 34px 也会出界**，8 个汉字＋间隔在 358px 里正好卡边，降到 30px 才安全。
4. **卡纸下半是出图生成的压花与纸片**，所有文字必须结束在约 3150px 以上，否则会压在花瓣上。
5. 色卡横向排（3×104px）比竖排好：竖向会一路顶到压花。
6. 卡纸左缘在 0.66–0.73 W 之间浮动，版式一律按 1650–2008 走，不出界也不压在撕口上。

## 六、运行

```bash
python3 work/orig5_prompts.py     # 打印 10 条完整提示词
python3 work/orig5_typeset.py     # png688/ + jpg2064/ + manifest.json（含每张色卡 hex）
python3 work/orig5_preview.py     # 总预览
python3 work/orig5_doc.py         # 记录 docx
python3 work/export_skills_prompts.py
```

## 七、验收

- [ ] 十张齐全，688×1536 / 2064×4608 比例误差 0
- [ ] 卡纸上有照片、色卡、方章、竖栏、索引、材料行、脚注，且**都不出框**
- [ ] 标签区结束在压花与纸片之上
- [ ] 图内无任何模型生成的字
- [ ] 照片不糊、不拉伸，投影方向一致（右下）
