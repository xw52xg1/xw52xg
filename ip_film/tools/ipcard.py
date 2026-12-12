#!/usr/bin/env python3
"""一二布布 · 固定 IP 卡片渲染器

风格取自「第12轮-动物头套对白漫画」：奶油底、圆角粗描边、大圆点眼睛、腮红、
角色头顶对话气泡、图片四周留白 + 米色描边、底部编号。

固定 IP 三件事：
1. 角色位置固定：一二（白）在左，布布（棕）在右，气泡各在头顶。
2. 音色固定：旁白/对白来自 voice_split.py 切好的同一角色音轨。
3. 视觉固定：字体、描边、配色、气泡样式全部来自本文件的 DESIGN 令牌。
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"

# ------------------------------------------------------------------ 设计令牌
CREAM = (255, 250, 241)          # 页面底色
CARD = (255, 253, 248)           # 图片区底色
FRAME = (226, 205, 178)          # 图片描边
FRAME_DARK = (206, 181, 150)
INK = (92, 74, 58)               # 主文字（暖棕）
INK_SOFT = (146, 126, 106)
YIER = (255, 255, 255)
YIER_LINE = (120, 100, 84)
BUBU = (205, 160, 122)
BUBU_LINE = (124, 92, 66)
BLUSH = (255, 175, 175)
ACCENT = (247, 168, 122)
TITLE_BG = (255, 240, 222)

W, H = 1080, 1920
FPS = 30


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_back(t, s=1.9):
    t = clamp(t)
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2


def mix(a, b, t):
    t = clamp(t)
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a[:3], b[:3]))


def rgba(c, a):
    return (c[0], c[1], c[2], int(round(clamp(a) * 255)))


_cache: dict = {}


def font(size: int, weight: str = "cute") -> ImageFont.FreeTypeFont:
    key = (size, weight)
    if key not in _cache:
        name = {"cute": "ZCOOLKuaiLe_400Regular.ttf",
                "bold": "NotoSansSC_700Bold.ttf",
                "regular": "NotoSansSC_400Regular.ttf"}[weight]
        _cache[key] = ImageFont.truetype(str(FONT_DIR / name), size)
    return _cache[key]


_fallback = None
_cmap_cache: dict = {}


def _cmap(font_path: Path) -> set:
    key = str(font_path)
    if key not in _cmap_cache:
        try:
            from fontTools.ttLib import TTFont
            tt = TTFont(str(font_path), lazy=True)
            got = set()
            for table in tt["cmap"].tables:
                got |= set(table.cmap.keys())
            _cmap_cache[key] = got
        except Exception:
            _cmap_cache[key] = None
    return _cmap_cache[key]


def glyph_ok(f, ch: str) -> bool:
    """按字体 cmap 判断是否真有这个字形（比看 mask 里有没有方块可靠）。"""
    if ch.isspace():
        return True
    cm = _cmap(FONT_DIR / "ZCOOLKuaiLe_400Regular.ttf")
    if cm is None:
        return True
    return ord(ch) in cm


def fallback_font(size: int):
    global _fallback
    key = ("fb", size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(str(FONT_DIR / "NotoSansSC_700Bold.ttf"), size)
    return _cache[key]


def text_w(s: str, f) -> int:
    b = f.getbbox(s or " ")
    return b[2] - b[0]


# ------------------------------------------------------------------ 绘图原语
def rounded(img, box, r, fill=None, outline=None, width=4, alpha=1.0):
    lay = Image.new("RGBA", (int(box[2] - box[0]) + 8, int(box[3] - box[1]) + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([4, 4, lay.width - 5, lay.height - 5], radius=r,
                        fill=rgba(fill, alpha) if fill else None,
                        outline=rgba(outline, alpha) if outline else None, width=width)
    img.paste(lay, (int(box[0]) - 4, int(box[1]) - 4), lay)


def circle(img, cx, cy, r, fill=None, outline=None, width=3, alpha=1.0):
    if r <= 0:
        return
    lay = Image.new("RGBA", (int(r * 2) + 8, int(r * 2) + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([4, 4, lay.width - 5, lay.height - 5],
              fill=rgba(fill, alpha) if fill else None,
              outline=rgba(outline, alpha) if outline else None, width=width)
    img.paste(lay, (int(cx - r) - 4, int(cy - r) - 4), lay)


def line(img, pts, color, width=4, alpha=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line([tuple(p) for p in pts], fill=rgba(color, alpha), width=int(width), joint="curve")
    img.paste(lay, (0, 0), lay)


def draw_text(img, xy, s, f, fill, anchor="la", alpha=1.0, track=0.0):
    if not s:
        return
    if track:
        total = sum(text_w(ch, f) for ch in s) + track * max(0, len(s) - 1)
        x, y = xy
        if anchor[0] == "m":
            x -= total / 2
        elif anchor[0] == "r":
            x -= total
        for ch in s:
            draw_text(img, (x, y), ch, f, fill, anchor, alpha)
            x += text_w(ch, f) + track
        return
    if alpha >= 0.999 and all(glyph_ok(f, ch) for ch in s):
        ImageDraw.Draw(img).text(xy, s, font=f, fill=fill, anchor=anchor)
        return
    pad = int(f.size) + 8
    lay = Image.new("RGBA", (text_w(s, f) + pad * 2 + int(f.size) * len(s), int(f.size * 1.9) + pad),
                    (0, 0, 0, 0))
    ld0 = ImageDraw.Draw(lay)
    if not all(glyph_ok(f, ch) for ch in s):
        fb = fallback_font(f.size)
        x = pad
        for ch in s:
            use = f if glyph_ok(f, ch) else fb
            ld0.text((x, pad), ch, font=use, fill=rgba(fill, alpha))
            x += text_w(ch, use)
    else:
        ld0.text((pad, pad), s, font=f, fill=rgba(fill, alpha))
    b = lay.getbbox() or (0, 0, 1, 1)
    x, y = xy
    if anchor[0] == "m":
        x -= (b[2] - b[0]) / 2
    elif anchor[0] == "r":
        x -= b[2] - b[0]
    else:
        x -= pad
    if anchor[1] == "m":
        y -= (b[1] + b[3]) / 2
    elif anchor[1] in ("s", "b"):
        y -= b[3] - b[1]
    else:
        y -= pad
    img.paste(lay, (int(x), int(y)), lay)


# ------------------------------------------------------------------ 角色
def character(img, cx, ground_y, scale, who, t, mouth_open=0.0, wave=0.0, look=0.0):
    """圆头圆身 + 动物头套。固定造型，只做轻微呼吸/张嘴/挥手。"""
    s = scale
    body_col = YIER if who == "yier" else BUBU
    line_col = YIER_LINE if who == "yier" else BUBU_LINE
    breathe = math.sin(t * 2.2) * 0.012
    head_r = 118 * s * (1 + breathe)          # 大头：Q 版比例的关键
    head_cy = ground_y - 176 * s
    body_w, body_h = 116 * s, 112 * s
    body_cy = ground_y - 62 * s

    # 影子
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - body_w * 1.0, ground_y - 16 * s,
                                cx + body_w * 1.0, ground_y + 14 * s],
                               fill=(120, 96, 72, 46))
    img.paste(sh.filter(ImageFilter.GaussianBlur(6 * s)), (0, 0), sh.filter(ImageFilter.GaussianBlur(6 * s)))

    # 手：一根短"杆"从身体侧面伸出 + 末端小圆，避免浮空点
    arm_swing = math.sin(t * 3.0) * 0.10 + wave * math.sin(t * 9.0) * 0.55
    lw = int(30 * s)
    for side in (-1, 1):
        sx = cx + side * body_w * 0.46
        sy = body_cy - body_h * 0.14
        if side == 1 and wave > 0.05:
            ex = sx + side * 62 * s * (0.5 + wave * 0.7)
            ey = sy - 74 * s * wave + arm_swing * 12 * s
        else:
            ex = sx + side * 40 * s
            ey = sy + 34 * s + arm_swing * 22 * s
        line(img, [(sx, sy), (ex, ey)], body_col, lw)
        line(img, [(sx, sy), (ex, ey)], line_col, max(2, int(2.5 * s)), alpha=0.0)
        # 描边：沿杆两侧各画一条细线
        nx, ny = (ey - sy), -(ex - sx)
        ln = math.hypot(nx, ny) or 1.0
        ox, oy = nx / ln * lw / 2, ny / ln * lw / 2
        line(img, [(sx + ox, sy + oy), (ex + ox, ey + oy)], line_col, max(2, int(3.2 * s)))
        line(img, [(sx - ox, sy - oy), (ex - ox, ey - oy)], line_col, max(2, int(3.2 * s)))
        circle(img, ex, ey, 17 * s, body_col, line_col, int(3.4 * s))

    # 脚：短腿 + 椭圆脚掌
    for side in (-1, 1):
        fx = cx + side * body_w * 0.30
        fy = ground_y - 26 * s
        line(img, [(fx, fy - 18 * s), (fx, fy)], body_col, int(26 * s))
        nx2, ny2 = 0, -1
        ox2, oy2 = 13 * s, 0
        line(img, [(fx + ox2, fy - 18 * s), (fx + ox2, fy)], line_col, max(2, int(3.2 * s)))
        line(img, [(fx - ox2, fy - 18 * s), (fx - ox2, fy)], line_col, max(2, int(3.2 * s)))
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([fx - 26 * s, fy - 8 * s, fx + 26 * s, fy + 16 * s],
                                    fill=rgba(body_col, 1), outline=rgba(line_col, 1),
                                    width=int(3.4 * s))
        img.paste(lay, (0, 0), lay)

    # 身体
    rounded(img, (cx - body_w / 2, body_cy - body_h / 2, cx + body_w / 2, body_cy + body_h / 2),
            int(body_h / 2.1), body_col, line_col, int(4.5 * s))

    # 头套耳朵（先画，压在头后）
    hood = {"yier": (250, 246, 238), "bubu": (222, 184, 148)}[who]
    if who == "yier":
        # 兔耳
        for side in (-1, 1):
            ex = cx + side * head_r * 0.56 + look * 6
            ey = head_cy - head_r * 1.32
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            d.ellipse([ex - head_r * 0.30, ey - head_r * 0.62,
                       ex + head_r * 0.30, ey + head_r * 0.58],
                      fill=rgba(hood, 1), outline=rgba(line_col, 1), width=int(4 * s))
            d.ellipse([ex - head_r * 0.13, ey - head_r * 0.36,
                       ex + head_r * 0.13, ey + head_r * 0.36],
                      fill=rgba((255, 196, 205), 1))
            img.paste(lay, (0, 0), lay)
        # 熊猫耳
        for side in (-1, 1):
            circle(img, cx + side * head_r * 0.78, head_cy - head_r * 0.72,
                   head_r * 0.30, (58, 52, 48), None, 0)
    else:
        # 小熊耳
        for side in (-1, 1):
            circle(img, cx + side * head_r * 0.80, head_cy - head_r * 0.70,
                   head_r * 0.32, hood, line_col, int(4 * s))
            circle(img, cx + side * head_r * 0.80, head_cy - head_r * 0.70,
                   head_r * 0.15, (232, 196, 160))
        # 兔耳帽
        for side in (-1, 1):
            ex = cx + side * head_r * 0.42 + look * 5
            ey = head_cy - head_r * 1.36
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            d.ellipse([ex - head_r * 0.26, ey - head_r * 0.56,
                       ex + head_r * 0.26, ey + head_r * 0.52],
                      fill=rgba(hood, 1), outline=rgba(line_col, 1), width=int(4 * s))
            img.paste(lay, (0, 0), lay)

    # 头
    circle(img, cx + look * 5, head_cy, head_r, hood, line_col, int(4.5 * s))

    # 脸（白色面罩）
    face_r = head_r * 0.72
    face_cy = head_cy + head_r * 0.10
    circle(img, cx + look * 5, face_cy, face_r, (255, 255, 255), None, 0)

    # 眼睛：大圆点 + 高光
    eye_dx = face_r * 0.40
    eye_y = face_cy - face_r * 0.10
    blink = 1.0
    phase = (t * 0.42 + (0.3 if who == "bubu" else 0.0)) % 1.0
    if phase > 0.94:
        blink = 0.12
    for side in (-1, 1):
        ex = cx + look * 5 + side * eye_dx
        if blink < 0.5:
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).ellipse([ex - 13 * s, eye_y - 5 * s, ex + 13 * s, eye_y + 5 * s],
                                        fill=rgba((74, 58, 46), 1))
            img.paste(lay, (0, 0), lay)
        else:
            circle(img, ex, eye_y, 12.5 * s * blink, (74, 58, 46), None, 0)
            circle(img, ex - 4 * s, eye_y - 5 * s, 3.4 * s, (255, 255, 255), None, 0)

    # 腮红
    for side in (-1, 1):
        circle(img, cx + look * 5 + side * face_r * 0.62, face_cy + face_r * 0.26,
               15 * s, BLUSH, None, 0, 0.55)

    # 嘴：张嘴跟音高走
    m_y = face_cy + face_r * 0.40
    if mouth_open > 0.08:
        mw = 11 * s + 7 * s * mouth_open
        mh = 7 * s + 15 * s * mouth_open
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([cx - mw, m_y - mh / 2, cx + mw, m_y + mh / 2],
                                    fill=rgba((206, 92, 96), 1),
                                    outline=rgba(INK, 1), width=int(2.6 * s))
        img.paste(lay, (0, 0), lay)
    else:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        w2 = 15 * s
        d.arc([cx - w2, m_y - 11 * s, cx, m_y + 8 * s], 15, 165,
              fill=rgba(INK, 1), width=int(3.6 * s))
        d.arc([cx, m_y - 11 * s, cx + w2, m_y + 8 * s], 15, 165,
              fill=rgba(INK, 1), width=int(3.6 * s))
        img.paste(lay, (0, 0), lay)

    # 布布的项圈（角色识别）
    if who == "bubu":
        rounded(img, (cx - body_w * 0.30, body_cy - body_h * 0.36,
                      cx + body_w * 0.30, body_cy - body_h * 0.24),
                int(10 * s), (246, 232, 214), line_col, int(2.5 * s))
    else:
        rounded(img, (cx - body_w * 0.22, body_cy - body_h * 0.30,
                      cx + body_w * 0.22, body_cy - body_h * 0.20),
                int(9 * s), (60, 54, 50), None, 0)


# ------------------------------------------------------------------ 气泡
def bubble(img, box, who, tail_x, t_reveal, t_char, text, font_size=None):
    """圆角气泡 + 尖角尾巴 + 逐字弹出 + 说话中高亮描边。"""
    x0, y0, x1, y1 = box
    fill = (255, 255, 255) if who == "yier" else (255, 252, 246)
    edge = YIER_LINE if who == "yier" else BUBU_LINE
    k = ease_back(t_reveal)
    if k <= 0.01:
        return
    # 弹出：以底边中心缩放
    cw, ch = (x1 - x0) * k, (y1 - y0) * k
    cx = (x0 + x1) / 2
    by = y1
    b = [cx - cw / 2, by - ch, cx + cw / 2, by]
    if cw < 8 or ch < 8:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # 尾巴
    d.polygon([(tail_x - 16, b[3] - 6), (tail_x + 16, b[3] - 6), (tail_x, b[3] + 34)],
              fill=rgba(fill, 1), outline=rgba(edge, 1))
    d.rounded_rectangle([b[0], b[1], b[2], b[3]], radius=int(min(34, ch / 2)),
                        fill=rgba(fill, 1), outline=rgba(edge, 1), width=5)
    # 用同色遮掉尾巴与气泡交界的描边
    d.polygon([(tail_x - 14, b[3] - 9), (tail_x + 14, b[3] - 9), (tail_x, b[3] + 6)],
              fill=rgba(fill, 1))
    img.paste(lay, (0, 0), lay)

    inner = (b[2] - b[0]) - 46
    fs = font_size or int((y1 - y0) * 0.42)
    f = font(fs)
    while fs > 24 and text_w(text, f) > inner:
        fs -= 2
        f = font(fs)
    n = int(clamp(t_char * 16 / max(1, len(text))) * len(text) + 0.001)
    shown = text[:n]
    total_w = text_w(text, f)
    draw_text(img, ((b[0] + b[2]) / 2 - total_w / 2,
                    (b[1] + b[3]) / 2), shown, f, INK, anchor="lm")
    # 说话中的小波浪（表示正在发声）

    return fs


# ------------------------------------------------------------------ 卡片
def card(img, box, draw_radius=26, tape=True):
    """给插画加米色描边 + 圆角 + 投影 + 胶带，模拟手账卡片。"""
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0 + 6, y0 + 12, x1 + 6, y1 + 12], radius=draw_radius,
                        fill=(150, 120, 90, 40))
    lay = lay.filter(ImageFilter.GaussianBlur(10))
    img.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 - 10, y0 - 10, x1 + 10, y1 + 10], radius=draw_radius + 10,
                        fill=CARD, outline=FRAME, width=6)
    if tape:
        for tx in (x0 + 46, x1 - 46):
            tl = Image.new("RGBA", (86, 34), (0, 0, 0, 0))
            ImageDraw.Draw(tl).rectangle([0, 0, 85, 33], fill=(236, 210, 176, 205))
            tl = tl.rotate(-6 if tx < (x0 + x1) / 2 else 6, expand=True,
                           resample=Image.BICUBIC)
            img.paste(tl, (int(tx - tl.width / 2), int(y0 - 24)), tl)


def polaroid(img, src: Image.Image, box, radius=26, trim_top=0.0, fit="cover"):
    """把插画贴进卡片，返回 (scale, left, top, placed_box, trim) 以便坐标映射。

    fit="cover"：铺满卡片，超出部分裁掉；fit="contain"：整图完整放入，四周留白。
    """
    x0, y0, x1, y1 = box
    w, h = int(x1 - x0), int(y1 - y0)
    im = src.convert("RGB")
    if trim_top > 0:
        im = im.crop((0, int(im.height * trim_top), im.width, im.height))
    sw, sh = im.size
    if fit == "contain":
        scale = min(w / sw, h / sh) * 0.985
    else:
        scale = max(w / sw, h / sh) * 1.02
    im = im.resize((int(sw * scale), int(sh * scale)), Image.LANCZOS)
    if fit == "contain":
        panel = Image.new("RGB", (w, h), (255, 252, 246))
        off_x = (w - im.width) // 2
        off_y = (h - im.height) // 2
        panel.paste(im, (off_x, off_y))
        left, top = -off_x, -off_y
        im = panel
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
        img.paste(im, (int(x0), int(y0)), mask)
        return dict(scale=scale, left=left, top=top, trim=int(trim_top * src.height),
                    box=(int(x0), int(y0), int(x0) + w, int(y0) + h), size=src.size)
    left = (im.width - w) // 2
    top = int((im.height - h) * 0.42)   # 略偏上，保留角色与气泡
    im = im.crop((left, top, left + w, top + h))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    img.paste(im, (int(x0), int(y0)), mask)
    return dict(scale=scale, left=left, top=top, trim=int(trim_top * src.height),
                box=(int(x0), int(y0), int(x0) + w, int(y0) + h), size=src.size)


# ------------------------------------------------------------------ 气泡检测
def detect_bubbles(img: Image.Image):
    """在插画里找两块最大的近白色区域（原图的对白气泡），返回 (左, 右) 归一化框。

    原图气泡里已经有字；我们用自己的气泡原位覆盖，避免出现两套对白。
    """
    small = img.resize((img.width // 6, img.height // 6), Image.BILINEAR).convert("RGB")
    a = np.asarray(small).astype(np.int16)
    white = (a.min(axis=2) > 226) & ((a.max(axis=2) - a.min(axis=2)) < 26)
    h, w = white.shape
    seen = np.zeros_like(white, dtype=bool)
    comps = []
    for y in range(h):
        for x in range(w):
            if not white[y, x] or seen[y, x]:
                continue
            stack = [(y, x)]
            seen[y, x] = True
            pts = []
            while stack:
                cy, cx = stack.pop()
                pts.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and white[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            if len(pts) < 60:
                continue
            ys = [p[0] for p in pts]
            xs = [p[1] for p in pts]
            comps.append((len(pts), min(xs), min(ys), max(xs), max(ys)))
    # 描边校验：气泡外围有一圈深棕描边，云/白脸没有
    def outline_score(x0, y0, x1, y1) -> float:
        pad = 3
        ax0, ay0 = max(0, x0 - pad), max(0, y0 - pad)
        ax1, ay1 = min(img.width // 6 - 1, x1 + pad), min(img.height // 6 - 1, y1 + pad)
        ring_px = []
        for x in range(ax0, ax1 + 1):
            ring_px += [a[ay0, x], a[ay1, x]]
        for y in range(ay0, ay1 + 1):
            ring_px += [a[y, ax0], a[y, ax1]]
        ring = np.array(ring_px, dtype=np.int16)
        if len(ring) == 0:
            return 0.0
        r, g, b = ring[:, 0], ring[:, 1], ring[:, 2]
        dark = (r < 150) & (g < 150) & (b < 160)
        neutral = (np.abs(r - g) < 34) & (np.abs(g - b) < 48)
        return float((dark & neutral).mean())

    comps.sort(reverse=True)
    cands = []
    for n, x0, y0, x1, y1 in comps[:16]:
        bw, bh = (x1 - x0) / w, (y1 - y0) / h
        if bh <= 0:
            continue
        aspect = (bw * w) / (bh * h)
        area = bw * bh
        oscore = outline_score(x0, y0, x1, y1)
        # 气泡：横向扁长 + 面积适中 + 靠上 + 有深色描边
        if (1.35 <= aspect <= 8 and 0.008 <= area <= 0.16
                and y1 / h < 0.72 and oscore >= 0.0):
            cands.append((area * (0.5 + oscore), (x0 / w, y0 / h, x1 / w, y1 / h)))
    cands.sort(reverse=True)
    picked = []
    for area, box in cands:
        cx = (box[0] + box[2]) / 2
        if all(abs(cx - ((b[0] + b[2]) / 2)) > 0.25 for b in picked):
            picked.append(box)
        if len(picked) == 2:
            break
    if len(picked) < 2:
        return (0.06, 0.10, 0.42, 0.24), (0.56, 0.10, 0.94, 0.24)
    picked.sort(key=lambda b: b[0])
    return picked[0], picked[1]


def clean_bubble(img: Image.Image, box, radius=22, fill=(255, 255, 255), edge=(150, 120, 96)):
    """把原图气泡里的字擦掉，重铺一块同色圆角底（保留一点描边感）。"""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    w, h = x1 - x0, y1 - y0
    if w < 12 or h < 12:
        return
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius,
                                          fill=rgba(fill, 1))
    img.paste(lay, (x0, y0), lay)


# 人工校准（首轮用 detect_bubbles + 预览图核对；坐标是图片内的归一化框）
# 顺序：(一二气泡, 布布气泡)；一二=白色在左，布布=棕色在右
BUBBLE_RECTS = {
    # A = 一二（左），B = 布布（右）；数值来自原图白色气泡连通域的紧致外框
    "111": ((0.084, 0.133, 0.396, 0.270), (0.674, 0.320, 0.950, 0.448)),
    "112": ((0.168, 0.172, 0.463, 0.307), (0.601, 0.205, 0.872, 0.328)),
    "113": ((0.128, 0.268, 0.379, 0.375), (0.621, 0.219, 0.894, 0.337)),
    "114": ((0.117, 0.253, 0.469, 0.384), (0.617, 0.404, 0.930, 0.531)),
    "115": ((0.102, 0.131, 0.504, 0.282), (0.555, 0.214, 0.930, 0.352)),
    "116": ((0.152, 0.482, 0.475, 0.622), (0.550, 0.413, 0.872, 0.553)),
    "117": ((0.121, 0.157, 0.521, 0.337), (0.596, 0.323, 0.961, 0.492)),
    "118": ((0.161, 0.130, 0.470, 0.275), (0.594, 0.198, 0.886, 0.335)),
    "119": ((0.117, 0.295, 0.461, 0.424), (0.578, 0.306, 0.902, 0.428)),
    "120": ((0.161, 0.170, 0.470, 0.325), (0.597, 0.210, 0.879, 0.350)),
}


def refine_rect(img: Image.Image, seed, tol=0.60):
    """以手工框为种子，把框收紧到真实的白色气泡（连通域 bbox）。"""
    from collections import deque
    sw, sh = img.size
    u0, v0, u1, v1 = seed
    px0, py0 = int(u0 * sw), int(v0 * sh)
    px1, py1 = int(u1 * sw), int(v1 * sh)
    mx, my = int((px1 - px0) * tol), int((py1 - py0) * tol)
    x0, y0 = max(0, px0 - mx), max(0, py0 - my)
    x1, y1 = min(sw, px1 + mx), min(sh, py1 + my)
    a = np.asarray(img.convert("RGB").crop((x0, y0, x1, y1))).astype(np.int16)
    h, w = a.shape[:2]
    white = (a.min(axis=2) >= 232) & ((a.max(axis=2) - a.min(axis=2)) <= 18)
    seen = np.zeros_like(white, dtype=bool)
    best = None
    for sy in range(0, h, 2):
        for sx in range(0, w, 2):
            if not white[sy, sx] or seen[sy, sx]:
                continue
            q = deque([(sy, sx)])
            seen[sy, sx] = True
            n = 0
            bx0, by0, bx1, by1 = sx, sy, sx, sy
            while q:
                cy, cx = q.popleft()
                n += 1
                bx0, by0 = min(bx0, cx), min(by0, cy)
                bx1, by1 = max(bx1, cx), max(by1, cy)
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and white[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
            if n < 400:
                continue
            # 必须覆盖种子中心
            scx, scy = (px0 + px1) / 2 - x0, (py0 + py1) / 2 - y0
            if not (bx0 - 12 <= scx <= bx1 + 12 and by0 - 12 <= scy <= by1 + 12):
                continue
            if best is None or n > best[0]:
                best = (n, bx0, by0, bx1, by1)
    if best is None:
        return seed
    _, bx0, by0, bx1, by1 = best
    return ((x0 + bx0) / sw, (y0 + by0) / sh, (x0 + bx1) / sw, (y0 + by1) / sh)


def map_rect(m, r, pad=0.0):
    """把原图里的归一化框，映射到画布坐标。"""
    sw, sh = m["size"]
    u0, v0, u1, v1 = r
    x0 = u0 * sw * m["scale"] - m["left"] + m["box"][0]
    x1 = u1 * sw * m["scale"] - m["left"] + m["box"][0]
    ty = m["trim"]
    y0 = (v0 * sh - ty) * m["scale"] - m["top"] + m["box"][1]
    y1 = (v1 * sh - ty) * m["scale"] - m["top"] + m["box"][1]
    px = (x1 - x0) * pad
    py = (y1 - y0) * pad
    return (x0 - px, y0 - py, x1 + px, y1 + py)


def speak_in_bubble(img: Image.Image, rect, text, who, t_char, speaking, size_hint=None):
    """在原图气泡内换字：先擦掉原字，再写我们的对白；说话时加一圈柔和高亮。"""
    x0, y0, x1, y1 = [int(round(v)) for v in rect]
    w, h = x1 - x0, y1 - y0
    if w < 20 or h < 16:
        return
    # 擦字：只内缩一点点，别盖住气泡描边
    inset_x = int(round(w * 0.030)) + 2
    inset_y = int(round(h * 0.085)) + 2
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(
        [inset_x, inset_y, w - inset_x, h - inset_y],
        radius=int(min(w, h) * 0.34), fill=rgba((255, 255, 255), 1))
    img.paste(lay, (x0, y0), lay)
    # 写字：自适应字号（宽、高都要塞得下）
    avail = w - inset_x * 2 - 22
    avail_h = h - inset_y * 2 - 10
    fs = size_hint or int(avail_h * 0.84)
    f = font(fs)

    def th(f):
        b = f.getbbox("国")
        return b[3] - b[1]

    while fs > 18 and (text_w(text, f) > avail or th(f) > avail_h):
        fs -= 2
        f = font(fs)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    n = int(clamp(t_char * 15 / max(1, len(text))) * len(text) + 0.001)
    shown = text[:n]
    # 未开口时先淡淡地印着（观众能预读），开口逐字变实
    revealed = clamp((n + 1) / max(1, len(text)))
    alpha = 0.34 if speaking < 0.5 else 1.0
    if speaking < 0.5 and n == 0:
        draw_text(layer, (w / 2 - text_w(text, f) / 2, h / 2), text, f, INK,
                  anchor="lm", alpha=alpha)
    else:
        draw_text(layer, (w / 2 - text_w(shown, f) / 2, h / 2), shown, f, INK, anchor="lm")
    img.paste(layer, (x0, y0), layer)
    # 说话中的柔和高亮圈
    if speaking > 0.01:
        lay2 = Image.new("RGBA", (w + 26, h + 26), (0, 0, 0, 0))
        ImageDraw.Draw(lay2).rounded_rectangle(
            [10, 10, w + 15, h + 15], radius=int(min(w, h) * 0.34),
            outline=rgba(ACCENT, 0.85 * speaking), width=6)
        lay2 = lay2.filter(ImageFilter.GaussianBlur(3))
        img.paste(lay2, (x0 - 13, y0 - 13), lay2)


def dialogue_panel(img, box, text, who, t_char, speaking, label, active):
    """横屏用：右侧一块大对白牌，逐字出现（原图小气泡太小，读不清）。"""
    x0, y0, x1, y1 = box
    w, h = int(x1 - x0), int(y1 - y0)
    fill = (255, 255, 255) if who == "yier" else (255, 251, 244)
    edge = (198, 172, 146)
    accent = ACCENT if who == "yier" else BUBU_LINE
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0 + 5, y0 + 10, x1 + 5, y1 + 10], radius=34,
                        fill=(150, 120, 90, 38))
    img.paste(lay.filter(ImageFilter.GaussianBlur(9)), (0, 0), lay.filter(ImageFilter.GaussianBlur(9)))
    # 说话方：实心边 + 加粗；未说话：淡
    a = 1.0 if active else 0.55
    lay2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d2 = ImageDraw.Draw(lay2)
    d2.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=rgba(fill, a),
                         outline=rgba(accent if speaking > 0.5 else edge, a),
                         width=7 if speaking > 0.5 else 4)
    # 左侧色条 + 说话人名牌
    d2.rounded_rectangle([x0 + 6, y0 + 22, x0 + 18, y1 - 22], radius=6,
                         fill=rgba(accent, 1 if active else 0.5))
    img.paste(lay2, (0, 0), lay2)
    f_lab = font(30, "bold")
    draw_text(img, (x0 + 44, y0 + 34), label, f_lab,
              accent if active else INK_SOFT, alpha=a)
    # 台词：自适应单行/两行
    pad_l, pad_r = 44, 34
    avail = w - pad_l - pad_r
    top = y0 + 86
    avail_h = y1 - top - 22
    fs = int(avail_h * 0.72)
    f = font(fs)
    while fs > 22 and text_w(text, f) > avail:
        fs -= 2
        f = font(fs)
    n = int(clamp(t_char * 15 / max(1, len(text))) * len(text) + 0.001)
    shown = text[:n]
    if active:
        draw_text(img, (x0 + pad_l, (top + avail_h / 2)), shown, f, INK, anchor="lm")
    else:
        draw_text(img, (x0 + pad_l, (top + avail_h / 2)), text, f, INK, anchor="lm",
                  alpha=0.42)
    return fs
