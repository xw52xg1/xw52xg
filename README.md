# xw52xg · 六个视频仓库的复刻与协作实验

本仓库记录一次"把六个开源视频仓库串成一条中文产线"的实验：

* **先讲清楚**：每个仓库单独能干什么、合起来能干什么 → [`pipeline/docs/01_仓库分析与协作.md`](pipeline/docs/01_仓库分析与协作.md)
* **再出片**：三条中文有声片（单仓库 / 六仓库协奏 / 第二轮升级），各 16:9 与 9:16 两版
* **可复现**：自研确定性渲染流水线 `pipeline/`，无网络、无 GPU、无模型 API 也能重跑 → [`pipeline/docs/04_复刻手册.md`](pipeline/docs/04_复刻手册.md)
* **有质检**：黑场 / 字幕覆盖 / 确定性 / 响度 / 安全区 6 项自动检查 → `pipeline/out/qa_*.json`

## 三条成片

| 影片 | 内容 | 时长 | 画面 |
|---|---|---|---|
| A | 单仓库：stickman-video-director 的极限 | 31.7s | ![](pipeline/assets/thumbs/filmA.jpg) |
| B | 六仓库协奏：拆解→重建→生成→渲染 | 54.0s | ![](pipeline/assets/thumbs/filmB.jpg) |
| C | 第二轮：中文 + 有声 + 双比例 | 33.6s | ![](pipeline/assets/thumbs/filmC.jpg) |

成片在 `pipeline/out/`（`filmA_16x9.mp4`、`filmA_9x16.mp4`、`filmB_16x9.mp4`、`filmB_9x16.mp4`、`filmC_16x9.mp4`、`filmC_9x16.mp4`）。

## 文档

| 文件 | 内容 |
|---|---|
| `pipeline/docs/01_仓库分析与协作.md` | 六个仓库逐个能力 + 协作关系 + 借鉴清单 |
| `pipeline/docs/02_任务记录与总结.md` | 原始提示词、分支、所有分支任务对比、完成清单、时间戳规范 |
| `pipeline/docs/03_复刻方案_VIDEO.md` | VIDEO.md 式分层拆解与换引擎指南 |
| `pipeline/docs/04_复刻手册.md` | 从零重跑步骤、目录说明、排错表 |
| `pipeline/docs/05_第二轮优化说明.md` | 第二轮"把长处焊死"的规则与量化对比 |

## 分支

工作分支：`arena/d3f2470a-xw52xg`（基线 `a4002fe`）。
六个参考仓库以浅克隆方式放在 `_repos/`，**不入库**（见 `.gitignore`）。

## 复现

```bash
cd pipeline && bash run_all.sh
```
