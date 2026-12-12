#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三套「纸本档案 · 窗中光」：裁切 43:96 → 688x1536 PNG → 3x → 2064x4608 JPEG。"""
import hashlib
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "work", "orig2", "src")
OUT = os.path.join(ROOT, "results", "20261212_V3O2")
PNG = os.path.join(OUT, "png688")
JPG = os.path.join(OUT, "jpg2064")
PREFIX = "20261212_V3O2"

TITLES = {
    "01": "芙宁娜-潮汐剧场",
    "02": "娜维娅-黄铜茶室",
    "03": "钟离-岩层书斋",
    "04": "甘雨-云上露台",
    "05": "阿蕾奇诺-烬羽暖阁",
    "06": "玛薇卡-熔火工坊",
    "07": "心海-深潮圣殿",
    "08": "绫华-雪见茶屋",
    "09": "纳西妲-温室标本",
    "10": "那维莱特-雨窗书房",
}
RATIO = 43.0 / 96.0


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def identify(path):
    w, h = subprocess.run(["identify", "-format", "%w %h", path], check=True,
                          capture_output=True, text=True).stdout.split()
    return int(w), int(h)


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
        if w * 96 / 43 <= h:
            cw, ch = w, int(round(w / RATIO))
        else:
            cw, ch = int(round(h * RATIO)), h
        ox, oy = (w - cw) // 2, (h - ch) // 2
        name = f"{PREFIX}_{key}-{TITLES[key]}"
        small = os.path.join(PNG, f"{name}_688x1536.png")
        big = os.path.join(JPG, f"{name}_2064x4608.jpg")
        run(["convert", src, "-crop", f"{cw}x{ch}+{ox}+{oy}", "+repage",
             "-filter", "Lanczos", "-resize", "688x1536!",
             "-unsharp", "0x0.7+0.6+0.02", "-strip",
             "-define", "png:compression-level=9", small])
        run(["convert", small, "-filter", "Lanczos", "-resize", "2064x4608!",
             "-unsharp", "0x0.8+0.55+0.02", "-strip",
             "-sampling-factor", "4:4:4", "-quality", "97", "-interlace", "none", big])
        sw, sh = identify(small)
        bw, bh = identify(big)
        assert (sw, sh) == (688, 1536), (small, sw, sh)
        assert (bw, bh) == (2064, 4608), (big, bw, bh)
        manifest.append({
            "index": key, "title": TITLES[key], "source_size": [w, h],
            "crop": [cw, ch, ox, oy],
            "small": os.path.basename(small), "small_size": [sw, sh],
            "small_sha256": sha256(small),
            "big": os.path.basename(big), "big_size": [bw, bh],
            "big_sha256": sha256(big), "big_bytes": os.path.getsize(big),
        })
        print(f"{key} {TITLES[key]}: {w}x{h} -> {cw}x{ch}@{ox},{oy} -> 688x1536 / 2064x4608")
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
