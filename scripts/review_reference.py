#!/usr/bin/env python3
"""Merge an actual visual review of all three reference shots into rea-video's report."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pipeline" / ".cache" / "rea" / "reference"
path = OUT / "review_answers.json"
answers = json.loads(path.read_text(encoding="utf-8"))
answers["by"] = "Arena.ai Agent (visual review)"

reviews = [
    {
        "label_probs": {"code_render": 1.0},
        "evidence": [
            "深海军蓝细网格背景上，左侧中文标题与说明文字从下方进入后稳定停留；右侧三组纯色椭圆线框围绕居中的三位帧计数器旋转。",
            "大标题、圆角卡片、1px 网格与轨道线均为边缘稳定的矢量排版；没有真实摄影材质、人物或 AI 形变，属于参数驱动的 React/代码动态图形。",
        ],
        "description": "深色网格动态图形开场：左侧是大号中文标题『把创意，写成每一帧』、说明文字和两个代码 API 胶囊标签；右侧三层蓝、绿、珊瑚色椭圆轨道持续旋转，中心圆角卡片实时显示 CURRENT FRAME 000–063。镜头固定，运动来自标题入场、轨道旋转和计数递增。",
        "narrative": {"role": "hook", "point": "用『把创意写成每一帧』直接建立代码即视频的核心概念"},
    },
    {
        "label_probs": {"code_render": 1.0},
        "evidence": [
            "2.67 秒硬切为高饱和蓝色网格背景，左侧逐行出现 Remotion/React 代码卡，右侧浅色卡片内的 TITLE、GRAPHICS、VIDEO、AUDIO 四条轨道依次增长。",
            "播放头与时间读数同步变化，文字保持清晰稳定；这是代码片段和时间轴示意图的程序化入场，不是桌面录屏。",
        ],
        "description": "蓝色背景的代码与时间线对照镜头：左侧深色窗口逐行显示 useCurrentFrame、spring 和 Scene 组件代码；右侧米白卡片依次绘制四条彩色水平轨道，竖直播放头从左向右移动，右上显示秒数。标题为『所有素材，共享一条时间线』。",
        "narrative": {"role": "info", "point": "解释组件、画面和音频如何在同一帧时间线上协作"},
    },
    {
        "label_probs": {"code_render": 0.99, "screen_capture": 0.01},
        "evidence": [
            "5.50 秒硬切为米白纸面背景，顶部是 1 × COMPONENT → ∞ VIDEOS 的代码式大标题；下方六张 episode 卡片按顺序从下方弹入。",
            "每张卡片内部的几何圆形/圆角方块持续旋转并轻微位移，文字与布局始终稳定；是模板化批量输出示意，而非应用界面录制。",
        ],
        "description": "米白背景的批量输出镜头：上方用等宽大号字展示『1 × COMPONENT → ∞ VIDEOS』，下方六张深色预览卡依次弹入，每张包含不同颜色的旋转几何体和 VAR_01–06 / episode_1–6.mp4 标签；底部出现『一次设计，批量生成』与版本胶囊。",
        "narrative": {"role": "payoff", "point": "以一个组件生成多条视频的六格结果收束并证明批量价值"},
    },
]
for item, review in zip(answers["shots"], reviews):
    item.update(review)
    item["image_source"] = "graphic"
    item["embedded_assets"] = []
    item["ai_edits"] = []
    item["performance"] = None

answers["aspects"] = {
    "camera": {"setups": "不适用：全片为固定画布的代码动态图形", "gear_guess": "不适用"},
    "lighting": {"lighting_overall": "不适用：无实拍光源，视觉明暗来自 CSS 背景、纯色卡片与轻量辉光"},
    "grade": {"grade_overall": "三段高对比配色：深海军蓝＋薄荷绿、饱和蓝＋暖黄、米白＋珊瑚色"},
    "editing": {"editing": "8 秒三镜，2.67s 与 5.50s 两次硬切；每镜约 2.5–2.8 秒，先入场再稳定阅读，背景音乐约 120 BPM"},
    "format": {"format": "16:9 横屏 React/Remotion 代码动态图形产品演示"},
}
answers["story"] = {
    "summary": "一支 8 秒三镜的 Remotion 能力演示，以『概念 → 同帧时间线 → 批量输出』解释代码生成视频的价值。",
    "hook": "0–0.8 秒用大号中文宣言『把创意，写成每一帧』配合实时帧计数器，立即把抽象的代码视频变成可见数字。",
    "highlights": [
        "0–2.67 秒：右侧帧计数器与轨道持续变化，让静态宣言保有明确运动焦点。",
        "2.67 秒：从深色标题页硬切到蓝色代码/时间线对照页，用左右布局同时解释输入与时间关系。",
        "5.50–8.00 秒：六张 episode 卡片依次弹入，把『一次设计，批量生成』从口号变成具体输出清单。",
    ],
}
answers["cast"] = {
    "style": "React/Remotion 代码渲染的 2D 平涂动态图形；平滑纯色、细网格和矢量圆角卡片；高反差深色与米白画面交替；无摄影景深，仅使用克制 CSS 辉光与投影。",
    "characters": [],
    "scenes": [
        {"id": "S1", "where": "数字动态图形画布", "when": "全片", "look": "深色网格、蓝色网格、米白纸面三种编辑版式", "shots": [1, 2, 3]}
    ],
    "props": [
        {"name": "帧计数器与椭圆轨道", "note": "代码绘制的核心动效图形", "shots": [1]},
        {"name": "React 代码卡与四轨时间线", "note": "解释组件到视频时间线的示意图", "shots": [2]},
        {"name": "六张 episode 输出卡", "note": "批量模板渲染的结果示意", "shots": [3]},
    ],
}
path.write_text(json.dumps(answers, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
env = os.environ.copy()
subprocess.run(["rea-video", "apply-review", str(OUT), "--by", "Arena.ai Agent", "--lang", "zh"], check=True, env=env)
print(f"Applied visual review to {len(reviews)} shots")
