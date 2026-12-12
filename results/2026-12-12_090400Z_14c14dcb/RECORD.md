# 第12轮 · 一二布布《动物头套对白漫画》可爱普通话 — 交付记录

- 生成时间：2026-12-12 09:04Z
- 分支：`arena/14c14dcb-xw52xg`（从 `main` 的 `a4002fe5f969861294ef4978cd736b05585632aa` 分出；上一个提交 `4823a26a8dcf309c5ac102bcc218e72c5cae691d`）
- 源目录：`I:\我的云端硬盘\本分支-一二布布图片总目录-按轮次\第12轮-动物头套对白漫画`
  - Drive：[第12轮-动物头套对白漫画](https://drive.google.com/drive/folders/1TEa8fD-vWzv_kQIGUW15u_ljD4sQHYRB)
  - 10 张原 PNG（111–120）逐件 MD5 与云盘一致；4 份文字（对白清单、两篇文案、说明）已读
- 交付目录：[2026-12-12_090400Z_14c14dcb_第12轮_动物头套可爱普通话](https://drive.google.com/drive/folders/1avUjlUV9gO-Xq8rX8Nf6GiNxPCHcczuO)（父目录：本分支-一二布布图片总目录-按轮次）
  - 9 件：全片 / 上篇 / 下篇 MP4，全片 / 上篇 / 下篇 SRT，封面 JPG + PNG，制作说明 MD
- 未上传源码；`.cache/r12` 为本地制作目录（已 gitignore）。

## 文件 ID

| 文件 | Drive ID |
|---|---|
| 一二布布_第12轮_全片_竖屏.mp4 | `1Odjb7RY6-e9r02DpokYsPD0iDUqSFg1T` |
| 一二布布_第12轮_上篇_01-05_竖屏.mp4 | `1bcSmjq6XQg7KHtHR47D1G5uK6npL-iFC` |
| 一二布布_第12轮_下篇_06-10_竖屏.mp4 | `1WviIHUg2K3P5Q_JJPVIYdc0XdSput-zD` |
| 字幕_全片.srt | `1xt09jVOVBVXzwTfmgjRkFHAJmj4Ewxqv` |
| 字幕_上篇.srt | `1XOX2uW1PQxRjh8_rSoC6-QN8bEECyqnz` |
| 字幕_下篇.srt | `1zJ5bit5yqd_8g6fVH5sVV8Jhc2-Rfggj` |
| 封面_竖版_1200宽.jpg | `1ydU7XzPVBV0fdelKL2FmovL003hlPZAL` |
| 封面_竖版_1080x1920.png | `1TvI7gxgJ9uUCSau6e5CPcYDqDYrfRkoD` |
| 制作说明.md | `1YlZFoYIZ7BpSFhRc11w3QevBx010SAqG` |

## 关键决定

- 保留用户原画的脸、身体、头套、蝴蝶结与气泡文字，不重新生成角色（固定 IP 一致性）。
- 气泡作为独立图层：遮住的背景按原画手绘补回，气泡弹出因此不带动人物。
- 20 句对白按《对白清单》顺序，一二先、布布后；116 两人换位，声音跟角色走。
- 声线：一二 `voice-01`（偏高中位约 240–265 Hz）、布布 `voice-02`（偏低约 155–180 Hz），二者均为系统自动分配，非用户点选；可用 `add_voice` 换。
- 画幅 1080×1920 / 30fps，全片 52.8 s，两篇各 26.4 s；混音 −16.2 LUFS、真峰 −3.5 dBTP。

## 生产链

`story.py` 时间轴 → `voice.py` 逐句切片+变调+响度 → `music.py` 原创配乐/拟音/混音 → `separate.py` 气泡抠层与背景补画 → `background.py` 气泡精修 → `render.py` OpenCV 逐帧运镜与合成 → ffmpeg 编码、`deliver.py` 切篇与字幕 → `qa.py` 解码/编码/响度检查。

后续分支可直接复用 `run/annots.json`（每句起说/气泡时刻）与 `run/voices.json`（口型包络），素材固定在 `raw/`。
