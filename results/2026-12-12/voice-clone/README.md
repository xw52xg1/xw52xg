# 语音克隆 · 一二（女声）& 布布（男声）参考素材 · 使用说明

> 记录日期：2026-12-12 ｜ 源文件：Drive《我的云端硬盘/声音素材/一二布布/f5a95fc212054d583d59efbb8e13dc0e.mp4》
> （本地挂载示例：`I:\我的云端硬盘\声音素材\一二布布\f5a95fc212054d583d59efbb8e13dc0e.mp4`）

## 这是什么

从 13.63s 的小红书动画对白片《一二的布布熊・橱窗甜物》中，提取出**一二（白色角色，女声）**与**布布（棕色熊，男声）**的参考音频，
用于此后用高星开源项目克隆两人的音色（见 `skills/voice-clone/SKILL.md`）。

⚠️ 原片是带 BGM 的成片：全程快乐儿歌式伴奏、无法用能量门限切分人声，参考音频不可避免带底乐。
这是素材本身的硬限制，**高保真克隆前请先按 skill 第 4 节扩充/更换干净素材**。

## 目录结构

```
voice-clone/
├── source/f5a95fc212054d583d59efbb8e13dc0e.mp4   # 源视频（Drive 原件复制，sha256 见 manifest.json）
├── refs/                                          # 参考音频（highpass 80Hz + loudnorm -23LUFS，44.1k mono）
│   ├── yier_l1.wav        脚后跟好冷啊     1.50s   一二
│   ├── yier_l4.wav        哇暖暖的         1.25s   一二
│   ├── yier_l5.wav        脚后跟不冷啦     1.35s   一二
│   ├── bubu_l2.wav        快穿上这个棉拖   1.95s   布布
│   ├── bubu_l3.wav        可以包住脚后跟   1.55s   布布
│   ├── yier_ref.wav       一二合成参考     4.70s（l1+0.3s静+l4+0.3s静+l5）
│   └── bubu_ref.wav       布布合成参考     3.80s（l2+0.3s静+l3）
├── refs_denoised/                                 # 同上但加 afftdn=nr=12 轻度降噪（仅削平稳底噪，消不掉 BGM 旋律）
├── qc/refs_spectrograms.png                       # 7 条参考片的频谱图（质检用）
├── manifest.json                                  # 机器可读清单：来源 / sha256 / 时间轴 / 说话人归属依据与置信度
└── README.md                                      # 本文件
```

## 时间轴与文本（人工逐帧核对）

| 时间 (s) | 字幕 | 说话人 | 参考文件 |
|---|---|---|---|
| 0.85–2.35 | 脚后跟好冷啊 | 一二（白色） | refs/yier_l1.wav |
| 2.75–4.70 | 快穿上这个棉拖 | 布布（棕熊） | refs/bubu_l2.wav |
| 4.80–6.35 | 可以包住脚后跟 | 布布（棕熊） | refs/bubu_l3.wav |
| 6.85–8.10 | 哇暖暖的 | 一二（白色） | refs/yier_l4.wav |
| 8.30–9.65 | 脚后跟不冷啦 | 一二（白色） | refs/yier_l5.wav |
| 9.65–13.56 | （无字幕，实物拍摄段） | — | — |

- 说话人归属：口型 + 硬烧录字幕逐帧判定（置信度高）；性别归属依据 F0 中位数（一二 ≈324Hz > 布布 ≈300Hz）
  ＋账号名语义＋ DELIVERY 文档「一二=固定女声 / 布布=固定男声」（中高置信，详见 manifest.json）。
- 两角色配音都偏高音萌音，F0 差距只有 25–40Hz，且 BGM 主导能量，**不要**仅凭 pitch 做二次切分。

## 零样本克隆 prompt_text（必须与参考音频逐字一致）

- 布布：`快穿上这个棉拖。可以包住脚后跟。` （对应 bubu_ref.wav，按此顺序拼接）
- 一二：`脚后跟好冷啊。哇暖暖的。脚后跟不冷啦。` （对应 yier_ref.wav，按此顺序拼接）

## 复现方式

`skills/voice-clone/scripts/prepare_refs.py`（需要 ffmpeg；内部就是本次用的 highpass+loudnorm 流程）：

```bash
python3 skills/voice-clone/scripts/prepare_refs.py --video <源mp4> --out <输出目录>
```

## 重要提醒（诚实版）

1. **本沙箱无法下载模型权重**（huggingface.co / modelscope.cn / S3 / GitHub Release 附件 / hf-mirror 全部不可达；
   只有 github.com、pypi.org、registry.npmjs.org 可达，且 PyPI 上没有任何内置克隆权重的包），
   因此"直接在本环境跑通克隆合成"做不到——克隆合成必须在能访问 ModelScope/HF 的机器（本机 Windows、或云端 Colab）上按 skill 执行。
2. 参考音频里有 BGM，零样本相似度会受影响；少样本微调（≥1min 同声干声+文本）效果才会明显好。
3. 仅在**拥有音色授权**的前提下克隆（本项目为自有 IP 音色，OK）。
