#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第四套：43:96 裁切 → 688 基线 → 3x 重采样 → 用真实字排中文竖栏 + 英文侧栏 + 单字纸印。

文字全部后期叠加，图内保持无字，因此中英都不会出现模型乱码。
"""
import hashlib
import json
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "work", "orig3", "src")
OUT = os.path.join(ROOT, "results", "20261212_V3O3")
PNG = os.path.join(OUT, "png688")
JPG = os.path.join(OUT, "jpg2064")
PREFIX = "20261212_V3O3"

CJK = "/usr/local/lib/python3.11/dist-packages/mplfonts/fonts/NotoSerifCJKsc-Regular.otf"
LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# key: (角色-主题, 中文竖栏, 英文侧栏, 纸印单字)
TEXT = {
    "01": ("胡桃-灯下无旧事", "灯下无旧事", "nothing under the lantern is old", "灯"),
    "02": ("刻晴-雷先于心", "雷先于心", "thunder arrives before the thought", "雷"),
    "03": ("雷电将军-永恒一瞬", "永恒一瞬", "eternity takes only a moment", "恒"),
    "04": ("八重神子-签上无真言", "签上无真言", "the fortune never tells the truth", "签"),
    "05": ("夜兰-骰子比人真", "骰子比人真", "the dice are more honest than we are", "骰"),
    "06": ("申鹤-雪不问来路", "雪不问来路", "snow never asks where you came from", "雪"),
    "07": ("凝光-金亦有记性", "金亦有记性", "gold remembers every hand", "金"),
    "08": ("优菈-霜长过誓言", "霜长过誓言", "frost outlasts every vow", "霜"),
    "09": ("神里绫人-茶凉得正好", "茶凉得正好", "the tea cools at exactly the right moment", "茶"),
    "10": ("提纳里-叶各有其名", "叶各有其名", "every leaf keeps its own name", "叶"),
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


def latin_column(text, point=27, kern=6, colour="#3b3128"):
    """把英文排成一条透明长条，供旋转后贴边。"""
    fd, path = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    run(["convert", "-background", "none", "-fill", colour, "-font", LAT,
         "-pointsize", str(point), "-kerning", str(kern), f"label:{text}", path])
    return path


def build(key, src, base_png, big_jpg):
    title, cn, en, seal = TEXT[key]
    w, h = identify(src)
    if w * 96 / 43 <= h:
        cw, ch = w, int(round(w / RATIO))
    else:
        cw, ch = int(round(h * RATIO)), h
    ox, oy = (w - cw) // 2, (h - ch) // 2

    # 1) 基线 688x1536（无字）
    run(["convert", src, "-crop", f"{cw}x{ch}+{ox}+{oy}", "+repage",
         "-filter", "Lanczos", "-resize", "688x1536!",
         "-unsharp", "0x0.7+0.6+0.02", "-strip",
         "-define", "png:compression-level=9", base_png])
    # 2) 3 倍到工作尺寸（无字）
    tmp = base_png.replace(".png", "_up.png")
    run(["convert", base_png, "-filter", "Lanczos", "-resize", "2064x4608!", tmp])

    # 3) 排版（在 2064x4608 上，字号与坐标按此基准）
    en_png = latin_column(en)
    en_rot = en_png.replace(".png", "_rot.png")
    run(["convert", en_png, "-rotate", "90", en_rot])
    enw, enh = identify(en_rot)

    x_cn = 1935          # 中文竖栏中心
    y_cn = 700           # 中文首字
    step = 116
    size_cn = 96
    seal_size = 128
    x_en = 1792          # 英文侧栏左边
    y_en = 700

    draws = []
    for i, gly in enumerate(cn):
        draws += ["-font", CJK, "-pointsize", str(size_cn), "-fill", "#2b2419",
                  "-annotate", f"+{x_cn - size_cn // 2}+{y_cn + i * step + size_cn}", gly]
    y_after_cn = y_cn + len(cn) * step

    # 纸印：朱红方章 + 反白单字
    sx = x_cn - seal_size // 2
    sy = y_after_cn + 40
    draws += ["-fill", "#a6332b", "-stroke", "none",
              "-draw", f"rectangle {sx},{sy} {sx + seal_size},{sy + seal_size}",
              "-font", CJK, "-pointsize", str(int(seal_size * 0.72)), "-fill", "#f4ead8",
              "-annotate", f"+{sx + seal_size // 2 - int(seal_size * 0.36)}+{sy + seal_size - int(seal_size * 0.22)}", seal]

    # 小号索引
    draws += ["-font", LAT, "-pointsize", "26", "-fill", "#4a3f33", "-kerning", "4",
              "-annotate", f"+{x_cn - 34}+{sy + seal_size + 60}", f"{key} / 10"]

    out = big_jpg
    cmd = ["convert", tmp] + draws + ["-composite" if False else "-alpha", "off"]
    # 先写字再合成英文长条
    run(["convert", tmp] + draws + [tmp.replace("_up", "_type")])
    run(["convert", tmp.replace("_up", "_type"), en_rot,
         "-geometry", f"+{x_en}+{y_en}", "-composite",
         "-strip", "-sampling-factor", "4:4:4", "-quality", "97", "-interlace", "none", out])

    # 4) 由排好版的成品降采样回 688，保证两版文字一致
    run(["convert", out, "-filter", "Lanczos", "-resize", "688x1536!",
         "-unsharp", "0x0.5+0.4+0.02", "-strip",
         "-define", "png:compression-level=9", base_png])
    for p in (en_png, en_rot, tmp, tmp.replace("_up", "_type")):
        if os.path.exists(p):
            os.remove(p)
    return title, (w, h), (cw, ch, ox, oy)


def main():
    os.makedirs(PNG, exist_ok=True)
    os.makedirs(JPG, exist_ok=True)
    man = []
    for key in sorted(TEXT):
        src = os.path.join(SRC, f"{key}.png")
        if not os.path.exists(src):
            print(f"skip {key}: 源图未生成")
            continue
        name = f"{PREFIX}_{key}-{TEXT[key][0]}"
        base_png = os.path.join(PNG, f"{name}_688x1536.png")
        big_jpg = os.path.join(JPG, f"{name}_2064x4608.jpg")
        title, (w, h), crop = build(key, src, base_png, big_jpg)
        assert identify(base_png) == (688, 1536)
        assert identify(big_jpg) == (2064, 4608)
        man.append({
            "index": key, "title": title, "cn": TEXT[key][1], "en": TEXT[key][2],
            "seal": TEXT[key][3], "source_size": [w, h], "crop": list(crop),
            "small": os.path.basename(base_png), "small_sha256": sha256(base_png),
            "big": os.path.basename(big_jpg), "big_sha256": sha256(big_jpg),
            "big_bytes": os.path.getsize(big_jpg),
        })
        print(f"{key} {title}: {w}x{h} -> crop {crop} -> 688x1536 + 2064x4608")
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
