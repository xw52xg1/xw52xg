#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
复古纸艺帖复刻：统一裁切到 43:96，输出 688x1536 真实尺寸 PNG，
再 3 倍重采样到 2064x4608 高清 JPEG（q97 / 4:4:4）。
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "work", "src")
PNG = os.path.join(ROOT, "out", "png688")
JPG = os.path.join(ROOT, "out", "jpg2064")
PREFIX = "20261212_V3R"

TITLES = {
    "01": "芙宁娜-剧场书简",
    "02": "娜维娅-午后茶笺",
    "03": "雷电将军-紫藤长夜",
    "04": "八重神子-神签狐嫁",
    "05": "夜兰-夜阑赌局",
    "06": "刻晴-璃月快信",
    "07": "申鹤-初雪朱绳",
    "08": "凝光-鎏金账簿",
    "09": "优菈-冰上独舞",
    "10": "胡桃-晚版胡蝶",
}

RATIO = 43.0 / 96.0  # 0.447916...


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def identify(path):
    out = subprocess.run(
        ["identify", "-format", "%w %h", path], check=True, capture_output=True, text=True
    ).stdout.split()
    return int(out[0]), int(out[1])


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(PNG, exist_ok=True)
    os.makedirs(JPG, exist_ok=True)
    manifest = []
    for key in sorted(TITLES):
        src = os.path.join(SRC, f"{key}.png")
        w, h = identify(src)
        # 裁到 43:96（只裁 1-4 像素，保持居中；不足一侧用宽度换算）
        if w * 96 / 43 <= h:
            cw, ch = w, int(round(w / RATIO))
        else:
            cw, ch = int(round(h * RATIO)), h
        ox, oy = (w - cw) // 2, (h - ch) // 2
        name = f"{PREFIX}_{key}-{TITLES[key]}"
        small = os.path.join(PNG, f"{name}_688x1536.png")
        big = os.path.join(JPG, f"{name}_2064x4608.jpg")
        # 1) 精确裁切 -> 688x1536 基线（Lanczos + 轻微锐化）
        run([
            "convert", src,
            "-crop", f"{cw}x{ch}+{ox}+{oy}", "+repage",
            "-filter", "Lanczos",
            "-resize", "688x1536!",
            "-unsharp", "0x0.7+0.6+0.02",
            "-strip", "-define", "png:compression-level=9",
            small,
        ])
        # 2) 3 倍重采样 -> 2064x4608 高清 JPEG
        run([
            "convert", small,
            "-filter", "Lanczos",
            "-resize", "2064x4608!",
            "-unsharp", "0x0.8+0.55+0.02",
            "-strip",
            "-sampling-factor", "4:4:4",
            "-quality", "97",
            "-interlace", "none",
            big,
        ])
        sw, sh = identify(small)
        bw, bh = identify(big)
        assert (sw, sh) == (688, 1536), (small, sw, sh)
        assert (bw, bh) == (2064, 4608), (big, bw, bh)
        manifest.append({
            "index": key,
            "title": TITLES[key],
            "source_size": [w, h],
            "crop": [cw, ch, ox, oy],
            "small": os.path.basename(small),
            "small_size": [sw, sh],
            "small_sha256": sha256(small),
            "big": os.path.basename(big),
            "big_size": [bw, bh],
            "big_sha256": sha256(big),
            "big_bytes": os.path.getsize(big),
        })
        print(f"{key} {TITLES[key]}: {w}x{h} -> crop {cw}x{ch}@{ox},{oy} -> 688x1536 / 2064x4608")
    with open(os.path.join(ROOT, "work", "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
