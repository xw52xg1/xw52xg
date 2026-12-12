# skills｜原神壁纸「纸本档案」系列提示词库（六轮）

每一轮跑过的图像提示词都归档在这里，按轮次分目录，`prompts/<round>/<序号>.txt` 是可直接复制使用的完整提示词，
`_shared.txt` 是该轮的共用系统段与收尾约束段。SKILL.md 说明这一轮的风格、变量轴、负向约束、出图规格与验收要点。

命名约定：`round1` … `round6` 对应云盘的 `04-`、`05-`、`06-`、`07-`、`08-`、`09-` 目录，也对应分支里的 `results/20261212_V3R`、`V3O`、`V3O2`、`V3O3`、`V3O4`、`V3O5`。

| 轮次 | Skill | 风格一句话 | 结果目录 | 文字 |
| --- | --- | --- | --- | --- |
| round1 | [01-vintage-paper-collage](01-vintage-paper-collage/SKILL.md) | 旧报纸/邮票/火漆的复古纸艺拼贴（参考帖复刻） | `results/20261212_V3R` | 图内英文报头与手写句（**含参考帖文案，勿再用于发布**） |
| round2 | [02-paper-archive-watercolor](02-paper-archive-watercolor/SKILL.md) | 棉浆纸＋硫酸纸压片的淡彩档案页 | `results/20261212_V3O` | 图内 `ARCHIVE nn / SPECIMEN nn` |
| round3 | [03-paper-window-warm](03-paper-window-warm/SKILL.md) | 撕开纸窗见场景，暖调厚涂 | `results/20261212_V3O2` | 图内 `PLATE nn / NOTE nn` |
| round4 | [04-paper-window-bilingual](04-paper-window-bilingual/SKILL.md) | 纸窗＋图内无字，后期排中文竖栏＋英文侧栏＋朱印 | `results/20261212_V3O3` | 全部后期排版（中英可控） |
| round5 | [05-paper-window-slip](05-paper-window-slip/SKILL.md) | 纸窗＋右侧**手撕签条**，签条上双层墨线框、大竖栏、方章、圆印、材料行 | `results/20261212_V3O4` | 全部后期排版（中英可控） |
| round6 | [06-paper-window-file](06-paper-window-file/SKILL.md) | 卡纸加宽到 1/4，当**档案卡**用：贴场景小照片、取色卡、方章、竖栏，下半留压花纸片 | `results/20261212_V3O5` | 全部后期排版（中英可控） |

## 全局出图规格（各轮一致）

- 画幅：43:96，极窄长屏；成品 688×1536（真实尺寸 PNG）＋ 3 倍重采样 2064×4608（JPEG q97、4:4:4）。
- 生成：一张一次调用，纯文生图；不把参考原片作为图生图或风格迁移输入。
- 裁切：模型原生尺寸接近 43:96，只做 ≤30px 的居中裁切，不拉伸、不补边。
- 人物：半身到膝上，脸占画幅约 1/5，眼睛在壁纸尺寸下可读。
- 统一负向：无外框、无 UI、无水印、无签名、不重复人物、不做九宫格。

## 复用时的注意事项

1. **版权**：角色与世界观属米哈游；这些是 AI 同人，不冒充官方、不宣称商用授权。round1 还额外借用了参考帖的版式与文案，只适合内部比对，不建议对外发布。
2. **单轮出图上限**：一次会话最多 10 张生成，超过就分批。
3. **中文字形**：模型渲染中文极易崩坏，需要中英文时走 round4/round5 的做法——图内留白、后期用真实字体排版。
4. **别只放字**：右栏全是字会像"文字墙"；round6 的做法是让卡纸同时承载实物——从画面里截一张小照片贴上去、从画面取三枚色卡、再加压花与纸片，文字只占一半。
5. **别留空纸**：只留一条空纸会因为"什么都没有"而显得空；round5 的做法是把那条纸做成有肌理的签条（毛边、胶带、红线、压花），再用版式把整条填满。
6. **审核**：涉及酒、赌、暴露姿态的词容易触发拦截（round4 的 05 号就因为 "amber liquor" 被拦过一次），改成"蓝玻璃瓶／纸牌／高领"之类的中性描述即可。
7. **英文文案**：每轮只用自造编号或自写句子；参考帖上的英文（`The Daily Chronicle`、`Good News Today`、`Art for a Quieter World.` 等）一律不复用。

## 生成器脚本

```
work/prompts.py         # round1 提示词
work/orig_prompts.py    # round2
work/orig2_prompts.py   # round3（含英文串审计 audit()）
work/orig3_prompts.py   # round4
work/orig4_prompts.py   # round5
work/orig5_prompts.py   # round6
work/export_skills_prompts.py   # 把以上六轮导出到 skills/prompts/
work/process.py  work/orig_process.py  work/orig2_process.py  work/orig3_typeset.py  work/orig4_typeset.py  work/orig5_typeset.py  # 裁切/放大/排版
work/*_preview.py       # 总预览
work/*_doc.py           # 任务记录 docx
```
