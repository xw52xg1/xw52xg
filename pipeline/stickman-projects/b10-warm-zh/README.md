# Stickman B10 · 暖色横屏样片中文本地化工程

本目录是从固定上游复制出来的**外部项目**：

- 来源：`kaomei/stickman-video-director@638c095e301c4836c9d498816b77746dee65510e`
- 原始路径：`skills/directing-stickman-videos/assets/b10/landscape-warm-v1/source/`
- 原始说明：见 `UPSTREAM_README.md`
- 路线：B · Code Engine / **B10 生活哲思风**（官方默认无旁白；动作、语义字幕、音乐、Foley、环境声共同叙事）

## 本次改编范围

这不是全新故事，也不是 B1/B9 或视频模型生成。保留上游“人物持续刷手机、晚餐逐渐变凉、放下手机端起碗”的故事、角色 rig、接触动作和 cue 时间，仅做：

1. 1920×1080 / 60fps / 960 帧 → **1280×720 / 24fps / 384 帧**，总时长仍为 16.000s。
2. 英文语义字幕翻译为简体中文，保留原有强调色和入场/停留/淡出时间。
3. 通过 `AUTOPILOT_FONT` 注入经 SHA 校验的 **Noto Sans CJK SC Bold**；原 Poppins 与 OFL 文件保留。
4. 复用上游 `top_shade` 并适度增强，保证浅色/金色中文字在暖墙面上可读。
5. 将吊灯作为完整灯具右移，避免吊线穿过较宽的中文字。
6. 按上游说明保留 `audio.m4a`，最终 MP4 直接 stream-copy 原 AAC（48kHz 立体声），没有重新合成或宣称该音轨由本轮制作。

固定上游 submodule 未被修改。

## 运行

从仓库根目录：

```bash
source .tools/env.sh
.venv/bin/python pipeline/stickman-projects/b10-warm-zh/build_landscape.py \
  --output "$PWD/pipeline/out/06_stickman-video-director_B10-zh.mp4"
```

只看 9 点联系表：

```bash
.venv/bin/python pipeline/stickman-projects/b10-warm-zh/animation/render_landscape.py \
  --contact --output pipeline/out/06_stickman-b10_contact-sheet.jpg
```

依赖仅为上游要求的 Python 3、Pillow、NumPy、FFmpeg/FFprobe；保留源 AAC 时不需要运行音频 SciPy 合成。

## 验收状态（不扩张声称）

- 技术状态：实际本地编码完成；最终流参数、完整解码与 SHA 见 `run-manifest.json` 和 `docs/QA_REPORT.md`。
- 本轮看图：检查 0.30、1.80、4.50、6.20、8.90、10.30、11.40、12.30、15.60s 联系表及 1280×720 结尾帧；修复了中文字重、对比度与吊线穿字。
- 未完成：上游 B10 六项完整原速播放、独立最终音轨听审、全片手机尺寸检查和用户验收。
- 交付状态：`local_candidate / pending_user_review`；不声称样片等效、公开发布清权或用户已批准。
