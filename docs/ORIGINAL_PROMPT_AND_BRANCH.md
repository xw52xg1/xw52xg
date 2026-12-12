# 原始提示词与 Git 分支记录

记录日期：**2026-12-12（UTC）**

## 用户原始任务

以下保留会话中收到的六个仓库地址与六项原始要求；后续由 Agent 自拟的时长、分辨率、文件名等工程规格不混入原始要求。说明：上下文压缩后未保留原始消息传输格式的字符级副本，因此以下是按会话保留内容整理的任务记录，不冒充逐字转录。

> 处理以下六个仓库：
>
> - https://github.com/storytold/craft-anything
> - https://github.com/JuneYaooo/rea-video
> - https://github.com/remotion-dev/remotion
> - https://github.com/heygen-com/hyperframes
> - https://github.com/ATH-MaaS/Pixelle-Video
> - https://github.com/kaomei/stickman-video-director
>
> 1. 直接 fork 或克隆到当前 Agent 分支。
> 2. 先说明每个仓库单独能做什么，以及协作后能进一步做什么。
> 3. 安装并使用各仓库及其中技能，分别生成独立演示视频。
> 4. 将几个仓库能力合起来再生成一个综合视频。
> 5. 记录用户原始提示词和 GitHub 分支，总结完成的任务及实际限制。
> 6. 在 Google Drive 新建以日期命名的大文件夹，上传复刻结果及相关交付物，**不上传源码**。

## 当前工作分支

- 工作仓库：`xw52xg1/xw52xg`
- 当前分支：`arena/bf2680d3-xw52xg`
- 分支基线：`main@a4002fe5f969861294ef4978cd736b05585632aa`
- 接入方式：选择 **浅克隆为固定 gitlink 的 Git submodule**，未伪造 fork；六个上游完整 URL 记录在 `.gitmodules`，精确提交记录在上级仓库 gitlink 中。
- 上游 submodule 均保持固定提交；所有适配代码位于上级仓库的 `pipeline/`、`scripts/`、`docs/`。

## 六个上游固定提交

| 目录 | 上游仓库 | 固定提交 |
| --- | --- | --- |
| `third_party/craft-anything` | `storytold/craft-anything` | `46ed8278a5bfaaf09c818c95bcdfd01e856014b2` |
| `third_party/rea-video` | `JuneYaooo/rea-video` | `79840bd201216ffa040a9ac93d4eaf1a0cda0266` |
| `third_party/remotion` | `remotion-dev/remotion` | `0105051984155e424cd72ed16858f833008e7ee3` |
| `third_party/hyperframes` | `heygen-com/hyperframes` | `8de37e7a0f5ab307dbf434b79b7f2bacc612c95b` |
| `third_party/Pixelle-Video` | `ATH-MaaS/Pixelle-Video` | `848b054e4fae40dabc62ec58e960b573e83793ac` |
| `third_party/stickman-video-director` | `kaomei/stickman-video-director` | `638c095e301c4836c9d498816b77746dee65510e` |

最终分支 HEAD 的提交哈希与 GitHub URL 同时写入 Drive 根目录的 `GITHUB.json`，便于把媒体交付与代码状态一一对应。
