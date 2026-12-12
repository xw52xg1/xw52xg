# 自动技术验收报告

日期：2026-12-12

范围：ffprobe 实际计帧、全片音视频解码、流规格、起始时间戳、音频电平/长静音、0.25s 黑场、单文件 <100 MiB、SHA256。

> 本报告不冒充人工全片听审或上游创意/用户验收。逐片联系表看图记录另见 `VISUAL_REVIEW.md`。

| 成片 | 时长 | 实际解码帧 | 视频 / 像素格式 | 音频 | 平均 / 峰值 dBFS | 大小 | 自动检查 |
| --- | ---: | ---: | --- | --- | ---: | ---: | --- |
| `01_craft-anything_clean-room.mp4` | 10.000s | 240 / 240 | H.264 1280×720 24fps / yuvj420p | AAC 48000Hz 2ch | -24.2 / -9.8 | 1.81 MiB | 14/14 PASS |
| `02_rea-video_breakdown.mp4` | 10.000s | 240 / 240 | H.264 1280×720 24fps / yuvj420p | AAC 48000Hz 2ch | -24.2 / -10.4 | 0.98 MiB | 14/14 PASS |
| `03_remotion_react-reference.mp4` | 8.000s | 192 / 192 | H.264 1280×720 24fps / yuvj420p | AAC 48000Hz 2ch | -24.3 / -8.2 | 0.72 MiB | 14/14 PASS |
| `04_hyperframes_html-to-mp4.mp4` | 10.000s | 240 / 240 | H.264 1280×720 24fps / yuv420p | AAC 48000Hz 2ch | -24.3 / -7.8 | 0.79 MiB | 14/14 PASS |
| `05_pixelle-video_html-pipeline.mp4` | 10.000s | 240 / 240 | H.264 1280×720 24fps / yuv420p | AAC 48000Hz 2ch | -24.3 / -7.4 | 0.45 MiB | 14/14 PASS |
| `06_stickman-video-director_B10-zh.mp4` | 16.000s | 384 / 384 | H.264 1280×720 24fps / yuv420p | AAC 48000Hz 2ch | -19.7 / -3.3 | 1.29 MiB | 14/14 PASS |
| `07_six-repos_combined-film.mp4` | 48.000s | 1152 / 1152 | H.264 1280×720 24fps / yuvj420p | AAC 48000Hz 2ch | -24.0 / -8.0 | 4.24 MiB | 14/14 PASS |

## 结论

- 7/7 MP4 均为 1280×720、24fps、H.264 视频 + 48kHz 双声道 AAC；实际解码帧数与 Composition/构建规格完全一致。
- 所有影片音视频起始时间均为 0；全片解码无错误；未检出超过 0.25s 的全黑区间或超过 2.5s 的 -50dB 长静音。
- 六条本轮原创配乐成片平均电平为 -24.3～-24.0 dBFS，峰值均保留至少 5 dB 余量；B10 独立保留上游 AAC（约 -19.7 dBFS）。
- Remotion 的 JPEG 帧路径输出为带色彩范围信息的 `yuvj420p`，其他路径为 `yuv420p`，均属 H.264 4:2:0。
- 10 秒不是 AAC 1024-sample 帧的整数倍，因此 Craft/Rea 容器 metadata 为 10.005s；其视频流仍严格为 10.000s / 240 帧。
- Pixelle 的四个静态 HTML 分镜是有意的模板硬切，不把静帧持续误判为渲染冻结。

精确哈希见 `manifest.json` 与 Drive 根目录 `SHA256SUMS.txt`。
