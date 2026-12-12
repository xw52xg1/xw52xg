#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第六套「纸本档案 · 窗中光 / 档案夹版」：右侧不再只有字，整条做成档案卡。

出图层先把卡纸加宽到约四分之一（毛边、帘纹、上端麻布胶带、边沿红线、脚边纸片与压花），
排版层再往上贴：一小张场景照片（带米色卡边与投影、微旋）、三枚取色卡、方章、索引、
材料行、脚注、英文竖栏、双层墨线外框。文字只占其中一部分。
"""
import hashlib
import re
import json
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "work", "orig5", "src")
OUT = os.path.join(ROOT, "results", "20261212_V3O5")
PNG = os.path.join(OUT, "png688")
JPG = os.path.join(OUT, "jpg2064")
PREFIX = "20261212_V3O5"

CJK = "/usr/local/lib/python3.11/dist-packages/mplfonts/fonts/NotoSerifCJKsc-Regular.otf"
LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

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

# ---- 版式（2064x4608 基准）----
FR_L, FR_R, FR_T, FR_B = 1650, 2008, 786, 4400
X_CN = 1829
Y_HEAD = 846
Y_PHOTO = 958                 # 场景小照片顶边（含卡边）
Y_CN = 1420
STEP = 214
SIZE_CN = 150
SEAL = 150
X_EN = 1688
Y_EN = 1420
Y_CHIP = 2806                 # 色卡行顶边
CHIP, CHIP_GAP = 84, 104
Y_MAT = 2952
Y_FOOT_RULE, Y_FOOT = 3016, 3058

PHOTO_INNER = (276, 330)      # 照片画心
PHOTO_BORDER = 12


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


def label(text, font, size, kern, colour):
    fd, path = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    run(["convert", "-background", "none", "-fill", colour, "-font", font,
         "-pointsize", str(size), "-kerning", str(kern), f"label:{text}", path])
    return path


def palette(src, n=3):
    """取画面主色（排除纸白），返回 n 个 hex。"""
    txt = subprocess.run(["convert", src, "-colorspace", "sRGB", "-crop", "62%x86%+0+6%",
                          "+repage", "-colors", "12", "-depth", "8", "-format", "%c",
                          "histogram:info:-"], capture_output=True, text=True).stdout
    items = []
    for line in txt.splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        count = int(line.split(":")[0])
        m = re.search(r"#([0-9A-Fa-f]{6})", line)
        if not m:
            continue
        hexs = m.group(1)
        r, g, b = int(hexs[0:2], 16), int(hexs[2:4], 16), int(hexs[4:6], 16)
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        sat = max(r, g, b) - min(r, g, b)
        if luma > 205 or sat < 12:
            continue
        items.append((count, "#" + hexs))
    items.sort(reverse=True)
    picked, seen = [], []
    for cnt, hexv in items:
        r, g, b = int(hexv[1:3], 16), int(hexv[3:5], 16), int(hexv[5:7], 16)
        if any(abs(r - p[0]) + abs(g - p[1]) + abs(b - p[2]) < 60 for p in seen):
            continue
        seen.append((r, g, b))
        picked.append(hexv)
        if len(picked) == n:
            break
    while len(picked) < n:
        picked.append("#8a6f52")
    return picked[:n]


def make_photo(big, cw, ch, ox, oy, key):
    """从裁好比例的原图上截一小块当"贴上去的照片"，带卡边、细线、投影、微旋。"""
    inner_w, inner_h = PHOTO_INNER
    pw = int(cw * 0.26)
    ph = int(round(pw * inner_h / inner_w))
    px, py = int(cw * 0.25), int(ch * 0.16)
    fd, out = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    run(["convert", big, "-crop", f"{pw}x{ph}+{px + ox}+{py + oy}", "+repage",
         "-filter", "Lanczos", "-resize", f"{inner_w}x{inner_h}!",
         "-bordercolor", "#f5edd9", "-border", str(PHOTO_BORDER),
         "-bordercolor", "rgba(120,98,72,0.75)", "-border", "1",
         "(", "+clone", "-background", "#241a10", "-shadow", "60x8+6+10", ")",
         "+swap", "-background", "none", "-layers", "merge", "+repage",
         "-background", "none", "-rotate", "-2.4", out])
    return out


def make_chip(colour, angle):
    fd, out = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    run(["convert", "-size", f"{CHIP}x{CHIP}", f"xc:{colour}",
         "-bordercolor", "#f3ead8", "-border", "6",
         "-bordercolor", "rgba(120,98,72,0.55)", "-border", "1",
         "-background", "none", "-rotate", str(angle), out])
    return out


def build(key, src, base_png, big_jpg):
    title, cn, en, seal = TEXT[key]
    w, h = identify(src)
    if w * 96 / 43 <= h:
        cw, ch = w, int(round(w / RATIO))
    else:
        cw, ch = int(round(h * RATIO)), h
    ox, oy = (w - cw) // 2, (h - ch) // 2

    run(["convert", src, "-crop", f"{cw}x{ch}+{ox}+{oy}", "+repage",
         "-filter", "Lanczos", "-resize", "688x1536!",
         "-unsharp", "0x0.7+0.6+0.02", "-strip",
         "-define", "png:compression-level=9", base_png])
    tmp = base_png.replace(".png", "_up.png")
    run(["convert", base_png, "-filter", "Lanczos", "-resize", "2064x4608!", tmp])

    # 1) 卡纸墨线双框 + 表头
    draws = ["-fill", "none", "-stroke", "rgba(84,66,46,0.64)", "-strokewidth", "2",
             "-draw", f"rectangle {FR_L},{FR_T} {FR_R},{FR_B}",
             "-stroke", "rgba(84,66,46,0.28)", "-strokewidth", "1",
             "-draw", f"rectangle {FR_L + 12},{FR_T + 12} {FR_R - 12},{FR_B - 12}",
             "-stroke", "none"]
    draws += ["-font", CJK, "-pointsize", "40", "-fill", "rgba(60,49,38,0.92)", "-kerning", "14",
              "-annotate", f"+{X_CN - 100}+{Y_HEAD}", "纸本档案",
              "-font", LAT, "-pointsize", "18", "-fill", "rgba(74,63,51,0.58)", "-kerning", "5",
              "-annotate", f"+{X_CN - 102}+{Y_HEAD + 50}", "PAPER ARCHIVE"]

    # 2) 中文竖栏
    for i, gly in enumerate(cn):
        draws += ["-font", CJK, "-pointsize", str(SIZE_CN), "-fill", "#2b2419",
                  "-annotate", f"+{X_CN - SIZE_CN // 2}+{Y_CN + i * STEP + SIZE_CN}", gly]
    y_after_cn = Y_CN + len(cn) * STEP

    # 3) 朱红方章 + 索引
    sx = X_CN - SEAL // 2
    sy = y_after_cn + 56
    draws += ["-fill", "#a6332b", "-stroke", "none",
              "-draw", f"rectangle {sx},{sy} {sx + SEAL},{sy + SEAL}",
              "-font", CJK, "-pointsize", str(int(SEAL * 0.72)), "-fill", "#f4ead8",
              "-annotate",
              f"+{sx + SEAL // 2 - int(SEAL * 0.36)}+{sy + SEAL - int(SEAL * 0.22)}", seal]
    y_idx = sy + SEAL + 74
    draws += ["-font", LAT, "-pointsize", "30", "-fill", "#4a3f33", "-kerning", "6",
              "-annotate", f"+{X_CN - 44}+{y_idx}", f"{key} / 10",
              "-stroke", "rgba(84,66,46,0.46)", "-strokewidth", "2",
              "-draw", f"line {FR_L + 34},{y_idx + 96} {FR_R - 18},{y_idx + 96}",
              "-stroke", "none",
              "-draw", f"line {FR_L + 34},{Y_FOOT_RULE} {FR_R - 18},{Y_FOOT_RULE}"]

    run(["convert", tmp] + draws + [tmp.replace("_up", "_type")])

    # 4) 贴片：场景照片 + 色卡 + 英文竖栏 + 材料行 + 脚注
    overlays = []
    photo = make_photo(src, cw, ch, ox, oy, key)
    pw, ph = identify(photo)
    overlays.append((photo, X_CN - pw // 2, Y_PHOTO))

    chips = palette(src)
    x0 = X_CN - (len(chips) * CHIP_GAP - (CHIP_GAP - CHIP)) // 2
    for i, colour in enumerate(chips):
        chip = make_chip(colour, 1.8 if i % 2 == 0 else -1.2)
        overlays.append((chip, x0 + i * CHIP_GAP, Y_CHIP))

    en_png = label(en, LAT, 28, 5, "#3b3128")
    en_rot = en_png.replace(".png", "_rot.png")
    run(["convert", en_png, "-rotate", "90", en_rot])
    overlays.append((en_rot, X_EN, Y_EN))

    mat = label(MATERIALS[key][0], CJK, 30, 2, "rgba(60,49,38,0.90)")
    overlays.append((mat, X_CN - identify(mat)[0] // 2, Y_MAT))

    foot_cn = label("第" + CN_NUM[key] + "张", CJK, 52, 6, "rgba(70,52,34,0.92)")
    foot_en = label("sheet " + key + " of 10", LAT, 22, 3, "rgba(74,63,51,0.60)")
    overlays += [(foot_cn, X_CN - identify(foot_cn)[0] // 2, Y_FOOT),
                 (foot_en, X_CN - identify(foot_en)[0] // 2, Y_FOOT + 76)]

    cmd = ["convert", tmp.replace("_up", "_type")]
    for path, x, y in overlays:
        cmd += [path, "-geometry", f"+{x}+{y}", "-composite"]
    cmd += ["-strip", "-sampling-factor", "4:4:4", "-quality", "97", "-interlace", "none", big_jpg]
    run(cmd)
    for path, _, _ in overlays:
        if os.path.exists(path):
            os.remove(path)

    run(["convert", big_jpg, "-filter", "Lanczos", "-resize", "688x1536!",
         "-unsharp", "0x0.5+0.4+0.02", "-strip",
         "-define", "png:compression-level=9", base_png])
    for p in (tmp, tmp.replace("_up", "_type")):
        if os.path.exists(p):
            os.remove(p)
    return title, (w, h), (cw, ch, ox, oy), palette(src)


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
        title, (w, h), crop, chips = build(key, src, base_png, big_jpg)
        assert identify(base_png) == (688, 1536)
        assert identify(big_jpg) == (2064, 4608)
        man.append({
            "index": key, "title": title, "cn": TEXT[key][1], "en": TEXT[key][2],
            "seal": TEXT[key][3], "materials": MATERIALS[key][0], "swatches": chips,
            "source_size": [w, h], "crop": list(crop),
            "small": os.path.basename(base_png), "small_sha256": sha256(base_png),
            "big": os.path.basename(big_jpg), "big_sha256": sha256(big_jpg),
            "big_bytes": os.path.getsize(big_jpg),
        })
        print(f"{key} {title}: {w}x{h} -> crop {crop} -> 色卡 {chips}")
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
