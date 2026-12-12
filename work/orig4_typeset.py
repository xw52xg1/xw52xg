#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第五套「纸本档案 · 签条版」：43:96 裁切 → 688 基线 → 3x → 在右侧手撕签条上排字。

与 V3O3 的差别（针对"右边太空"）：
1. 签条本身由出图生成——毛边、帘纹、亚麻胶带、红线、脚边压花，不再是纯空纸；
2. 排版加"设计层"：双竖细线框住签条、整条极淡横格（像档案签的横线）、
   中文竖栏放大到 132px、朱红方章、索引、以及签条底部「纸本档案」小印记。
   横格让整条从顶到底都有内容，不再只在中间一段有字。
"""
import hashlib
import json
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "work", "orig4", "src")
OUT = os.path.join(ROOT, "results", "20261212_V3O4")
PNG = os.path.join(OUT, "png688")
JPG = os.path.join(OUT, "jpg2064")
PREFIX = "20261212_V3O4"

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
MATERIALS = {
    "01": ("压梅 · 红绸 · 淡墨", "pressed plum, red silk, ink"),
    "02": ("干紫花 · 铜线 · 墨格", "dried violet, copper wire, grid"),
    "03": ("紫藤 · 金屑 · 靛绸", "wisteria, gold crumbs, indigo silk"),
    "04": ("樱瓣 · 红线 · 锦样", "cherry petal, red thread, brocade"),
    "05": ("纸牌 · 青瓶 · 细条", "playing card, blue bottle, fine stripe"),
    "06": ("白梅 · 红绳 · 朱砂", "white plum, red cord, cinnabar"),
    "07": ("金箔 · 桂花 · 缎片", "gold leaf, osmanthus, silk swatch"),
    "08": ("冻花 · 银箔 · 霜痕", "frozen flower, silver leaf, frost"),
    "09": ("竹叶 · 瓷片 · 青瓷", "bamboo leaf, porcelain, celadon"),
    "10": ("叶标本 · 种荚 · 麻线", "pressed leaves, seed pod, linen thread"),
}

CN_NUM = {"01": "〇一", "02": "〇二", "03": "〇三", "04": "〇四", "05": "〇五",
          "06": "〇六", "07": "〇七", "08": "〇八", "09": "〇九", "10": "一〇"}

# ---- 版式（2064x4608 基准）----
FR_L, FR_R, FR_T, FR_B = 1650, 2008, 762, 4172   # 签条上的墨线外框
X_CN = 1876                                      # 中文竖栏中心
Y_CN = 1080                                      # 首字顶部
STEP = 282
SIZE_CN = 190
SEAL = 180
X_EN = 1690
Y_EN = 1080
X_CHOP = 1830                                    # 圆形收藏印中心
Y_CHOP = 3260
Y_MAT = 3520
Y_FOOT = 3760
Y_FOOT_RULE = 3700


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


def latin_column(text, point=30, kern=5, colour="#3b3128"):
    fd, path = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    run(["convert", "-background", "none", "-fill", colour, "-font", LAT,
         "-pointsize", str(point), "-kerning", str(kern), f"label:{text}", path])
    return path


def centered(text, font, size, kern, colour):
    fd, path = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    run(["convert", "-background", "none", "-fill", colour, "-font", font,
         "-pointsize", str(size), "-kerning", str(kern), f"label:{text}", path])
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
    # 2) 3 倍工作尺寸
    tmp = base_png.replace(".png", "_up.png")
    run(["convert", base_png, "-filter", "Lanczos", "-resize", "2064x4608!", tmp])

    # 3) 设计层：签条墨线双框 + 表头
    draws = ["-fill", "none", "-stroke", "rgba(84,66,46,0.66)", "-strokewidth", "2",
             "-draw", f"rectangle {FR_L},{FR_T} {FR_R},{FR_B}",
             "-stroke", "rgba(84,66,46,0.30)", "-strokewidth", "1",
             "-draw", f"rectangle {FR_L + 12},{FR_T + 12} {FR_R - 12},{FR_B - 12}",
             "-stroke", "none"]
    draws += ["-font", CJK, "-pointsize", "44", "-fill", "rgba(60,49,38,0.92)", "-kerning", "16",
              "-annotate", f"+{X_CN - 110}+806", "纸本档案",
              "-font", LAT, "-pointsize", "20", "-fill", "rgba(74,63,51,0.62)", "-kerning", "6",
              "-annotate", f"+{X_CN - 112}+866", "PAPER ARCHIVE · VOL. IV"]

    # 4) 中文竖栏
    for i, gly in enumerate(cn):
        draws += ["-font", CJK, "-pointsize", str(SIZE_CN), "-fill", "#2b2419",
                  "-annotate", f"+{X_CN - SIZE_CN // 2}+{Y_CN + i * STEP + SIZE_CN}", gly]
    y_after_cn = Y_CN + len(cn) * STEP

    # 5) 朱红方章
    sx = X_CN - SEAL // 2
    sy = y_after_cn + 60
    draws += ["-fill", "#a6332b", "-stroke", "none",
              "-draw", f"rectangle {sx},{sy} {sx + SEAL},{sy + SEAL}",
              "-font", CJK, "-pointsize", str(int(SEAL * 0.72)), "-fill", "#f4ead8",
              "-annotate",
              f"+{sx + SEAL // 2 - int(SEAL * 0.36)}+{sy + SEAL - int(SEAL * 0.22)}", seal]

    # 6) 索引 + 细分隔线
    y_idx = sy + SEAL + 78
    draws += ["-font", LAT, "-pointsize", "32", "-fill", "#4a3f33", "-kerning", "7",
              "-annotate", f"+{X_CN - 46}+{y_idx}", f"{key} / 10",
              "-stroke", "rgba(84,66,46,0.50)", "-strokewidth", "2",
              "-draw", f"line {FR_L + 34},{y_idx + 120} {FR_R - 18},{y_idx + 120}",
              "-stroke", "none"]

    # 7) 圆形收藏印
    r = 172
    draws += ["-fill", "none", "-stroke", "rgba(166,51,43,0.44)", "-strokewidth", "6",
              "-draw", f"circle {X_CHOP},{Y_CHOP} {X_CHOP + r},{Y_CHOP}",
              "-strokewidth", "2",
              "-draw", f"circle {X_CHOP},{Y_CHOP} {X_CHOP + r - 18},{Y_CHOP}",
              "-stroke", "none",
              "-font", CJK, "-pointsize", "132", "-fill", "rgba(166,51,43,0.40)",
              "-annotate", f"+{X_CHOP - 66}+{Y_CHOP + 48}", seal]

    # 8) 脚注分隔线
    draws += ["-stroke", "rgba(84,66,46,0.50)", "-strokewidth", "2",
              "-draw", f"line {FR_L + 34},{Y_FOOT_RULE} {FR_R - 18},{Y_FOOT_RULE}",
              "-stroke", "none"]

    run(["convert", tmp] + draws + [tmp.replace("_up", "_type")])

    # 9) 覆盖层：英文竖条 + 材料行 + 脚注
    overlays = []
    en_png = latin_column(en)
    en_rot = en_png.replace(".png", "_rot.png")
    run(["convert", en_png, "-rotate", "90", en_rot])
    overlays.append((en_rot, X_EN, Y_EN))

    mat_cn = centered(MATERIALS[key][0], CJK, 36, 4, "rgba(60,49,38,0.90)")
    overlays += [(mat_cn, None, Y_MAT)]

    foot_cn = centered("第" + CN_NUM[key] + "张", CJK, 54, 6, "rgba(70,52,34,0.90)")
    foot_en = centered("sheet " + key + " of 10", LAT, 24, 4, "rgba(74,63,51,0.60)")
    overlays += [(foot_cn, None, Y_FOOT), (foot_en, None, Y_FOOT + 66)]

    cmd = ["convert", tmp.replace("_up", "_type")]
    for path, x, y in overlays:
        if x is None:
            x = X_CN - identify(path)[0] // 2
        cmd += [path, "-geometry", f"+{x}+{y}", "-composite"]
    cmd += ["-strip", "-sampling-factor", "4:4:4", "-quality", "97", "-interlace", "none", big_jpg]
    run(cmd)
    for path, _, _ in overlays:
        if os.path.exists(path):
            os.remove(path)
    if os.path.exists(en_png):
        os.remove(en_png)

    # 9) 降采样出 688
    run(["convert", big_jpg, "-filter", "Lanczos", "-resize", "688x1536!",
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
