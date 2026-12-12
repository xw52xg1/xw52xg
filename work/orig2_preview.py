#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成总预览（2 行 x 5 列），标题中文说明，样式沿用 V3 预览。"""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PNG = os.path.join(ROOT, "results", "20261212_V3O2", "png688")
FONT = "/usr/local/lib/python3.11/dist-packages/mplfonts/fonts/NotoSerifCJKsc-Regular.otf"
FONT_B = "/usr/local/lib/python3.11/dist-packages/mplfonts/fonts/NotoSansCJKsc-Regular.otf"

CELL_W = 300
GAP = 22
MARGIN = 38
COLS, ROWS = 5, 2
HEAD = 150
CAP = 46


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main():
    man = json.load(open(os.path.join(ROOT, "results", "20261212_V3O2", "manifest.json"), encoding="utf-8"))
    man = sorted(man, key=lambda m: m["index"])
    cell_h = int(round(CELL_W * 1536 / 688))
    W = MARGIN * 2 + COLS * CELL_W + (COLS - 1) * GAP
    H = HEAD + ROWS * (cell_h + CAP + GAP) + MARGIN

    cmd = [
        "convert", "-size", f"{W}x{H}", "xc:#efe7d9",
        "-font", FONT_B, "-fill", "#2c2620", "-pointsize", "46",
        "-annotate", f"+{MARGIN}+86", "原神壁纸｜纸本档案 · 窗中光（自有风格·第二修）十张",
        "-font", FONT, "-fill", "#6b5f52", "-pointsize", "26",
        "-annotate", f"+{MARGIN}+128",
        "纸窗后是完整场景、暖调厚涂、单字纸印 + PLATE/NOTE 编号；英文全部自造 · 688×1536 与 2064×4608 · 43:96 · AI 同人",
    ]
    for i, m in enumerate(man):
        r, c = divmod(i, COLS)
        x = MARGIN + c * (CELL_W + GAP)
        y = HEAD + r * (cell_h + CAP + GAP)
        cmd += [
            "(", os.path.join(PNG, m["small"]),
            "-resize", f"{CELL_W}x{cell_h}!",
            "-bordercolor", "#cfc0a8", "-border", "1", ")",
            "-geometry", f"+{x}+{y}", "-composite",
            "-font", FONT_B, "-fill", "#2c2620", "-pointsize", "24",
            "-annotate", f"+{x}+{y + cell_h + 36}", f"{m['index']}-{m['title']}",
        ]
    out = os.path.join(ROOT, "results", "20261212_V3O2", "20261212_V3O2_纸本档案_总预览10张.jpg")
    cmd += ["-quality", "94", "-strip", out]
    run(cmd)
    print("preview:", out, subprocess.run(["identify", "-format", "%wx%h", out],
          capture_output=True, text=True).stdout)


if __name__ == "__main__":
    main()
