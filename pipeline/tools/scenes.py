#!/usr/bin/env python3
"""三支片子的场景库。

每个场景是纯函数 render(c, t_local, ctx) → 不改全局状态，可任意帧乱序渲染。
这与 Remotion 的"帧即函数"、HyperFrames 的"可寻址动画"、SVD 的"分镜脚本"
是同一套思想，只是落地在 PIL 栅格上。
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

from vkit import (ACCENTS, AMBER, BLUE, CYAN, DIM, INK, MINT, MUTED, PAPER, ROSE,
                  SHADE, VIOLET, Canvas, arrow, bg_dark, caption, chip, clamp,
                  dot_grid, ease_in_out, ease_out_back, ease_out_cubic, font,
                  hash01, keyline, lerp, lower_third, mix, progress, safe_box,
                  scene_chip, spectrum, spring, stickman, text_size, waveform,
                  wrap)

REPOS = [
    # slug, 显示名, 一句话, 擅长, 色
    ("rea-video", "rea-video", "逆推任何视频", "逐镜判定：实拍 / AI / 代码，输出 VIDEO.md", CYAN),
    ("craft-anything", "craft-anything", "看懂任何软件", "带证据地研究原版，再干净重建", VIOLET),
    ("Pixelle-Video", "Pixelle-Video", "主题进，成片出", "脚本 → 配图 → 配音 → BGM → 合成", AMBER),
    ("Remotion", "Remotion", "React 写视频", "帧即函数，时间轴可编程、可复现", MINT),
    ("HyperFrames", "HyperFrames", "HTML 变 MP4", "网页级版式与动效，确定化渲染", ROSE),
    ("stickman-video-director", "stickman 导演", "一句话出动画", "20+ 画风、分镜、字幕、音效全包", BLUE),
]


def ctx_audio(ctx, key="envelope"):
    return ctx.get("audio", {}).get(key, [])


def frame_samples(env, frame, span=64):
    if not env:
        return [0.0] * span
    step = max(1, len(env) // 2200)
    start = max(0, frame * step - span // 2)
    out = env[start:start + span]
    if len(out) < span:
        out = list(out) + [0.0] * (span - len(out))
    return out


def frame_bands(bands, frame, n=28):
    if not bands:
        return [0.0] * n
    return list(bands[min(frame, len(bands) - 1)][:n])


# =====================================================================
# 公共框架
# =====================================================================

def frame_chrome(c, ctx, idx, total, label, color, t, style="dark"):
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    scene_chip(c, (x0, y0), idx, total, label, color)
    # 右侧时间码（HyperFrames 的确定性时间轴提示）
    tc = f"{int(ctx['t_global'] // 60):02d}:{ctx['t_global'] % 60:06.3f}"
    c.text((x1, y0 + 6), tc, 20, "mono", DIM, anchor="ra")
    # 底部细进度
    p = ctx["t_global"] / max(0.1, ctx["duration"])
    c.rect([x0, c.h - int(c.h * 0.035), x1, c.h - int(c.h * 0.035) + 3],
           fill=(255, 255, 255), r=2, a=0.07)
    c.rect([x0, c.h - int(c.h * 0.035), x0 + (x1 - x0) * p, c.h - int(c.h * 0.035) + 3],
           fill=color, r=2, a=0.85)


def title_in(c, t, y_center, text, size, color=PAPER, a=1.0, sub=None, sub_color=CYAN):
    """标题入场：上移 + 弹簧 + 字间距收敛。"""
    k = spring(t * 1.6)
    y = y_center + (1 - k) * size * 0.9
    c.text((c.w / 2, y), text, size, "sans", color, anchor="mm", a=clamp(k * 1.2) * a)
    if sub:
        s = ease_out_cubic(progress(t, 0.35, 0.6))
        c.text((c.w / 2, y + size * 1.15), sub, int(size * 0.34), "mono", sub_color,
               anchor="mm", a=s * a)
    return y


def underline(c, cx, y, w, t, color=CYAN, h=4):
    k = ease_out_cubic(progress(t, 0.2, 0.7))
    if k <= 0:
        return
    c.rect([cx - w * k / 2, y, cx + w * k / 2, y + h], fill=color, r=h // 2, a=0.9)


# =====================================================================
# 影片 A —— 单仓库：火柴人导演（SVD 风格 A1/B1 黑白线稿）
# =====================================================================

def a_hook(c, t, ctx):
    bg_dark(c, ctx["frame"], CYAN, drift=t * 20)
    cx, cy = c.w / 2, c.h * 0.36
    # 环绕粒子（确定性哈希位置，随时间缓慢旋转）
    for i in range(46):
        ang = hash01(i, 1) * math.tau + t * (0.18 + 0.22 * hash01(i, 2))
        rad = (0.18 + 0.5 * hash01(i, 3)) * c.w
        px = cx + math.cos(ang) * rad
        py = cy + math.sin(ang) * rad * 0.62
        sz = 1.2 + 2.2 * hash01(i, 4)
        c.circle((px, py), sz, fill=mix(CYAN, PAPER, hash01(i, 5) * 0.6),
                 a=0.18 + 0.4 * hash01(i, 6))
    c.circle((cx, cy + 20), c.h * (0.20 + 0.02 * math.sin(t * 1.4)), fill=None,
             outline=CYAN, width=2, a=0.18)
    # 光束
    lay = c.layer()
    with lay:
        for i in range(3):
            k = ease_out_cubic(progress(t, i * 0.12, 0.9))
            lay.d.ellipse([cx - 380 * k, cy - 120 * k, cx + 380 * k, cy + 300 * k],
                          outline=(255, 255, 255, int(20 * (1 - k))))
    # 火柴人从小变大入场
    k = spring(t * 1.4)
    stickman(c, (cx, cy + 30), scale=1.45 * (0.75 + 0.25 * k), phase=t * 0.9,
             color=PAPER, wave=ease_in_out(progress(t, 0.8, 1.2)), hat=True, accent=CYAN)
    if t > 0.55:
        c.text((cx, cy + c.h * 0.22), "一句话 → 一条视频", 62, "sans", PAPER, anchor="mm",
               a=ease_out_cubic(progress(t, 0.55, 0.6)))
        underline(c, cx, cy + c.h * 0.22 + 54, 420, t - 0.3)
    if t > 1.4:
        s = ease_out_cubic(progress(t, 1.4, 0.5))
        c.text((cx, cy + c.h * 0.31), "单仓库极限测试 · stickman-video-director", 26, "mono",
               CYAN, anchor="mm", a=s)


def a_topic(c, t, ctx):
    bg_dark(c, ctx["frame"], BLUE, drift=t * 8)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    # 左侧：分镜卡片流
    lx = x0 + c.w * 0.03
    for i in range(3):
        yy = y0 + c.h * 0.22 + i * c.h * 0.17
        k = spring(clamp(t * 2 - i * 0.35))
        box = (lx, yy, lx + c.w * 0.30, yy + c.h * 0.12)
        c.rect([box[0], box[1] + (1 - k) * 30, box[2], box[3] + (1 - k) * 30],
               fill=(255, 255, 255), r=12, a=0.05 * k)
        c.rect([box[0], box[1] + (1 - k) * 30, box[0] + 4, box[3] + (1 - k) * 30],
               fill=ACCENTS[i], r=2, a=0.9 * k)
        c.text((box[0] + 22, box[1] + 20 + (1 - k) * 30), f"分镜 {i + 1:02d}", 22, "mono",
               ACCENTS[i], a=k)
        c.text((box[0] + 22, box[1] + 52 + (1 - k) * 30), ["建立镜头", "人物动作", "重点字幕"][i],
               28, "sans", PAPER, a=k)
    # 右侧：脚本打字
    rx = x0 + c.w * 0.42
    c.text((rx, y0 + c.h * 0.18), "SCRIPT.MD", 20, "mono", BLUE)
    script = ["# 主题：一句话变视频", "", "01  黑底白线，主角登场", "02  左人右字，讲解推进",
              "03  关键词放大，节奏加快", "04  收束：一条流水线"]
    c.typewriter((rx, y0 + c.h * 0.25), "\n".join(script), t - 0.3, cps=30, size=30,
                 fill=MUTED, weight="mono")
    # 光标
    if int(t * 2.4) % 2 == 0 and t > 0.3:
        cur_y = y0 + c.h * 0.25 + min(len(script), int((t - 0.3) * 30 / 24) + 1) * 45
        c.rect([rx + 4, cur_y, rx + 16, cur_y + 30], fill=CYAN, a=0.85)


def a_build(c, t, ctx):
    """把脚本变成可渲染的层：分层管线可视化。"""
    bg_dark(c, ctx["frame"], MINT, drift=t * 14)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    layers = ["脚本 / 分镜 JSON", "线稿图层 canvas", "字幕与关键词", "音效与旁白", "FFmpeg 编码"]
    base_y = y0 + c.h * 0.20
    for i, name in enumerate(layers):
        k = spring(t * 2.2 - i * 0.22)
        yy = base_y + i * c.h * 0.098
        w = (x1 - x0) * 0.52
        # 等距透视：每层右移，模拟堆叠
        ox = i * 26
        box = [x0 + ox, yy, x0 + ox + w, yy + c.h * 0.068]
        c.rect([box[0], box[1] + (1 - k) * 26, box[2], box[3] + (1 - k) * 26],
               fill=mix(SHADE, ACCENTS[i % 6], 0.10), r=10, a=0.9 * k)
        c.rect([box[0], box[1] + (1 - k) * 26, box[2], box[3] + (1 - k) * 26],
               outline=ACCENTS[i % 6], r=10, width=1, a=0.45 * k)
        c.text((box[0] + 22, box[1] + 26 + (1 - k) * 26), name, 26, "sans", PAPER, a=k)
        c.text((box[2] - 18, box[1] + 26 + (1 - k) * 26), f"L{i}", 20, "mono",
               ACCENTS[i % 6], anchor="ra", a=k)
    # 右侧编码进度
    rxp = x0 + c.w * 0.63
    k = ease_out_cubic(progress(t, 1.3, 2.2))
    c.text((rxp, base_y), "RENDER", 22, "mono", MINT)
    c.text((rxp, base_y + 34), f"{int(k * 100):3d}%", 54, "mono", MINT)
    c.rect([rxp, base_y + 104, rxp + c.w * 0.24, base_y + 112], fill=(255, 255, 255), r=4, a=0.10)
    c.rect([rxp, base_y + 104, rxp + c.w * 0.24 * k, base_y + 112], fill=MINT, r=4, a=0.9)
    for i in range(5):
        c.text((rxp, base_y + 140 + i * 30), f"{i + 1}. {layers[i][:12]}", 20, "sans",
               MUTED if k < (i + 1) / 5 else MINT, a=clamp((t - 1.3) * 2))


def a_free(c, t, ctx):
    """零订阅 / 零剪辑软件：三条对比条。"""
    bg_dark(c, ctx["frame"], AMBER, drift=t * 10)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.10), "成本对比", 24, "mono", AMBER)
    rows = [("剪辑软件订阅", 0.85, ROSE, "￥/月"),
            ("云端 AI 视频", 0.62, AMBER, "按秒计费"),
            ("本地方案", 0.04, MINT, "0 元 · 离线")]
    for i, (name, v, col, note) in enumerate(rows):
        yy = y0 + c.h * 0.22 + i * c.h * 0.20
        k = ease_out_cubic(progress(t, 0.3 + i * 0.22, 0.9))
        c.text((x0, yy), name, 34, "sans", PAPER, a=k)
        bar_w = (x1 - x0) * 0.46
        c.rect([x0, yy + 52, x0 + bar_w, yy + 74], fill=(255, 255, 255), r=11, a=0.06 * k)
        fill_col = col if v > 0.3 else MINT
        c.rect([x0, yy + 52, x0 + bar_w * v * k, yy + 74], fill=fill_col, r=11, a=0.9 * k)
        c.text((x0 + bar_w + 26, yy + 63), note, 22, "sans",
               MINT if v < 0.3 else MUTED, anchor="lm", a=k)
    if t > 2.0:
        s = ease_out_cubic(progress(t, 2.0, 0.6))
        c.text((c.w / 2, y0 + c.h * 0.88), "没有订阅，没有剪辑软件，全自动。", 40, "sans",
               PAPER, anchor="mm", a=s)


def a_stage(c, t, ctx):
    """左人右字舞台：SVD B5 的经典版式。"""
    bg_dark(c, ctx["frame"], BLUE, drift=t * 6)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    # 舞台地面
    floor_y = y0 + c.h * 0.80
    c.line([(x0, floor_y), (x1, floor_y)], (255, 255, 255), 2, 0.12)
    # 主角（左侧），随语音节拍轻微起伏
    env = ctx_audio(ctx)
    amp = env[min(ctx["frame"], len(env) - 1)] if env else 0.3
    stickman(c, (x0 + c.w * 0.15, floor_y - 205), scale=1.70, phase=t * 0.7 + amp,
             color=PAPER, wave=1.0, hat=True, accent=CYAN)
    # 右侧文字逐条出现
    items = [("左边是主角", "角色永远站在视线锚点", CYAN),
             ("右边是重点", "文字与图形承接语义", AMBER),
             ("镜头一条条推", "每句一个语义单元", MINT)]
    for i, (title, sub, col) in enumerate(items):
        k = spring(t * 2.4 - i * 0.5)
        yy = y0 + c.h * 0.20 + i * c.h * 0.16
        c.rect([x0 + c.w * 0.42, yy, x0 + c.w * 0.42 + 5, yy + 62], fill=col, r=2, a=k)
        c.text((x0 + c.w * 0.42 + 26, yy + 8), title, 34, "sans", PAPER, a=k)
        c.text((x0 + c.w * 0.42 + 26, yy + 48), sub, 22, "mono", MUTED, a=k * 0.95)
    # 音频条：真实包络
    box = (x0 + c.w * 0.42, y0 + c.h * 0.70, x1, y0 + c.h * 0.70 + 40)
    waveform(c, box, frame_samples(env, ctx["frame"], 80), CYAN, 2, 0.55,
             playhead=ctx["frame"] / max(1, len(env)))


def a_outro(c, t, ctx):
    bg_dark(c, ctx["frame"], CYAN, drift=t * 24)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    # 收束：三个关键词
    words = ["一个人", "一条流水线", "一个故事"]
    for i, wd in enumerate(words):
        k = spring(t * 2.6 - i * 0.45)
        yy = c.h * (0.30 + i * 0.15)
        c.text((c.w / 2, yy), wd, 64, "sans", [PAPER, CYAN, MINT][i], anchor="mm",
               a=clamp(k), stroke=0)
    if t > 1.5:
        s = ease_out_cubic(progress(t, 1.5, 0.7))
        c.text((c.w / 2, c.h * 0.78), "单仓库 · 视频 A", 26, "mono", DIM, anchor="mm", a=s)
        c.text((c.w / 2, c.h * 0.84), "pipeline / films/filmA", 20, "mono", CYAN, anchor="mm",
               a=s * 0.8)


FILM_A = {
    "id": "A",
    "title": "单仓库：火柴人视频导演",
    "primary": CYAN,
    "style": "A1 黑白线稿 · B5 角色解说",
    "scenes": [
        ("hook", "开场钩子", 0.0, 2.6, a_hook),
        ("topic", "主题与脚本", 2.6, 6.6, a_topic),
        ("build", "分层构建", 6.6, 17.8, a_build),
        ("free", "成本对照", 17.8, 21.1, a_free),
        ("stage", "左人右字", 21.1, 26.3, a_stage),
        ("outro", "收束", 26.3, 31.72, a_outro),
    ],
    "captions": "audio/timeline_A.json",
}


# =====================================================================
# 影片 B —— 六仓库协奏
# =====================================================================

def b_hook(c, t, ctx):
    bg_dark(c, ctx["frame"], VIOLET, drift=t * 16)
    cx, cy = c.w / 2, c.h * 0.40
    # 六个色环围绕中心汇聚
    for i, (slug, name, _, _, col) in enumerate(REPOS):
        ang = -math.pi / 2 + i * math.pi * 2 / 6 + t * 0.22
        k = spring(t * 1.8 - i * 0.1)
        r = lerp(c.w * 0.34, c.w * 0.20, ease_in_out(progress(t, 0.6, 1.4)))
        x = cx + math.cos(ang) * r
        y = cy + math.sin(ang) * r
        c.circle((x, y), 9 * k + 3, fill=col, a=0.95 * k)
        c.line([(x, y), (cx, cy)], col, 1, 0.18 * k)
    title_in(c, max(0.0, t - 0.5), cy, "六个仓库，一支团队", 68)
    if t > 1.6:
        s = ease_out_cubic(progress(t, 1.6, 0.5))
        c.text((cx, cy + 78), "拆解 · 重建 · 生成 · 渲染", 28, "mono", CYAN, anchor="mm", a=s)


def _glyph(c, kind, box, col, k, t):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if kind == "shots":
        n = 4
        bw = (w - (n - 1) * 6) / n
        for i in range(n):
            c.rect([x0 + i * (bw + 6), y0, x0 + i * (bw + 6) + bw, y1],
                   fill=(255, 255, 255), r=4, a=0.05 * k)
            c.rect([x0 + i * (bw + 6), y0, x0 + i * (bw + 6) + bw, y0 + 3],
                   fill=col, r=2, a=0.7 * k)
    elif kind == "study":
        for i in range(3):
            bx = x0 + i * (w / 3)
            c.rect([bx + 4, y0, bx + w / 3 - 10, y1], fill=(255, 255, 255), r=5, a=0.05 * k)
            c.rect([bx + 4, y0, bx + w / 3 - 10, y1], outline=col, r=5, width=1, a=0.3 * k)
            if i < 2:
                arrow(c, (bx + w / 3 - 0, y0 + h / 2), (bx + w / 3 + 6, y0 + h / 2), col, 1.5, 0.5 * k, 6)
    elif kind == "pipe":
        n = 5
        for i in range(n):
            cx = x0 + w * (i + 0.5) / n
            c.circle((cx, y0 + h / 2), 9 * k, fill=col, a=0.25 + 0.5 * (i / n))
            if i < n - 1:
                c.line([(cx + 12, y0 + h / 2), (cx + w / n - 12, y0 + h / 2)], col, 1.5, 0.45 * k)
    elif kind == "frames":
        n = 22
        for i in range(n):
            v = 0.25 + 0.75 * hash01(i, 3)
            c.rect([x0 + i * w / n, y1 - h * v * k, x0 + i * w / n + w / n - 2, y1],
                   fill=col, r=1, a=0.25 + 0.55 * (i / n))
    elif kind == "html":
        c.text((x0, y0 - 2), "<h1>", 22, "mono", col, a=k)
        c.text((x0 + 10, y0 + 22), "<canvas>", 18, "mono", PAPER, a=0.55 * k)
        c.text((x0 + 20, y0 + 44), "</>", 18, "mono", col, a=0.8 * k)
    elif kind == "stick":
        stickman(c, (x0 + w * 0.16, y0 + h * 0.52), scale=0.42, phase=t * 1.1, color=PAPER,
                 wave=1.0, accent=col)


GLYPHS = ["shots", "study", "pipe", "frames", "html", "stick"]


def b_repos(c, t, ctx):
    """六张仓库卡片：名称 / 定位 / 能力签名小图。"""
    bg_dark(c, ctx["frame"], VIOLET, drift=t * 10)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    cols, rows = 3, 2
    top = y0 + c.h * 0.14
    gw = (x1 - x0) / cols
    gh = min((y1 - top - c.h * 0.02) / rows, c.h * 0.335)
    c.text((x0, y0), "六个仓库 · 各管一段", 22, "mono", VIOLET)
    for i, (slug, name, tag, skill, col) in enumerate(REPOS):
        r, cc = divmod(i, cols)
        k = spring(t * 4.2 - i * 0.16)
        bx = x0 + cc * gw + 10
        by = top + r * gh + 8
        bw, bh = gw - 24, gh - 20
        if k <= 0.01:
            continue
        dy = (1 - k) * 26
        box = [bx, by + dy, bx + bw, by + bh + dy]
        c.rect(box, fill=(255, 255, 255), r=14, a=0.05 * k)
        c.rect(box, outline=col, r=14, width=1.5, a=0.30 * k)
        c.rect([bx, by + dy, bx + 4, by + bh + dy], fill=col, r=2, a=0.95 * k)
        c.circle((bx + 34, by + 38 + dy), 10, fill=col, a=0.9 * k)
        c.text((bx + 54, by + 24 + dy), name, 26, "sans", PAPER, a=k)
        c.text((bx + 18, by + 64 + dy), tag, 21, "sans", col, a=k)
        for j, ln in enumerate(wrap(skill, font(17), bw - 36)[:2]):
            c.text((bx + 18, by + 96 + j * 24 + dy), ln, 17, "sans", MUTED, a=k * 0.95)
        _glyph(c, GLYPHS[i], (bx + 18, by + bh - 62 + dy, bx + bw - 18, by + bh - 18 + dy),
               col, k, t)


def b_rea(c, t, ctx):
    """rea-video：逐镜判定 + VIDEO.md 层级。"""
    bg_dark(c, ctx["frame"], CYAN, drift=t * 12)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.09), "① rea-video · 逆推", 24, "mono", CYAN)
    # 时间线分镜格
    ty = y0 + c.h * 0.22
    n = 6
    tw = (x1 - x0) * 0.66 / n
    kinds = ["实拍", "AI", "代码", "AI", "实拍", "代码"]
    for i in range(n):
        k = spring(t * 3 - i * 0.18)
        bx = x0 + i * tw
        c.rect([bx + 4, ty, bx + tw - 4, ty + c.h * 0.17], fill=(255, 255, 255), r=8, a=0.05 * k)
        c.rect([bx + 4, ty, bx + tw - 4, ty + 4], fill=ACCENTS[i % 6], r=2, a=0.9 * k)
        c.text((bx + tw / 2, ty + c.h * 0.08), f"S{i + 1}", 22, "mono", DIM, anchor="mm", a=k)
        kind_col = [CYAN, VIOLET, MINT][["实拍", "AI", "代码"].index(kinds[i])]
        c.text((bx + tw / 2, ty + c.h * 0.13), kinds[i], 20, "sans", kind_col, anchor="mm", a=k)
    # 右侧判定面板
    rxp = x0 + (x1 - x0) * 0.72
    k = ease_out_cubic(progress(t, 0.6, 0.9))
    keyline(c, (rxp, y0 + c.h * 0.18, x1, y0 + c.h * 0.62), CYAN, k)
    c.text((rxp + 22, y0 + c.h * 0.21), "VIDEO.md", 22, "mono", CYAN, a=k)
    rows = ["L1  镜头清单", "L2  制作方式", "L3  复刻方案", "L4  素材需求"]
    for i, r in enumerate(rows[:4]):
        s = clamp((t - 0.9) * 2.2 - i * 0.3)
        c.text((rxp + 22, y0 + c.h * 0.27 + i * 34), r, 20, "sans", PAPER, a=s * k)
    if t > 2.6:
        s = ease_out_cubic(progress(t, 2.6, 0.5))
        c.text((x0, ty + c.h * 0.24), "每个镜头单独判定，再在原时间线上重组。", 30, "sans",
               PAPER, a=s)


def b_craft(c, t, ctx):
    """craft-anything：研究 → 重建 → 对照。"""
    bg_dark(c, ctx["frame"], VIOLET, drift=t * 8)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.09), "② craft-anything · 重建", 24, "mono", VIOLET)
    steps = [("研究", "320 个工具，带证据", VIOLET),
             ("重建", "干净房间，从零写", CYAN),
             ("对照", "三种屏宽逐页比对", MINT)]
    bw = (x1 - x0) / 3 - 18
    for i, (title, sub, col) in enumerate(steps):
        k = spring(t * 2.6 - i * 0.35)
        bx = x0 + i * (bw + 24)
        by = y0 + c.h * 0.22
        keyline(c, (bx, by + (1 - k) * 30, bx + bw, by + c.h * 0.26 + (1 - k) * 30), col, k)
        c.text((bx + 22, by + 26 + (1 - k) * 30), title, 40, "sans", PAPER, a=k)
        for j, ln in enumerate(wrap(sub, font(20), bw - 44)):
            c.text((bx + 22, by + 86 + j * 28 + (1 - k) * 30), ln, 20, "sans", MUTED, a=k)
        if i < 2:
            arrow(c, (bx + bw + 4, by + c.h * 0.13), (bx + bw + 20, by + c.h * 0.13),
                  DIM, 2, k)
    # 相似度曲线
    if t > 1.6:
        s = clamp((t - 1.6) * 1.2)
        pts = []
        for i in range(80):
            x = x0 + (x1 - x0) * i / 79
            base = 0.30 + 0.62 * (1 - math.exp(-i / 22))
            v = base + 0.02 * math.sin(i / 3) * (1 - i / 90)
            pts.append((x, y0 + c.h * 0.62 + (1 - v) * c.h * 0.18))
            if i / 79 > s:
                break
        c.line(pts, VIOLET, 3, 0.9)
        c.text((x0, y0 + c.h * 0.60), "相似度", 20, "mono", DIM)
        c.text((x1, y0 + c.h * 0.60), f"{int(min(1, 0.30 + 0.62 * (1 - math.exp(-s * 22 / 80 * 80 / 22)))) * 100}%",
               24, "mono", VIOLET, anchor="ra")


def b_pixelle(c, t, ctx):
    """Pixelle-Video：主题进，成片出。"""
    bg_dark(c, ctx["frame"], AMBER, drift=t * 14)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0), "③ Pixelle-Video · 生成", 24, "mono", AMBER)

    # 上：五步流水线
    steps = ["文案", "配图", "配音", "BGM", "合成"]
    by = y0 + c.h * 0.20
    n = len(steps)
    cw = (x1 - x0) / n
    for i, sname in enumerate(steps):
        k = spring(t * 3.2 - i * 0.26)
        cx = x0 + cw * (i + 0.5)
        active = int((t - 0.2) * 1.5) >= i
        col = AMBER if active else DIM
        c.circle((cx, by), 30 * (0.6 + 0.4 * k), fill=(255, 255, 255), a=0.05 * k)
        c.circle((cx, by), 30 * (0.6 + 0.4 * k), outline=col, width=2, a=0.85 * k)
        c.text((cx, by), str(i + 1), 22, "mono", col, anchor="mm", a=k)
        c.text((cx, by + 46), sname, 24, "sans", PAPER if active else MUTED, anchor="mm", a=k)
        if i < n - 1:
            pgs = clamp((t - 0.2) * 1.5 - i)
            arrow(c, (cx + 38, by), (cx + cw - 38, by), AMBER, 2, 0.35 + 0.55 * pgs)

    # 左下：主题输入框
    k = spring(t * 2.4 - 0.3)
    ix0, iy0 = x0, y0 + c.h * 0.36
    iw, ih = (x1 - x0) * 0.40, c.h * 0.20
    keyline(c, (ix0, iy0, ix0 + iw, iy0 + ih), AMBER, k)
    c.text((ix0 + 20, iy0 + 18), "输入主题", 18, "mono", AMBER, a=k)
    c.text((ix0 + 20, iy0 + 52), "六个仓库，怎么串成", 24, "sans", PAPER, a=k)
    c.text((ix0 + 20, iy0 + 86), "一条中文流水线？", 24, "sans", PAPER, a=k)
    if int(t * 2) % 2 == 0:
        c.rect([ix0 + 20, iy0 + ih - 26, ix0 + 32, iy0 + ih - 8], fill=AMBER, a=0.8 * k)

    # 中间箭头
    ax0 = ix0 + iw + 16
    ax1 = ix0 + iw + 96
    pgs = ease_in_out(progress(t, 0.9, 0.8))
    arrow(c, (ax0, iy0 + ih / 2), (ax0 + (ax1 - ax0) * pgs, iy0 + ih / 2), AMBER, 3, 0.9, 14)
    for i in range(3):
        c.circle((ax0 + 10 + i * 26, iy0 + ih / 2 - 26), 3, fill=AMBER, a=0.35 * pgs)

    # 右下：成片预览卡
    ox = ax1 + 24
    ow = x1 - ox
    oh = c.h * 0.34
    oy = iy0 + (ih - oh) / 2
    k2 = ease_out_cubic(progress(t, 1.2, 0.7))
    c.rect([ox, oy, ox + ow, oy + oh], fill=SHADE, r=12, a=0.95 * k2)
    c.rect([ox, oy, ox + ow, oy + oh], outline=AMBER, r=12, width=1.5, a=0.5 * k2)
    # 16:9 预览画面（示意）
    pw = (ow - 36) * 0.62
    ph = pw * 9 / 16
    px, py = ox + 18, oy + 18
    c.rect([px, py, px + pw, py + ph], fill=(255, 255, 255), r=6, a=0.05 * k2)
    c.rect([px, py, px + pw, py + 4], fill=AMBER, r=2, a=0.8 * k2)
    stickman(c, (px + pw * 0.30, py + ph * 0.58), scale=0.62, phase=t * 1.1, color=PAPER,
             wave=1.0, accent=AMBER)
    for j in range(3):
        c.rect([px + pw * 0.52, py + ph * (0.22 + j * 0.20), px + pw * 0.92,
                py + ph * (0.30 + j * 0.20)], fill=AMBER, r=3, a=(0.16 + 0.06 * j) * k2)
    # 右侧元数据
    meta = [("文案", "由脚本切句"), ("配图", "每句一张"), ("配音", "整段旁白"),
            ("BGM", "垫底铺陈"), ("时长", f"{ctx['duration']:.0f}s")]
    for j, (a, b) in enumerate(meta):
        s2 = clamp((t - 1.6) * 3 - j * 0.25)
        yy = oy + 22 + j * 34
        c.text((ox + ow - 150, yy), a, 18, "mono", AMBER, a=s2 * k2)
        c.text((ox + ow - 92, yy), b, 18, "sans", MUTED, a=s2 * k2)
    c.text((ox + 18, oy + oh - 34), "OUTPUT · 16:9 / 9:16", 16, "mono", AMBER, a=k2)


def b_remotion(c, t, ctx):
    """Remotion：帧即函数，代码时间轴。"""
    bg_dark(c, ctx["frame"], MINT, drift=t * 10)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.09), "④ Remotion · 编程", 24, "mono", MINT)
    code = ["const frame = useCurrentFrame();",
            "const o = spring({ frame, fps });",
            "return <Title scale={o} />;"]
    k = ease_out_cubic(progress(t, 0.2, 0.8))
    keyline(c, (x0, y0 + c.h * 0.18, x0 + (x1 - x0) * 0.46, y0 + c.h * 0.52), MINT, k)
    for i, ln in enumerate(code):
        c.typewriter((x0 + 22, y0 + c.h * 0.21 + i * 40), ln, t - 0.2 - i * 0.35, cps=26,
                     size=22, fill=PAPER if i < 3 else MUTED, weight="mono")
    # 帧时间轴刻度
    ty = y0 + c.h * 0.66
    bars = 48
    for i in range(bars):
        f = int(ctx["frame"]) - bars + i
        v = 0.15 + 0.85 * hash01(f, 7)
        active = i == bars - 1
        h = c.h * 0.10 * v
        c.rect([x0 + i * (x1 - x0) / bars, ty - h, x0 + i * (x1 - x0) / bars + (x1 - x0) / bars - 4,
                ty], fill=MINT if not active else PAPER, r=2, a=0.18 + 0.7 * (i / bars))
    c.line([(x0, ty), (x1, ty)], MINT, 1, 0.3)
    c.text((x0, ty + 14), f"frame {ctx['frame']}", 20, "mono", MINT)
    # 右侧 spring 曲线
    rx = x0 + (x1 - x0) * 0.60
    pts = []
    for i in range(70):
        v = spring(i / 12.0)
        pts.append((rx + i * (x1 - rx) / 69, y0 + c.h * 0.46 - v * c.h * 0.20))
    c.line(pts, MINT, 2, 0.75)


def b_hyper(c, t, ctx):
    """HyperFrames：HTML 层叠 → MP4。"""
    bg_dark(c, ctx["frame"], ROSE, drift=t * 12)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.09), "⑤ HyperFrames · 网页", 24, "mono", ROSE)
    tags = ['<section class="hero">', '  <h1 data-anim="rise">', '  <canvas class="glow">',
            '  <video class="clip">', '</section>']
    for i, tg in enumerate(tags):
        k = spring(t * 3 - i * 0.12)
        c.text((x0 + 10 + i * 26, y0 + c.h * 0.19 + i * 40), tg, 24, "mono",
               [ROSE, PAPER, CYAN, MINT, ROSE][i], a=k)
        c.text((x0 + 10 + i * 26, y0 + c.h * 0.19 + i * 40 + 30), "│", 20, "mono", DIM, a=0.4 * k)
    # 右侧浏览器窗口 → 渲染
    wx = x0 + (x1 - x0) * 0.52
    wy = y0 + c.h * 0.18
    ww = (x1 - wx) * 0.9
    wh = c.h * 0.52
    k = ease_out_cubic(progress(t, 0.8, 0.8))
    c.rect([wx, wy, wx + ww, wy + wh], fill=SHADE, r=12, a=0.95 * k)
    c.rect([wx, wy, wx + ww, wy + wh], outline=ROSE, r=12, width=1.5, a=0.45 * k)
    c.rect([wx, wy, wx + ww, wy + 30], fill=(255, 255, 255), r=10, a=0.06 * k)
    for i in range(3):
        c.circle((wx + 18 + i * 16, wy + 15), 5, fill=[ROSE, AMBER, MINT][i], a=0.8 * k)
    c.text((wx + 80, wy + 15), "hyperframes.studio", 16, "mono", DIM, anchor="lm", a=k)
    # 页面内容：版式网格
    gx0, gy0 = wx + 22, wy + 52
    gx1, gy1 = wx + ww - 22, wy + wh - 22
    c.text((gx0, gy0), "写 HTML", 34, "sans", PAPER, a=k)
    c.text((gx0, gy0 + 44), "渲染 MP4", 34, "sans", ROSE, a=k)
    # 页面内三栏版式：标题 / 图形 / 字幕
    for i in range(3):
        kw = (gx1 - gx0) / 3 - 10
        bx = gx0 + i * ((gx1 - gx0) / 3)
        c.rect([bx, gy0 + 96, bx + kw, gy1 - 10], fill=(255, 255, 255), r=8, a=0.04 * k)
        c.rect([bx, gy0 + 96, bx + kw, gy0 + 100], fill=ROSE, r=2, a=0.6 * k)
        c.text((bx + 10, gy0 + 110), ["标题层", "图形层", "字幕层"][i], 17, "mono", MUTED, a=k)
    c.circle((gx0 + (gx1 - gx0) / 2, gy0 + 175), 26, fill=None, outline=ROSE, width=2, a=0.6 * k)
    c.circle((gx0 + (gx1 - gx0) / 2, gy0 + 175), 26 * abs(math.sin(t * 1.6)), fill=ROSE, a=0.35 * k)
    for i in range(2):
        c.rect([gx0 + (gx1 - gx0) * 0.30, gy1 - 74 + i * 26, gx0 + (gx1 - gx0) * 0.70,
                gy1 - 66 + i * 26], fill=PAPER, r=3, a=0.22 * k)
    arrow(c, (wx + ww + 10, wy + wh / 2), (wx + ww + 46, wy + wh / 2), ROSE, 3, k, 12)
    c.text((wx + ww + 52, wy + wh / 2), "MP4", 22, "mono", PAPER, anchor="lm", a=k)


def b_svd(c, t, ctx):
    """stickman 导演：画风 + 分镜 + 声音（底栏三段式）。"""
    bg_dark(c, ctx["frame"], BLUE, drift=t * 8)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0), "⑥ stickman 导演 · 角色", 24, "mono", BLUE)

    # 左：画风列表（两列）
    c.text((x0, y0 + c.h * 0.10), "20+ 画风，两档引擎", 22, "mono", BLUE)
    names = ["经典黑白", "极简线稿", "复古电视", "像素剧场", "彩色手绘", "吉卜力"]
    for i, nm in enumerate(names):
        k = clamp((t - 0.2) * 4 - i * 0.10)
        col, row = divmod(i, 3)
        xx = x0 + col * (c.w * 0.15)
        yy = y0 + c.h * 0.18 + row * 40
        c.circle((xx + 7, yy + 10), 5, fill=ACCENTS[i], a=k)
        c.text((xx + 24, yy), nm, 22, "sans", PAPER, a=k)

    # 右：两根引擎支柱
    rx = x0 + (x1 - x0) * 0.44
    engines = [("A · 模型引擎", "出分镜 / 出提示词", "可交付给视频模型", CYAN),
               ("B · 代码引擎", "本地逐帧渲染", "配音字幕音效全包", BLUE)]
    for i, (nm, l1, l2, col) in enumerate(engines):
        k = spring(t * 2.6 - 0.5 - i * 0.25)
        yy = y0 + c.h * 0.10 + i * c.h * 0.17
        keyline(c, (rx, yy, x1, yy + c.h * 0.14), col, k)
        c.text((rx + 20, yy + 18), nm, 26, "sans", PAPER, a=k)
        c.text((rx + 20, yy + 54), l1, 19, "sans", MUTED, a=k)
        c.text((rx + 20, yy + 80), l2, 19, "sans", col, a=k * 0.9)

    # 底栏：三个画风的火柴人并排（放进安全区）
    floor = y1 - 6
    c.line([(x0, floor), (x1, floor)], (255, 255, 255), 2, 0.10)
    env = ctx_audio(ctx)
    amp = frame_samples(env, ctx["frame"], 64)
    lvl = sum(amp) / max(1, len(amp))
    styles = [("A1 线稿", PAPER), ("B9 白板", CYAN), ("B7 像素", MINT)]
    for i, (nm, col) in enumerate(styles):
        cx = x0 + (x1 - x0) * (0.12 + i * 0.17)
        stickman(c, (cx, floor - 150), scale=1.15, phase=t * (0.8 + i * 0.25) + i + lvl,
                 color=col, wave=1.0 if i == 1 else 0.0, hat=(i == 2), accent=col)
        c.text((cx, floor - 8), nm, 17, "mono", col, anchor="ms", a=0.85)
    # 频谱条（真实音频）
    spectrum(c, (x0 + (x1 - x0) * 0.60, floor - 150, x1, floor - 30),
             frame_bands(ctx["audio"].get("bands"), ctx["frame"], 18), BLUE, 5, 0.55)


def b_pipeline(c, t, ctx):
    """六仓库串联成一条流水线。"""
    bg_dark(c, ctx["frame"], CYAN, drift=t * 20)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((c.w / 2, y0 + c.h * 0.10), "一条流水线", 26, "mono", CYAN, anchor="mm")
    y = y0 + c.h * 0.34
    n = len(REPOS)
    for i, (slug, name, _, _, col) in enumerate(REPOS):
        cx = x0 + (x1 - x0) * (i + 0.5) / n
        k = spring(t * 3.0 - i * 0.20)
        c.circle((cx, y), 40 * (0.7 + 0.3 * k), fill=(255, 255, 255), a=0.04 * k)
        c.circle((cx, y), 40 * (0.7 + 0.3 * k), outline=col, width=2, a=0.75 * k)
        c.text((cx, y - 6), name.replace("-video", "").replace("stickman 导演", "SVD")[:12],
               16, "mono", PAPER, anchor="mm", a=k)
        c.text((cx, y + 12), f"0{i + 1}", 14, "mono", col, anchor="mm", a=k)
        if i < n - 1:
            p = clamp(t * 1.4 - i * 0.3)
            arrow(c, (cx + 46, y), (cx + (x1 - x0) / n - 46, y), col if p > 0.2 else DIM, 2, p)
    # 流水线进度光点
    pos = (t * 0.55) % 1
    px = x0 + (x1 - x0) * pos
    c.circle((px, y), 7, fill=PAPER, a=0.9)
    c.circle((px, y), 15, fill=None, outline=PAPER, width=2, a=0.4)
    # 三行能力归类
    groups = [("拆解层", "rea-video · craft-anything", 0.34, CYAN),
              ("生成层", "Pixelle-Video", 0.52, AMBER),
              ("渲染层", "Remotion · HyperFrames · SVD", 0.70, ROSE)]
    for i, (g, who, ry, col) in enumerate(groups):
        k = spring(t * 2.2 - 0.9 - i * 0.3)
        yy = y0 + c.h * ry
        c.text((x0, yy), g, 22, "mono", col, a=k)
        c.text((x0 + 120, yy), who, 26, "sans", PAPER, a=k)


def b_outro(c, t, ctx):
    bg_dark(c, ctx["frame"], CYAN, drift=t * 28)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    k = spring(t * 1.4)
    c.text((c.w / 2, c.h * 0.34), "不是六个工具", 60, "sans", PAPER, anchor="mm", a=clamp(k))
    if t > 0.8:
        k2 = spring((t - 0.8) * 1.4)
        c.text((c.w / 2, c.h * 0.48), "而是一支团队", 60, "sans", CYAN, anchor="mm", a=clamp(k2))
    if t > 1.8:
        s = ease_out_cubic(progress(t, 1.8, 0.8))
        # 六个小点横排
        for i, (_, _, _, _, col) in enumerate(REPOS):
            cx = c.w / 2 + (i - 2.5) * 64
            c.circle((cx, c.h * 0.64), 7 * s, fill=col, a=0.9)
        c.text((c.w / 2, c.h * 0.76), "拆解 · 重建 · 生成 · 渲染", 26, "mono", MUTED, anchor="mm", a=s)
        c.text((c.w / 2, c.h * 0.84), "影片 B · 六仓库协奏", 20, "mono", DIM, anchor="mm", a=s)


FILM_B = {
    "id": "B",
    "title": "六仓库协奏：一条中文流水线",
    "primary": VIOLET,
    "style": "卡片网格 + 逐仓签名",
    "scenes": [
        ("hook", "开场", 0.0, 2.48, b_hook),
        ("repos", "六仓库全景", 2.48, 6.20, b_repos),
        ("rea", "逆推", 6.20, 10.87, b_rea),
        ("craft", "重建", 10.87, 17.67, b_craft),
        ("pixelle", "生成", 17.67, 26.12, b_pixelle),
        ("remotion", "编程", 26.12, 32.94, b_remotion),
        ("hyper", "网页", 32.94, 39.93, b_hyper),
        ("svd", "角色", 39.93, 46.03, b_svd),
        ("pipeline", "串联", 46.03, 50.87, b_pipeline),
        ("outro", "收束", 50.87, 53.99, b_outro),
    ],
    "captions": "audio/timeline_B.json",
    "final_card": ("不是六个工具", "而是一支团队", CYAN),
}


# =====================================================================
# 影片 C —— 第二轮升级（综合各分支长处）
# =====================================================================

def c_hook(c, t, ctx):
    bg_dark(c, ctx["frame"], AMBER, drift=t * 18)
    # 六个仓库的"长处"光带汇聚成一条
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    target = (x0 + (x1 - x0) * 0.28, c.h * 0.50)
    for i in range(6):
        yy = y0 + c.h * (0.16 + i * 0.115)
        k = ease_in_out(progress(t, i * 0.06, 0.9))
        pts = []
        for j in range(36):
            xx = lerp(x0, target[0], j / 35)
            pts.append((xx, lerp(yy, target[1], ease_in_out(j / 35) * k)))
        c.line(pts, ACCENTS[i], 3, 0.60)
        if k > 0.55:
            c.circle((pts[-1][0], pts[-1][1]), 5, fill=ACCENTS[i], a=0.9)
    if t > 0.9:
        cx = x0 + (x1 - x0) * 0.66
        k = spring((t - 0.9) * 1.6)
        c.text((cx, c.h * 0.44), "把长处", 68, "sans", PAPER, anchor="mm", a=clamp(k))
        c.text((cx, c.h * 0.56), "焊死", 68, "sans", AMBER, anchor="mm", a=clamp(k * 1.05))
        underline(c, cx, c.h * 0.615, 260, t - 1.1, AMBER)
    if t > 2.2:
        c.text((x0 + (x1 - x0) * 0.66, c.h * 0.68), "第二轮 · 综合升级 · 中文 / 有声", 26,
               "mono", MUTED, anchor="mm", a=ease_out_cubic(progress(t, 2.2, 0.6)))


def c_audio(c, t, ctx):
    """声音先行：旁白定节奏，画面跟随。"""
    bg_dark(c, ctx["frame"], CYAN, drift=t * 10)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.09), "01 · 音频先行", 24, "mono", CYAN)
    env = ctx_audio(ctx)
    box = (x0, y0 + c.h * 0.30, x1, y0 + c.h * 0.60)
    waveform(c, box, frame_samples(env, ctx["frame"], 150), CYAN, 3, 0.9,
             playhead=ctx["frame"] / max(1, len(env)))
    # 语速 / 停顿标注
    c.text((x0, y0 + c.h * 0.20), "旁白 RMS 包络（真实音频）", 22, "sans", MUTED)
    # 节拍点
    for i in range(8):
        xx = x0 + (x1 - x0) * (i + 0.5) / 8
        c.circle((xx, box[1] - 14), 4, fill=CYAN, a=0.5)
        c.line([(xx, box[1] - 8), (xx, box[3] + 8)], CYAN, 1, 0.15)
    items = [("旁白先定节奏", "TTS 生成后做句级对齐", CYAN),
             ("画面再跟随", "每句一个镜头，不做整段硬切", PAPER),
             ("字幕按语义", "关键词高亮，单行不超 18 字", AMBER)]
    for i, (a, b, col) in enumerate(items):
        k = spring(t * 2.6 - 1.0 - i * 0.3)
        yy = y0 + c.h * 0.66 + i * 34
        c.rect([x0, yy, x0 + 4, yy + 22], fill=col, r=2, a=k)
        c.text((x0 + 18, yy - 2), a, 24, "sans", PAPER, a=k)
        c.text((x0 + 18 + text_size(a, font(24))[0] + 16, yy), b, 20, "sans", MUTED, a=k)


def c_caption(c, t, ctx):
    """逐镜字幕：一句话一个语义单元，关键词高亮。"""
    bg_dark(c, ctx["frame"], AMBER, drift=t * 12)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.09), "02 · 语义字幕", 24, "mono", AMBER)
    lines = ["逐镜字幕，", "一句一个语义单元，", "不再整段硬切。"]
    for i, ln in enumerate(lines):
        k = spring(t * 2.8 - i * 0.45)
        yy = y0 + c.h * 0.26 + i * c.h * 0.15
        c.rect([x0, yy, x0 + 4, yy + c.h * 0.11], fill=[AMBER, CYAN, MINT][i], r=2, a=k)
        c.text((x0 + 26, yy + c.h * 0.055), ln, 46, "sans", PAPER, anchor="lm", a=k)
    # 对比：旧（整段硬切）vs 新（语义切分）
    yy = y0 + c.h * 0.76
    c.text((x0, yy), "旧：整段硬切", 20, "sans", DIM)
    c.text((x0 + c.w * 0.27, yy), "新：按句切", 20, "sans", MINT)
    k = ease_out_cubic(progress(t, 1.4, 0.8))
    c.rect([x0, yy + 30, x0 + c.w * 0.24, yy + 40], fill=ROSE, r=5, a=0.45 * k)
    seg = (c.w * 0.24) / 3
    for i in range(3):
        c.rect([x0 + c.w * 0.28 + i * (seg + 6), yy + 30,
                x0 + c.w * 0.28 + i * (seg + 6) + seg * k, yy + 40],
               fill=MINT, r=5, a=0.8 * k)


def c_sfx(c, t, ctx):
    """真实音效 + 波形可视化：声音看得见。"""
    bg_dark(c, ctx["frame"], VIOLET, drift=t * 12)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.09), "03 · 声音看得见", 24, "mono", VIOLET)
    env = ctx_audio(ctx)
    bands = ctx["audio"].get("bands", [])
    # 环形频谱
    cx, cy = c.w * 0.5, y0 + c.h * 0.44
    r0 = c.h * 0.19
    lv = frame_bands(bands, ctx["frame"], 48)
    for i, v in enumerate(lv):
        ang = i * 2 * math.pi / len(lv) - math.pi / 2
        r1 = r0 + 16 + 60 * v
        c.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0),
                (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
               mix(VIOLET, CYAN, v), 3, 0.85)
    c.circle((cx, cy), r0 - 6, fill=None, outline=VIOLET, width=1, a=0.35)
    c.circle((cx, cy), 6, fill=PAPER, a=0.9)
    # 三类声音标签
    tags = [("SFX 拟音", VIOLET), ("BGM 铺底", CYAN), ("旁白 主线", AMBER)]
    for i, (tg, col) in enumerate(tags):
        k = spring(t * 2.4 - 1.0 - i * 0.25)
        chip(c, (x0 + i * (c.w * 0.21), y0 + c.h * 0.70), tg, col, 22, a=k)
    # 底部线性波形
    # 圆内横贯波形（真实音频）
    waveform(c, (cx - r0 * 0.92, cy - 26, cx + r0 * 0.92, cy + 26),
             frame_samples(env, ctx["frame"], 90), mix(VIOLET, CYAN, 0.4), 2, 0.55)
    waveform(c, (x0, y0 + c.h * 0.745, x1, y0 + c.h * 0.775),
             frame_samples(env, ctx["frame"], 160), VIOLET, 2, 0.30)


def c_dual(c, t, ctx):
    """双比例：横屏与竖屏各自排版，不是裁切。"""
    bg_dark(c, ctx["frame"], MINT, drift=t * 8)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.09), "04 · 双比例排版", 24, "mono", MINT)
    # 16:9 与 9:16 各自设计
    k = spring(t * 2.2)
    # 横屏
    lx, ly = x0, y0 + c.h * 0.24
    lw, lh = (x1 - x0) * 0.44, (x1 - x0) * 0.44 * 9 / 16
    c.rect([lx, ly, lx + lw, ly + lh], fill=SHADE, r=10, a=0.9 * k)
    c.rect([lx, ly, lx + lw, ly + lh], outline=MINT, r=10, width=1.5, a=0.5 * k)
    c.text((lx + 14, ly + lh - 26), "16:9 左人右字", 16, "mono", MINT, a=k)
    stickman(c, (lx + lw * 0.20, ly + lh * 0.55), scale=0.75, phase=t * 1.2, color=PAPER,
             wave=1.0, accent=MINT)
    for i in range(3):
        c.rect([lx + lw * 0.42, ly + lh * (0.22 + i * 0.20), lx + lw * 0.86,
                ly + lh * (0.30 + i * 0.20)], fill=MINT, r=3, a=0.18 * k)
    # 竖屏
    rx, ry = x1 - lh * 9 / 16, y0 + c.h * 0.20
    rw, rh = lh * 9 / 16, lh
    c.rect([rx, ry, rx + rw, ry + rh], fill=SHADE, r=10, a=0.9 * k)
    c.rect([rx, ry, rx + rw, ry + rh], outline=AMBER, r=10, width=1.5, a=0.5 * k)
    c.text((rx + 12, ry + rh - 24), "9:16 文字上移", 14, "mono", AMBER, a=k)
    # 竖屏：标题在上、人物居中、字幕在下（重新排一次）
    c.text((rx + rw / 2, ry + rh * 0.10), "标题", 18, "sans", AMBER, anchor="mm", a=k)
    stickman(c, (rx + rw / 2, ry + rh * 0.52), scale=0.85, phase=t * 1.2, color=PAPER,
             wave=1.0, accent=AMBER)
    c.rect([rx + 10, ry + rh * 0.84, rx + rw - 10, ry + rh * 0.90], fill=AMBER, r=3, a=0.3 * k)
    if t > 1.2:
        s = clamp((t - 1.2) * 2)
        c.text((x0, y0 + c.h * 0.70), "同一份脚本，两次独立排版；不是把横屏裁成竖屏。", 24,
               "sans", PAPER, a=s)


def c_fallback(c, t, ctx):
    """回退矩阵：没网 / 没接口 / 没显卡。"""
    bg_dark(c, ctx["frame"], BLUE, drift=t * 10)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    c.text((x0, y0 + c.h * 0.09), "05 · 回退矩阵", 24, "mono", BLUE)
    rows = [("没有网络", "本地渲染 / 预置字体 / 离线编码"),
            ("没有模型接口", "模板化视觉 + 确定性动效"),
            ("没有显卡", "CPU 逐帧 → FFmpeg 编码")]
    for i, (cond, answer) in enumerate(rows):
        k = spring(t * 2.6 - i * 0.3)
        yy = y0 + c.h * 0.22 + i * c.h * 0.17
        keyline(c, (x0, yy, x0 + (x1 - x0) * 0.40, yy + c.h * 0.12), ROSE, k)
        c.text((x0 + 18, yy + c.h * 0.06), cond, 26, "sans", PAPER, anchor="lm", a=k)
        arrow(c, (x0 + (x1 - x0) * 0.42, yy + c.h * 0.06),
              (x0 + (x1 - x0) * 0.50, yy + c.h * 0.06), BLUE, 2, k, 10)
        c.text((x0 + (x1 - x0) * 0.52, yy + c.h * 0.06), answer, 24, "sans", MINT,
               anchor="lm", a=k)
    # 底部：三个"可用"指示灯
    if t > 1.6:
        s = clamp((t - 1.6) * 2)
        for i, lab in enumerate(["可出片", "可复现", "可归档"]):
            c.circle((x0 + 20 + i * 190, y0 + c.h * 0.79), 8, fill=MINT, a=s)
            c.text((x0 + 38 + i * 190, y0 + c.h * 0.79), lab, 22, "sans", PAPER, anchor="lm", a=s)


def c_outro(c, t, ctx):
    bg_dark(c, ctx["frame"], AMBER, drift=t * 26)
    x0, y0, x1, y1 = safe_box(c.w, c.h)
    k = spring(t * 1.5)
    c.text((c.w / 2, c.h * 0.33), "更快，更稳", 64, "sans", PAPER, anchor="mm", a=clamp(k))
    if t > 0.7:
        k2 = spring((t - 0.7) * 1.5)
        c.text((c.w / 2, c.h * 0.46), "更像人做的", 64, "sans", AMBER, anchor="mm", a=clamp(k2))
    if t > 1.7:
        s = ease_out_cubic(progress(t, 1.7, 0.8))
        for i, (a, b) in enumerate([("音频", "先行"), ("字幕", "语义"), ("排版", "双比例")]):
            cx = c.w / 2 + (i - 1) * 300
            c.text((cx, c.h * 0.66), a, 24, "mono", MUTED, anchor="mm", a=s)
            c.text((cx, c.h * 0.72), b, 34, "sans", ACCENTS[i * 2], anchor="mm", a=s)
        c.text((c.w / 2, c.h * 0.86), "影片 C · 第二轮升级 · 中文 / 有声", 20, "mono", DIM,
               anchor="mm", a=s)


FILM_C = {
    "id": "C",
    "title": "第二轮：把长处焊死",
    "primary": AMBER,
    "style": "综合升级 · 音频先行 · 语义字幕 · 双比例",
    "scenes": [
        ("hook", "长处汇聚", 0.0, 4.9, c_hook),
        ("audio", "音频先行", 4.9, 7.9, c_audio),
        ("caption", "语义字幕", 7.9, 12.75, c_caption),
        ("sfx", "声音可视", 12.75, 17.03, c_sfx),
        ("dual", "双比例", 17.03, 23.27, c_dual),
        ("fallback", "回退矩阵", 23.27, 28.84, c_fallback),
        ("outro", "收束", 28.84, 33.57, c_outro),
    ],
    "captions": "audio/timeline_C.json",
}

FILMS = {"A": FILM_A, "B": FILM_B, "C": FILM_C}
