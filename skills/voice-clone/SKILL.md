---
name: voice-clone
description: |-
  克隆「一二布布」固定 IP 的双人配音：布布=男声、一二=女声。用于：需要以布布/一二的音色朗读任意中文对白、
  为《一二的布布熊》系列视频配新台词、或替换此前 DELIVERY 中用预设音色 voice-02/voice-03 合成的配音。
  当用户提到「布布音色 / 一二音色 / 克隆声音 / 配音替换 / 以布布或一二的口吻说话 / 二创配音」时触发。
  素材源：Drive《我的云端硬盘/声音素材/一二布布/f5a95fc212054d583d59efbb8e13dc0e.mp4》（file_id: 10y4TCVrJe0beO2jlzyNOBzmHvE9tE00a），
  已提取的参考音频在本仓库 results/2026-12-12/voice-clone/refs/。
---

# 语音克隆 Skill · 一二（女声）& 布布（男声）

> 采集：2026-12-12 ｜ 星标/许可证用 `gh api repos/<owner>/<repo>` 实测。
> 关联产物：`results/2026-12-12/voice-clone/`（参考音频+清单+复现脚本）

## 0. 先读这一段（环境现实，别跳过）

本 skill 里的**克隆合成步骤不能在 Arena 沙箱直接跑**：沙箱出站仅放行 `github.com / codeload.github.com / api.github.com / pypi.org / files.pythonhosted.org / registry.npmjs.org`；
`huggingface.co`、`hf-mirror.com`、`modelscope.cn`、S3、GitHub Release 附件、`raw.githubusercontent.com` 全部不可达，而所有高星语音克隆项目的
**模型权重都托管在 HF / ModelScope / S3 / Release 附件**（PyPI 上无内置权重的克隆包，实测 wheel 仅含代码+espeak 数据）。

结论：在沙箱里能做、且已做完的是 ① 找项目（下文星标表）② 下载源码 ③ **提取参考音频**（纯 CPU+ffmpeg，见附录 A）。
克隆推理必须在**能访问 ModelScope/HF 的机器**上跑：用户本机 Windows（`I:\` 为 Google Drive for Desktop 挂载盘）、或云端 Colab/AutoDL（用户已有 `一二布布_多算法云端视频生成_Colab_GPU一键运行_v5.ipynb` 的使用经验）。

> 若在本沙箱被要求"直接合成"，如实告知权重不可达，不要伪造结果；给出第 5–7 节的命令让用户在其机器上执行。

## 1. 高星候选与选型（2026-12-12 实测）

| 项目 | 星标 | 许可证 | 中文 | 克隆方式 | 结论 |
|---|---|---|---|---|---|
| **bilibili/GPT-SoVITS** | ★64,541 | **MIT** | ✅ 母语级（少样本首选） | 零样本 / ≥1min 少样本微调 | ✅ **选定** |
| OpenBMB/VoxCPM | ★43,998 | Apache-2.0 | ✅ 多语零样本 | 零样本 | 备选 B（更新潮，v2 评估中） |
| myshell-ai/OpenVoice | ★38,426 | **MIT** | ✅ 中文支持 | 零样本（克隆口音/音色色彩） | 备选 C（相似度略逊于 GPT-SoVITS 少样本） |
| fishaudio/fish-speech | ★34,123 | 非标准（NOASSERTION） | ✅ | 克隆 | 备选 D（商用需核实许可） |
| index-tts/index-tts | ★25,542 | 非标准（NOASSERTION，bilibili 定制） | ✅ | 零样本 | 备选 E（许可证限制商用） |
| QwenAudio/CosyVoice | ★24,718 | Apache-2.0 | ✅ | 零样本 / instruct | 备选 F |
| SWivid/F5-TTS | ★15,746 | **MIT** | ✅ 中文强 | 零样本（flow-matching） | 备选 G（轻量好上手） |
| coqui-ai/TTS (XTTS v2) | ★46,338 | 代码 MPL-2.0，**权重 CPML 禁商用** | ✅ | 零样本 | ❌ 许可证不符 |
| CorentinJ/Real-Time-Voice-Cloning | ★60,268 | 自定义 | ❌ 英文为主 | 少样本 | ❌ 中文效果差 |
| RVC-Project/Retrieval-based-Voice-Conversion-WebUI | ★39,576 | MIT | ✅（换声） | 声音转换非 TTS | ❌ 需先 TTS 再转换，链路长 |

**选 GPT-SoVITS 的理由**：MIT 商用无忧｜中文少样本相似度公认最好｜中文社区/文档（yuque）最全｜支持 WebUI + REST API｜零样本 5s 参考即可先听效果。

## 2. 素材现状（已提取，直接可用）

位置：`results/2026-12-12/voice-clone/refs/`（清单 `manifest.json`，含 sha256、时间轴、归属依据）

| 角色 | 参考文件 | prompt_text（必须逐字一致） |
|---|---|---|
| 布布（男） | `bubu_ref.wav`（3.8s = l2+l3） | `快穿上这个棉拖。可以包住脚后跟。` |
| 一二（女） | `yier_ref.wav`（4.7s = l1+l4+l5） | `脚后跟好冷啊。哇暖暖的。脚后跟不冷啦。` |

- 原片全程儿歌 BGM，ref 不可避免带底乐；另有 `refs_denoised/`（afftdn=12，仅削平稳底噪）。
- 单句文件 `bubu_l2/l3.wav`、`yier_l1/l4/l5.wav` 可用于切片式零样本对照实验。

## 3. 快速上手：零样本生成（约 10 分钟，拐杖流程）

在能访问 ModelScope/HF 的机器上：

```bash
# 1) 拉代码（github 可达）
git clone --depth 1 https://github.com/bilibili/GPT-SoVITS.git
cd GPT-SoVITS

# 2) 一键安装（Windows PowerShell / Linux bash；--source 选 ModelScope 最快）
#    Windows（管理员 conda）:
#      pwsh -F install.ps1 --Device CU128 --Source ModelScope
#    Linux/macOS:
#      bash install.sh --device CU128 --source ModelScope          # CU126/CU128/ROCM/MPS/CPU
#    该脚本自动下载 pretrained_models.zip / G2PWModel.zip / nltk_data / open_jtalk
#    国内 Windows 亦可直接下集成包（HF 或 yuque 镜像），解压后双击 _go-webui.bat
```

**WebUI 零样本**：`webui.py` → 「1Aa 零样本-文本生成」页 →
参考音频 = `bubu_ref.wav`，参考文本 = `快穿上这个棉拖。可以包住脚后跟。`，参考语言=中文，目标文本语言=中文 → 合成。

**REST API（适合接入脚本/agent）**：

```bash
python api_v2.py -a 127.0.0.1 -p 9880
# 布布：
curl -G http://127.0.0.1:9880/tts \
  --data-urlencode "text=今天风好大，我们快把衣服收进来吧。" \
  --data-urlencode "text_lang=zh" \
  --data-urlencode "ref_audio_path=/绝对路径/refs/bubu_ref.wav" \
  --data-urlencode "prompt_text=快穿上这个棉拖。可以包住脚后跟。" \
  --data-urlencode "prompt_lang=zh" \
  --data-urlencode "cut5=" --data-urlencode "media_type=wav" \
  -o bubu_out.wav
# 一二：同上，ref_audio_path=yier_ref.wav，prompt_text=脚后跟好冷啊。哇暖暖的。脚后跟不冷啦。
```

少样本微调（**相似度显著更高**，建议）见第 6 节。

## 4. 扩充干净素材（BGM 问题的根治方案）

带 BGM 的参考 → 相似度差、咬字串音。按优先级：

1. **Drive 里已有同声源素材（最省事）**：《一二布布_第12轮_上篇_01-05_竖屏.mp4》(id `1bcSmjq6XQg7KHtHR47D1G5uK6npL-iFC`, 9.3MB)、
   《一二布布_第12轮_下篇_06-10_竖屏.mp4》(id `1WviIHUg2K3P5Q_JJPVIYdc0XdSput-zD`, 9.4MB)、《一二布布_第12轮_全片_竖屏.mp4》(id `1Odjb7RY6-e9r02DpokYsPD0iDUqSFg1T`, 21.4MB)。
   这三条视频的对白同为本 IP 音色；先在 WebUI 用 **UVR5（伴奏人声分离）** 模型把人声干声分离出来，再按字幕时间轴切分标注即可得到 ≥1min/角色的干净数据。
2. **人工录制**：若配音演员本人在，直接录 30–60s 干声（44.1k/48k，安静房间，无 BGM），质量最好。
3. UVR5 在 GPT-SoVITS WebUI「① 伴奏人声分离」页：模型选 Karaoke/MDX 去混合类，输出 16kHz+，勾选"只保留人声"。

## 5. 中文文本前端注意

- 目标中文必须装 **G2PWModel**（install.sh/ps1 已自动下并放到 `GPT_SoVITS/text/G2PWModel`）。
- prompt_text 与参考音频**逐字一致**（含标点切句），否则输出多字/漏字/乱码。
- 数字、英文按 G2PW/lexicon 处理；生僻字建议先查 pypinyin 或改写成常用词。

## 6. 少样本微调（每个角色各做一次，Colab T4 约 10–20 分钟/角色）

WebUI「GPT-SoVITS」→ 「1Ab 少样本-文本生成」流程：

1. 训练集：`≥1 分钟` 同声干声（第 4 节来源），44.1kHz wav；工具①「音频切分」切 ≤10s 片段 + 自动 ASR 生成标注（中文用 Paraformer，从 ModelScope `damo/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch` 下到 `tools/asr/models`）。
2. 「格式化数据集」：填写实验名 `bubu` / `yier`，跳过 UVR5（已干净），点开始 → 得到 JSON 标注。
3. 「①-基础设置」选实验 → 「2-SoVITS 训练」（默认 8 epoch 起步，batch=4）→ 「3-GPT 训练」→ 完成后权重自动指向 `GPT_weights/` 与 `SoVITS_weights/`。
4. 回到「1Aa/1Ab 推理」页，选择实验权重，用相同 ref 试听；挑最好一组写入本 skill 的 prompt 表。

常见坑：训练集含 BGM → 串音/喷麦；epoch 过多 → 过拟合咬字发飘；参考过长 → 切到 3–10s。

## 7. 接入现有成片管线（替换 voice-02 / voice-03）

此前 DELIVERY《一二布布第12轮》全部配音由 Arena 预设音色 `voice-02`（一二女声）/`voice-03`（布布男声）生成，*并非克隆*。
克隆出的 wav 替换方式：

1. 合成对白 → 与旧版同样的 `silencedetect` 切句 → 与旧时间轴对齐 → `loudnorm` 统一到 **-14.6 LUFS、TP≤-1.5dB**（与 DELIVERY 一致）。
2. 把切出的 `line_*.wav` 覆盖旧 TTS 分段目录，重跑 `ip_film/tools/voice_split.py` → `render_ip.py` 流程即可；BGM/气口/字幕不用动。
3. 交付前对照：老轨（voice-02/03）与新轨（克隆）各响度、峰值、切句数量一致性校验；主观相似度打分（0–5）记录到 DELIVERY。

## 8. QA 清单

- [ ] ref 与 prompt_text 逐字一致，语言=zh
- [ ] 输出响度 ≈ -14.6 LUFS，真峰值 ≤ -1.5 dBTP，无爆音
- [ ] silencedetect 段数与气口脚本一致；错字率（听检）≤ 5%
- [ ] 相似度主观 ≥ 3.5/5（零样本）/ ≥ 4/5（少样本微调），否则回第 4 节补数据
- [ ] 两角色音色不串（重点听 `bubu_l2` 与 `yier_l1` 的基频区分度）
- [ ] 交付给同事前注明：参考出自带 BGM 素材 vs 干净素材，相似度预期不同

## 9. 合规

仅克隆**你拥有或获授权**的音色。一二布布为用户自有 IP，其声音素材为自产内容，可在该 IP 范围内使用；
勿将克隆音色用于冒充真人、误导或超出授权范围的场景。模型权重许可证按各项目 LICENSE 执行（GPT-SoVITS=MIT；VoxCPM=Apache-2.0；XTTS 权重=非商用，勿选）。

## 附录 A · 本次素材提取详情（2026-12-12 实操）

过程：Drive 下载 mp4 → ffmpeg 抽 44.1k 单声道 → 2fps 逐帧读字幕+口型判定说话人 → highpass=80 + loudnorm(I=-23,TP=-1.5) 切 5 句 → 拼接 ref。
说话人归属：一二=白色角色（说 脚后跟好冷啊 / 哇暖暖的 / 脚后跟不冷啦）；布布=棕熊（说 快穿上这个棉拖 / 可以包住脚后跟）。
性别校验：F0 中位一二 ≈324Hz > 布布 ≈300Hz（两人皆萌音高音，差仅 25–40Hz，BGM 干扰大，仅作旁证；与 DELIVERY「一二固定女声、布布固定男声」一致）。
BGM：全程儿歌式伴奏，能量门限不可用于切分；时间边界按字幕帧 ±0.1–0.3s。
文件清单（`results/2026-12-12/voice-clone/`）：
`refs/{yier_l1,yier_l4,yier_l5,bubu_l2,bubu_l3}.wav`（单句）、`refs/yier_ref.wav` `refs/bubu_ref.wav`（拼接参考）、
`refs_denoised/`（afftdn 变体）、`qc/refs_spectrograms.png`、`manifest.json`（sha256 / 时间轴 / 置信度）、`README.md`。
复现：`python3 skills/voice-clone/scripts/prepare_refs.py --video <mp4> --out ./out`

## 附录 B · 星标快照（2026-12-12，`gh api repos/<owner>/<repo> --jq .stargazers_count`）

bilibili/GPT-SoVITS 64,541（原 RVC-Boss/GPT-SoVITS，已迁移至 bilibili 组织，API 301 后指向新地址） · coqui-ai/TTS 46,338 · OpenBMB/VoxCPM 43,998 · RVC-Project/Retrieval-based-Voice-Conversion-WebUI 39,576 · myshell-ai/OpenVoice 38,426 · fishaudio/fish-speech 34,123 · svc-develop-team/so-vits-svc 28,006（歌声转换） · index-tts/index-tts 25,542 · QwenAudio/CosyVoice 24,718（原 FunAudioLLM/CosyVoice） · SWivid/F5-TTS 15,746 · CorentinJ/Real-Time-Voice-Cloning 60,268

## 附录 C · 给下一位 agent 的执行清单

1. 若用户要"在沙箱里直接生成"：如实说明权重下载不可达（第 0 节）；不要假装成功、不出伪造音频。
2. 若用户要在其本机/Colab 跑：直接给第 3 节命令；素材优先 `results/…/refs/*_ref.wav`；prompt_text 以第 2 节表格逐字抄。
3. 若用户要更高相似度：先按第 4 节拿到 ≥1min 干声 → 第 6 节少样本 → 第 8 节 QA。
4. 每次生成成功后，把所用权重版本、ref、prompt、参数（top_k/top_p/temperature/speed_factor）记回 `manifest.json` 旁的 `generations.log`，便于回滚。
