# SKILLS · 壁纸生成提示词库（逐轮归档）

> 规则：**每一轮**使用的图片生成提示词都完整写入本目录，不再只在聊天里说明。
> 目录约定：`skills/rounds/NN-<轮次名>.md`，每轮一份；`skills/INDEX.md` 汇总索引。
> 本文件是总纲，说明可复用的「提示词骨架」「版式系统」「质量校验」，具体每轮原文见 `rounds/`。

---

## 一、可复用提示词骨架（英文，直接可用）

### 1. 纯原创 / 无文字母版（用于后期排版）

```
Original painterly anime wallpaper, ONE standalone illustration, full bleed,
absolutely no text, no letters, no watermark, no frames, no collage, no panels.
Extremely tall narrow portrait.

Framing: <景别：waist-up medium-close / knee-up / full figure>.
The face is LARGE and highly detailed in the upper third; eyes are the sharpest focal point.
<机位：slightly below eye level / level>

Subject: <角色外观：发色、瞳色、肤色、标志性细节>。
<表情与视线>。

Costume: <服装层次、材质、配色>。

Setting: <场景、时间、天气>。
<环境道具 2–3 件>。

Art direction: <光位>，<冷暖对比>，painterly brushwork，delicate translucent hair strands，
shallow depth of field，cinematic wide-value range，<特殊质感：wet marble / frost / dust motes>。
Palette: <3–5 个颜色词>。
The top third is <简单的天空/雾/梁架> kept simple for typography.
```

**要点**
- 明确写 `no text, no letters`：避免模型生成乱码伪文字，中文一律后期真字体排版。
- 指定「face is LARGE / eyes sharpest」：避免构图好看但脸太小的常见问题。
- 指定「top third kept simple」：留出标题区，后期排版不压脸。
- 不写具体版权角色名时，用描述性外观（可安全复用）；写角色名时仅作风格参考，成图为同人二创。

### 2. 纸艺拼贴风（2026-V4 那版）

```
Use the attached references ONLY as a style guide — vintage paper-collage scrapbook aesthetic,
sepia newspaper ephemera, red wax seals, pressed flowers, painterly anime character.
Do not copy their characters, poses or layouts.

Create ONE standalone full-bleed anime wallpaper, extremely tall narrow portrait,
no border, no panels, no watermark, no UI.

Subject: <角色> — <外观>。<姿势与互动>，<视线与表情>。
Collage surroundings: torn parchment and aged sepia newspaper, engraved Victorian <元素>,
cancelled postage stamps, <颜色> wax seals, pressed <花材>, <道具>, one small pinned polaroid
snapshot, delicate cursive handwriting as texture. <光源>。Palette: <配色>。
Painterly fine-art anime illustration, expressive large eyes with nuanced irises,
translucent hair with rim light, shallow depth of field, tactile paper texture and foxing,
generous negative space of aged paper, face prominent in the upper third.
```

### 3. 负面词（所有轮次通用，写进 prompt 末尾）

```
no text, no letters, no watermark, no signature, no UI, no frames, no panels,
no collage cuts across the face, no extra limbs, no deformed hands, no low-detail face,
no harsh banding, no oversaturated neon, no duplicated character
```

---

## 二、尺寸与出图规格

| 项目 | 值 |
|---|---|
| 目标比例 | 43:96 = 0.4479166… |
| 交付尺寸 | 2064 × 4608（与用户指定文件一致） |
| 中间工作尺寸 | 1032 × 2304（排版时 2× 渲染，最后缩放） |
| 模型原生常见输出 | 672×1584（0.4242）、688×1552、768×1376、848×1264 等，比例不稳定 |
| 处理方式 | 居中裁切到 43:96，**不拉伸、不纯色补边**；然后 Lanczos 放大 |
| 校验 | 逐张 `Image.size`、比例、可解码、肉眼检查人脸与眼神未被裁 |

> 说明：2064×4608 为 3× 重采样尺寸，不宣称为原生 4K。

---

## 三、排版系统（中文/英文真字体，非模型生成文字）

**字体（来自 npm @fontsource，可商用 SIL OFL）**

| 用途 | 字体 | 说明 |
|---|---|---|
| 中文主标题 | Noto Serif SC | 思源宋体，大字最稳 |
| 中文小标 / 印章 | ZCOOL XiaoWei | 站酷小薇，宋楷混合 |
| 中文手写题签 | Ma Shan Zheng | 马善政楷书，作 tagline |
| 英文标题 | Cinzel | 罗马大写，衬线雕刻感 |
| 英文正文 | Cormorant Garamond | 细衬线，优雅 |
| 英文题签 | Parisienne | 花体，只用于极少量装饰 |

**版式网格（2064×4608）**

- 外边距 M = 150；正文最大宽 1648
- 顶部：系列字 → 期刊名 `回声档案 / ECHO ARCHIVE` → 中文大标题（178px）→ 英文标题（72px）→ 中文 tagline（马善政 56px）→ 右上竖排印章「回声档案」
- 底部：半透明羽化面板内放「档案 / ARCHIVE」标签 → 中文正文 2 行（63px）→ 英文正文 2–3 行（53px）→ 中文箴言（金）＋英文箴言（小字距）→ 右下档案卡名 → 页脚署名
- 对比处理：先测顶端/底端平均亮度，再生成**柔和压暗梯度**（smoothstep 羽化 560–700px）；亮画面额外加一层 110px 高斯模糊的局部暗影；所有文字带 4–8px 柔和投影
- 统一加 2.4–3.2 强度胶片颗粒，避免数字感

**中文断行**：按字符测量宽度断行（不是按空格），tracking 2px。

---

## 四、原创与合规

- 文案（中文标题、tagline、正文、英文标题与正文、箴言）全部为本系列原创撰写，并实测与常见流行句不相同。
- 不复制参考帖的标题、文案、版式文字、邮票字样等第三方文字。
- 角色形象为「同人二创」；不冒充原画师或官方作品；游戏 IP 角色版权归米哈游，商用需自行获得授权。
- 参考原片只作风格学习，不上传、不再分发。

---

## 五、轮次索引

见 `skills/INDEX.md`。
