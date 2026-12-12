#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第六套总预览：2 行 x 5 列（档案夹版，十张齐全）。"""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "20261212_V3O5")
PNG = os.path.join(OUT, "png688")
FONT = "/usr/local/lib/python3.11/dist-packages/mplfonts/fonts/NotoSerifCJKsc-Regular.otf"
FONT_B = "/usr/local/lib/python3.11/dist-packages/mplfonts/fonts/NotoSansCJKsc-Regular.otf"

CELL_W, GAP, MARGIN, COLS, ROWS, HEAD, CAP = 300, 22, 38, 5, 2, 158, 46
SLOTS = 10


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main():
    man = sorted(json.load(open(os.path.join(OUT, "manifest.json"), encoding="utf-8")),
                 key=lambda m: m["index"])
    by_key = {m["index"]: m for m in man}
    cell_h = int(round(CELL_W * 1536 / 688))
    W = MARGIN * 2 + COLS * CELL_W + (COLS - 1) * GAP
    H = HEAD + ROWS * (cell_h + CAP + GAP) + MARGIN

    cmd = ["convert", "-size", f"{W}x{H}", "xc:#efe7d9",
           "-font", FONT_B, "-fill", "#2c2620", "-pointsize", "46",
           "-annotate", f"+{MARGIN}+86", "原神壁纸｜纸本档案 · 窗中光（档案夹版）十张",
           "-font", FONT, "-fill", "#6b5f52", "-pointsize", "25",
           "-annotate", f"+{MARGIN}+128",
           "图内无字；右侧卡纸上贴场景小照片、取色卡、中文竖栏、方章与材料行，卡纸下半留压花与纸片 · 688×1536 与 2064×4608 · 43:96 · AI 同人"]
    for i in range(SLOTS):
        key = f"{i + 1:02d}"
        r, c = divmod(i, COLS)
        x = MARGIN + c * (CELL_W + GAP)
        y = HEAD + r * (cell_h + CAP + GAP)
        m = by_key.get(key)
        if m:
            cmd += ["(", os.path.join(PNG, m["small"]), "-resize", f"{CELL_W}x{cell_h}!",
                    "-bordercolor", "#cfc0a8", "-border", "1", ")",
                    "-geometry", f"+{x}+{y}", "-composite"]
            label = f"{key}-{m['title']}"
        else:
            cmd += ["-fill", "#e3d8c4", "-draw", f"rectangle {x},{y} {x + CELL_W},{y + cell_h}",
                    "-fill", "#8a7a63", "-font", FONT, "-pointsize", "26",
                    "-annotate", f"+{x + 26}+{y + cell_h // 2}", "待生成"]
            label = f"{key}-未生成"
        cmd += ["-font", FONT_B, "-fill", "#2c2620", "-pointsize", "24",
                "-annotate", f"+{x}+{y + cell_h + 36}", label]
    out = os.path.join(OUT, "20261212_V3O5_纸本档案档案夹_总预览.jpg")
    cmd += ["-quality", "94", "-strip", out]
    run(cmd)
    print("preview:", out, subprocess.run(["identify", "-format", "%wx%h", out],
          capture_output=True, text=True).stdout)


if __name__ == "__main__":
    main()
