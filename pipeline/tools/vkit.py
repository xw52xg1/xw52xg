"""vkit — 确定性视觉工具包。

设计目标（融合六个仓库的长处）：
* Remotion：时间轴是纯函数 f(frame) → 像素，可复现、可并帧；
* HyperFrames：HTML/CSS 式的设计令牌与层叠，但落地为栅格；
* Pixelle-Video：模板化的版式与配色体系；
* rea-video：镜头级信息密度，每个画面只讲一件事；
* SVD：中文排版、字幕层级、声音可视化；
* craft-anything：先定"对照标准"，再逐帧核对（见 verify.py）。

所有绘制都是确定性的：没有随机抖动，噪声由帧号哈希得到。
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"

# ---------------------------------------------------------------- 设计令牌

INK = (10, 13, 20)
SHADE = (16, 21, 32)
PAPER = (240, 245, 252)
MUTED = (150, 163, 184)
DIM = (92, 104, 124)
CYAN = (76, 215, 246)
VIOLET = (139, 123, 247)
AMBER = (255, 194, 71)
MINT = (107, 227, 162)
ROSE = (255, 122, 158)
BLUE = (94, 160, 255)

ACCENTS = [CYAN, VIOLET, AMBER, MINT, ROSE, BLUE]

REPO_COLORS = {
    "rea-video": CYAN,
    "craft-anything": VIOLET,
    "Pixelle-Video": AMBER,
    "Remotion": MINT,
    "HyperFrames": ROSE,
    "stickman-video-director": BLUE,
}


# ---------------------------------------------------------------- 数学与缓动

def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def progress(t: float, start: float, dur: float) -> float:
    if dur <= 0:
        return 1.0
    return clamp((t - start) / dur)


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t: float) -> float:
    t = clamp(t)
    return 3 * t * t - 2 * t * t * t


def ease_out_back(t: float, s: float = 1.32) -> float:
    t = clamp(t)
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2


def spring(t: float, damping: float = 9.0, freq: float = 15.0) -> float:
    """欠阻尼弹簧：入场带轻微回弹，与 Remotion spring() 同族。"""
    t = max(0.0, t)
    return 1 - math.exp(-damping * t) * math.cos(freq * t)


def mix(c1, c2, t: float):
    t = clamp(t)
    return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1[:3], c2[:3]))


def alpha(c, a: float):
    return (c[0], c[1], c[2], int(round(clamp(a) * 255)))


def hash01(*nums) -> float:
    """确定性伪随机（跨进程一致，不依赖 random 状态）。"""
    x = 0.0
    for i, n in enumerate(nums):
        x += (n + 1) * (i + 1) * 12.9898
    return (math.sin(x) * 43758.5453) % 1.0


# ---------------------------------------------------------------- 字体

def has_cjk(s: str) -> bool:
    return any(ord(ch) > 0x2E80 for ch in s)


def _weight_for(s: str, weight: str) -> str:
    """mono/latin 没有中文字形时自动回退到 CJK 字重，避免出现方框。"""
    if weight in ("mono", "latin") and has_cjk(s):
        return "medium"
    if weight == "display" and has_cjk(s):
        return "black"
    return weight


@lru_cache(maxsize=256)
def font(size: int, weight: str = "sans") -> ImageFont.FreeTypeFont:
    table = {
        "sans": "NotoSansSC_400Regular.ttf",
        "medium": "NotoSansSC_700Bold.ttf",
        "bold": "NotoSansSC_700Bold.ttf",
        "black": "NotoSansSC_900Black.ttf",
        "display": "NotoSansSC_900Black.ttf",
        "mono": "DMSans-Bold.ttf",
    }
    path = FONT_DIR / table.get(weight, "NotoSansSC_400Regular.ttf")
    return ImageFont.truetype(str(path), size)


def text_size(s: str, f: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = f.getbbox(s or " ")
    return box[2] - box[0], box[3] - box[1]


CJK_PUNCT_HEAD = "，。！？、：；）」』】》”’…—,.!?:;)]}"
CJK_PUNCT_TAIL = "（「『【《“‘([{"


def wrap(s: str, f: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    """中英混排折行：汉字逐字断行，拉丁按词断行，避免标点出现在行首。"""
    lines: list[str] = []
    cur = ""
    tokens: list[str] = []
    buf = ""
    for ch in s:
        if ch.isascii() and (ch.isalnum() or ch in "-_./+"):
            buf += ch
        else:
            if buf:
                tokens.append(buf)
                buf = ""
            tokens.append(ch)
    if buf:
        tokens.append(buf)
    for tok in tokens:
        if tok == "\n":
            lines.append(cur)
            cur = ""
            continue
        probe = cur + tok
        if text_size(probe, f)[0] > max_w and cur:
            if tok and tok[0] in CJK_PUNCT_HEAD and lines:
                lines[-1] = lines[-1] + tok
                cur = ""
            elif tok and tok[0] in CJK_PUNCT_HEAD and len(cur) > 1:
                cur = cur + tok
            else:
                lines.append(cur)
                cur = tok
        else:
            cur = probe
    if cur:
        lines.append(cur)
    return [ln for ln in lines if ln != ""] or [""]


# ---------------------------------------------------------------- 画布

class Canvas:
    """RGB 基座 + 局部 RGBA 图层，避免半透明覆盖时的 alpha 覆盖问题。"""

    def __init__(self, w: int, h: int, bg=INK):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w, h), bg)
        self.d = ImageDraw.Draw(self.img)

    # -- 图层
    def layer(self, box: tuple[int, int, int, int] | None = None):
        return _Layer(self, box)

    def composite(self, lay: Image.Image, pos=(0, 0)):
        if lay.mode != "RGBA":
            lay = lay.convert("RGBA")
        self.img.paste(lay, (int(pos[0]), int(pos[1])), lay)

    # -- 背景
    _grad_cache: dict = {}

    def gradient(self, top, bottom, steps: int = 240):
        key = (self.w, self.h, top, bottom)
        if key in Canvas._grad_cache:
            self.img = Canvas._grad_cache[key].copy()
            self.d = ImageDraw.Draw(self.img)
            return
        grad = Image.new("RGB", (1, steps))
        gd = ImageDraw.Draw(grad)
        for i in range(steps):
            gd.line([(0, i), (1, i)], fill=mix(top, bottom, i / (steps - 1)))
        self.img = grad.resize((self.w, self.h), Image.BILINEAR)
        Canvas._grad_cache[key] = self.img.copy()
        self.d = ImageDraw.Draw(self.img)

    _glow_cache: dict = {}

    def radial(self, center, radius, color, strength=1.0):
        """单次高斯衰减：alpha = strength * exp(-(d/r)^2)，绝不叠加过曝。"""
        key = (self.w, self.h, tuple(int(v) for v in center), int(radius))
        if key not in Canvas._glow_cache:
            yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
            d2 = ((xx - center[0]) ** 2 + (yy - center[1]) ** 2) / max(1, radius ** 2)
            Canvas._glow_cache[key] = np.exp(-d2 * 2.2)
        mask = Canvas._glow_cache[key]
        a_max = int(round(255 * clamp(strength)))
        if a_max <= 0:
            return
        la = Image.fromarray((mask * a_max).astype(np.uint8), "L")
        solid = Image.new("RGB", (self.w, self.h), color[:3])
        self.img.paste(solid, (0, 0), la)
        self.d = ImageDraw.Draw(self.img)

    def grid(self, step=90, color=(255, 255, 255), a=10, drift=0.0):
        lay = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        x = (drift % step) - step
        while x < self.w + step:
            ld.line([(x, 0), (x, self.h)], fill=alpha(color, a / 255))
            x += step
        y = 0
        while y < self.h + step:
            ld.line([(0, y), (self.w, y)], fill=alpha(color, a / 255))
            y += step
        self.composite(lay)

    _noise_cache: dict = {}

    def grain(self, frame: int, amount=6):
        key = (self.w, self.h, amount)
        if key not in Canvas._noise_cache:
            rng = np.random.default_rng(9173)
            Canvas._noise_cache[key] = rng.integers(-amount, amount + 1,
                                                    (max(2, self.h // 3), max(2, self.w // 3)),
                                                    dtype=np.int16)
        small = Canvas._noise_cache[key]
        off = (frame * 37) % max(1, small.shape[0] - 1)
        rolled = np.roll(small, off, axis=0)
        noise = Image.fromarray((128 + rolled).astype(np.uint8)).resize(
            (self.w, self.h), Image.BILINEAR)
        noise = noise.convert("RGB")
        self.img = Image.blend(self.img, noise, 0.035)
        self.d = ImageDraw.Draw(self.img)

    def vignette(self, strength=0.55):
        mask = Image.new("L", (self.w, self.h), 0)
        md = ImageDraw.Draw(mask)
        pad_x, pad_y = int(self.w * 0.16), int(self.h * 0.16)
        md.ellipse([-pad_x, -pad_y, self.w + pad_x, self.h + pad_y], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(self.w * 0.06))
        dark = Image.new("RGB", (self.w, self.h), (0, 0, 0))
        self.img = Image.composite(self.img, Image.blend(self.img, dark, strength), mask)
        self.d = ImageDraw.Draw(self.img)

    # -- 形状
    def rect(self, box, fill=None, r=0, outline=None, width=2, a=1.0):
        if fill is None and outline is None:
            return
        x0, y0, x1, y1 = box
        if x1 - x0 < 1.5 or y1 - y0 < 1.5:
            return
        if r <= 0 and a >= 1.0:
            self.d.rectangle(box, fill=fill, outline=outline, width=width)
            return
        lay = Image.new("RGBA", (int(box[2] - box[0]) + 2, int(box[3] - box[1]) + 2), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        local = [1, 1, lay.width - 2, lay.height - 2]
        ld.rounded_rectangle(local, radius=max(1, r),
                             fill=alpha(fill, a) if fill else None,
                             outline=alpha(outline, a) if outline else None,
                             width=int(width))
        self.composite(lay, (box[0] - 1, box[1] - 1))

    def circle(self, center, r, fill=None, outline=None, width=2, a=1.0):
        if r < 0.5:
            return
        lay = Image.new("RGBA", (int(r * 2) + 4, int(r * 2) + 4), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.ellipse([2, 2, lay.width - 3, lay.height - 3],
                   fill=alpha(fill, a) if fill else None,
                   outline=alpha(outline, a) if outline else None, width=width)
        self.composite(lay, (center[0] - r - 2, center[1] - r - 2))

    def line(self, pts, fill, width=3, a=1.0, cap="round"):
        if len(pts) < 2:
            return
        lay = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.line([tuple(p) for p in pts], fill=alpha(fill, a), width=int(width), joint="curve")
        for p in (pts[0], pts[-1]):
            if cap == "round":
                ld.ellipse([p[0] - width / 2, p[1] - width / 2,
                            p[0] + width / 2, p[1] + width / 2], fill=alpha(fill, a))
        self.composite(lay)

    def glow(self, draw_fn, radius=18, strength=0.85):
        """先画到独立图层，模糊后叠加，再做清晰主体。"""
        lay = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(lay))
        blur = lay.filter(ImageFilter.GaussianBlur(radius))
        self.composite(Image.blend(Image.new("RGBA", lay.size, (0, 0, 0, 0)), blur, strength))
        self.composite(lay)

    # -- 文字
    def text(self, xy, s, size=40, weight="sans", fill=PAPER, anchor="la", a=1.0,
             spacing=1.0, stroke=0, stroke_fill=None, track=0.0):
        if not s:
            return
        weight = _weight_for(s, weight)
        f = font(size, weight)
        if track:
            total = sum(text_size(ch, f)[0] for ch in s) + track * max(0, len(s) - 1)
            x0, y0 = xy
            if anchor in ("ma", "mm", "ms"):
                x0 -= total / 2
            elif anchor in ("ra", "rm", "rs"):
                x0 -= total
            for ch in s:
                self.text((x0, y0), ch, size, weight, fill, anchor, a, 1.0, stroke, stroke_fill)
                x0 += text_size(ch, f)[0] + track
            return
        if a >= 1.0 and spacing == 1.0 and stroke == 0:
            self.d.text(xy, s, font=f, fill=fill, anchor=anchor)
            return
        w, h = text_size(s, f)
        pad = int(size * 0.4) + stroke
        lay = Image.new("RGBA", (w + pad * 2, int(h * spacing) + pad * 2 + size // 2), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        if spacing == 1.0:
            ld.text((pad, pad), s, font=f, fill=alpha(fill, a),
                    stroke_width=stroke, stroke_fill=stroke_fill)
        else:
            y = pad
            for ch in s:
                ld.text((pad, y), ch, font=f, fill=alpha(fill, a))
                y += int(size * spacing)
        bbox = lay.getbbox() or (0, 0, lay.width, lay.height)
        x, y = xy
        if "m" in anchor[0:1] or anchor in ("ma", "mm", "ms"):
            x -= (bbox[2] - bbox[0]) / 2 + pad
        elif anchor in ("ra", "rm", "rs"):
            x -= (bbox[2] - bbox[0]) + pad
        else:
            x -= pad
        if anchor[1:] in ("m",) or anchor in ("mm", "cm", "rm"):
            y -= (bbox[3] - bbox[1]) / 2 + pad
        elif anchor[1:] in ("s", "b") or anchor in ("ms", "rs"):
            y -= (bbox[3] - bbox[1]) + pad
        else:
            y -= pad
        self.composite(lay, (x, y))

    def text_block(self, xy, lines, size=40, weight="sans", fill=PAPER, max_w=1000,
                   line_gap=1.28, a=1.0, anchor="la"):
        lines = sum((wrap(ln, font(size, _weight_for(ln, weight)), max_w) for ln in lines), [])
        f = font(size, weight)
        lh = int(size * line_gap)
        for i, ln in enumerate(lines):
            self.text((xy[0], xy[1] + i * lh), ln, size, weight, fill, anchor, a)
        return len(lines) * lh

    def typewriter(self, xy, s, t, cps=26, size=40, weight="sans", fill=PAPER, anchor="la"):
        """逐字打印；遇到换行符时下移一行。"""
        n = int(clamp(t * cps / max(1, len(s))) * len(s))
        shown = s[:n]
        x, y = xy
        lh = int(size * 1.42)
        for line in shown.split("\n"):
            if line:
                self.text((x, y), line, size, weight, fill, anchor)
            y += lh


class _Layer:
    def __init__(self, canvas: Canvas, box):
        self.canvas = canvas
        self.box = box
        if box:
            x0, y0, x1, y1 = box
            self.img = Image.new("RGBA", (int(x1 - x0), int(y1 - y0)), (0, 0, 0, 0))
            self.pos = (x0, y0)
        else:
            self.img = Image.new("RGBA", (canvas.w, canvas.h), (0, 0, 0, 0))
            self.pos = (0, 0)
        self.d = ImageDraw.Draw(self.img)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.canvas.composite(self.img, self.pos)


# ---------------------------------------------------------------- 常用组件

def chip(c: Canvas, xy, label, color, size=28, pad=(22, 12), a=1.0, dot=True):
    f = font(size)
    w, h = text_size(label, f)
    w += pad[0] * 2 + (size * 0.85 if dot else 0)
    h += pad[1] * 2
    x, y = xy
    c.rect([x, y, x + w, y + h], fill=(255, 255, 255), r=h // 2, a=0.06 * a)
    c.rect([x, y, x + w, y + h], outline=color, r=h // 2, width=2, a=0.55 * a)
    tx = x + pad[0]
    if dot:
        c.circle((tx + size * 0.24, y + h / 2), size * 0.2, fill=color, a=a)
        tx += size * 0.85
    c.text((tx, y + h / 2), label, size, "sans", color, anchor="lm", a=a)
    return w, h


def caption(c: Canvas, box, lines, t_local, color=CYAN, size=None, highlight=None,
            keyword_color=None, a=1.0):
    """底部字幕：半透明底板 + 左侧强调条 + 逐行淡入，关键词高亮。"""
    x0, y0, x1, y1 = box
    if size is None:
        size = max(26, int((y1 - y0) * 0.42))
    f = font(size)
    max_w = x1 - x0 - size * 2
    wrapped = sum((wrap(ln, f, max_w) for ln in lines), [])
    lh = int(size * 1.34)
    block_h = lh * len(wrapped)
    ax = x0
    ay = y0 + (y1 - y0 - block_h) / 2
    c.rect([x0 - size * 0.6, ay - size * 0.45, x1 + size * 0.6, ay + block_h + size * 0.35],
           fill=INK, r=int(size * 0.5), a=0.62 * a)
    c.rect([x0 - size * 0.6, ay - size * 0.1, x0 - size * 0.6 + max(5, size * 0.09),
            ay + block_h + size * 0.05], fill=color, r=3, a=0.95 * a)
    for i, ln in enumerate(wrapped):
        appear = clamp((t_local - i * 0.12) / 0.26)
        ty = ay + i * lh
        if not highlight or keyword_color is None:
            c.text((ax, ty), ln, size, "sans", PAPER, a=appear * a)
            continue
        # 关键词高亮：按字符流式排版
        cur_x = ax
        for ch in ln:
            w_ch = text_size(ch, f)[0]
            col = keyword_color if ch in highlight else PAPER
            c.text((cur_x, ty), ch, size, "sans", col, a=appear * a)
            cur_x += w_ch


def progress_bar(c: Canvas, box, p, color=CYAN, a=1.0):
    x0, y0, x1, y1 = box
    c.rect([x0, y0, x1, y1], fill=(255, 255, 255), r=(y1 - y0) // 2, a=0.10 * a)
    if p > 0:
        c.rect([x0, y0, x0 + (x1 - x0) * clamp(p), y1], fill=color,
               r=(y1 - y0) // 2, a=0.9 * a)


def scene_chip(c: Canvas, xy, idx, total, label, color=CYAN):
    x, y = xy
    c.text((x, y), f"{idx:02d}", 22, "mono", color)
    c.text((x + 46, y + 2), f"/ {total:02d}", 20, "mono", DIM)
    c.text((x + 118, y + 1), label.upper(), 20, "mono", MUTED)
    c.line([(x, y + 40), (x + 118 + text_size(label.upper(), font(20))[0], y + 40)],
           color, 1.5, 0.35)


def keyline(c: Canvas, box, color=CYAN, a=1.0, r=18):
    x0, y0, x1, y1 = box
    c.rect([x0, y0, x1, y1], fill=(255, 255, 255), r=r, a=0.035 * a)
    c.rect([x0, y0, x1, y1], outline=(255, 255, 255), r=r, width=1.5, a=0.10 * a)
    c.rect([x0, y0, x0 + 4, y1], fill=color, r=2, a=0.85 * a)


def arrow(c: Canvas, p0, p1, color, width=3, a=1.0, head=13, dash=None):
    x0, y0 = p0
    x1, y1 = p1
    ang = math.atan2(y1 - y0, x1 - x0)
    if dash:
        seg = math.hypot(x1 - x0, y1 - y0)
        n = max(2, int(seg / (dash * 2)))
        for i in range(n):
            s0 = i * 2 * dash
            s1 = min(seg, s0 + dash)
            c.line([(x0 + math.cos(ang) * s0, y0 + math.sin(ang) * s0),
                    (x0 + math.cos(ang) * s1, y0 + math.sin(ang) * s1)], color, width, a)
    else:
        c.line([(x0, y0), (x1, y1)], color, width, a)
    c.line([(x1, y1),
            (x1 - head * math.cos(ang - 0.42), y1 - head * math.sin(ang - 0.42))], color, width, a)
    c.line([(x1, y1),
            (x1 - head * math.cos(ang + 0.42), y1 - head * math.sin(ang + 0.42))], color, width, a)


def dot_grid(c: Canvas, box, cols=6, rows=3, color=CYAN, a=0.25, r=3, phase=0.0):
    x0, y0, x1, y1 = box
    for i in range(cols):
        for j in range(rows):
            x = x0 + (x1 - x0) * (i + 0.5) / cols
            y = y0 + (y1 - y0) * (j + 0.5) / rows
            pulse = 0.5 + 0.5 * math.sin(phase * 2 + (i + j) * 0.6)
            c.circle((x, y), r * (0.6 + 0.5 * pulse), fill=color, a=a * (0.35 + 0.65 * pulse))


# ---------------------------------------------------------------- 火柴人

def stickman(c: Canvas, xy, scale=1.0, phase=0.0, color=PAPER, width=None, wave=0.0,
             lean=0.0, hat=False, accent=CYAN):
    """SVD 风格的线稿角色：圆头 + 单线躯干 + 关节肢体。"""
    x, y = xy
    s = scale
    w = width or max(3, int(7 * s))
    bob = math.sin(phase * 2 * math.pi) * 3 * s
    hip = (x, y + 40 * s + bob)
    neck = (x + lean * 10 * s, y - 30 * s + bob)
    head_r = 20 * s
    head = (neck[0], neck[1] - head_r - 6 * s)
    c.line([hip, neck], color, w)
    c.circle(head, head_r, fill=None, outline=color, width=w)
    # 手臂
    swing = math.sin(phase * 2 * math.pi)
    for side in (-1, 1):
        sh = (neck[0], neck[1] + 6 * s)
        if side == 1 and wave:
            ang = -1.9 + wave * 0.5 * math.sin(phase * 4 * math.pi)
            elbow = (sh[0] + 26 * s * math.cos(ang + 0.9), sh[1] + 26 * s * math.sin(ang + 0.9))
            hand = (elbow[0] + 24 * s * math.cos(ang), elbow[1] + 24 * s * math.sin(ang))
        else:
            ang = math.pi / 2 + side * 0.55 + swing * side * 0.5
            elbow = (sh[0] + 26 * s * math.cos(ang), sh[1] + 26 * s * math.sin(ang))
            hand = (elbow[0] + 24 * s * math.cos(ang + side * 0.25),
                    elbow[1] + 24 * s * math.sin(ang + side * 0.25))
        c.line([sh, elbow, hand], color, w)
        if wave and side == 1:
            c.circle(hand, 4.5 * s, fill=accent)
    # 腿
    for side in (-1, 1):
        ang = math.pi / 2 + side * 0.30 + swing * side * 0.55
        knee = (hip[0] + 30 * s * math.cos(ang), hip[1] + 30 * s * math.sin(ang))
        foot = (knee[0] + 28 * s * math.cos(ang - side * 0.18),
                knee[1] + 28 * s * math.sin(ang - side * 0.18))
        c.line([hip, knee, foot], color, w)
    if hat:
        c.line([(head[0] - head_r * 0.9, head[1] - head_r * 0.55),
                (head[0] + head_r * 0.9, head[1] - head_r * 0.55)], accent, w)
        c.rect([head[0] - head_r * 0.55, head[1] - head_r * 1.5,
                head[0] + head_r * 0.55, head[1] - head_r * 0.5], fill=accent, r=int(4 * s))


# ---------------------------------------------------------------- 能量与频谱

def waveform(c: Canvas, box, samples, color=CYAN, width=3, a=1.0, mirrored=True,
             window=None, playhead=None):
    x0, y0, x1, y1 = box
    mid = (y0 + y1) / 2
    amp = (y1 - y0) / 2
    n = len(samples)
    if n < 2:
        return
    step = (x1 - x0) / (n - 1)
    pts_top, pts_bot = [], []
    for i, v in enumerate(samples):
        x = x0 + i * step
        h = amp * clamp(abs(v), 0, 1)
        pts_top.append((x, mid - h))
        pts_bot.append((x, mid + h))
    c.line(pts_top, color, width, a)
    if mirrored:
        c.line(pts_bot, color, width, a * 0.5)
    if playhead is not None:
        xp = x0 + (x1 - x0) * clamp(playhead)
        c.line([(xp, y0 - 8), (xp, y1 + 8)], PAPER, 2, 0.75)


def spectrum(c: Canvas, box, levels, color=CYAN, gap=6, a=1.0, r=4):
    x0, y0, x1, y1 = box
    n = len(levels)
    bw = (x1 - x0) / n - gap
    for i, v in enumerate(levels):
        h = (y1 - y0) * clamp(v)
        x = x0 + i * (bw + gap)
        c.rect([x, y1 - h, x + bw, y1], fill=mix(color, PAPER, 0.15 * v), r=r, a=a)


# ---------------------------------------------------------------- 画面装饰

def bg_dark(c: Canvas, frame: int, tint=CYAN, drift=0.0):
    """干净的深色底：竖向微渐变 + 一点色温 + 细网格 + 暗角 + 颗粒。"""
    c.gradient((13, 17, 27), (7, 9, 14))
    c.radial((int(c.w * 0.16), int(c.h * 0.10)), int(c.w * 0.55), tint, strength=0.055)
    c.radial((int(c.w * 0.92), int(c.h * 0.98)), int(c.w * 0.50), VIOLET, strength=0.045)
    c.grid(step=int(c.h / 12), color=PAPER, a=7, drift=drift)
    c.vignette(0.80)
    c.grain(frame, 5)


def safe_box(w: int, h: int, margin_ratio=0.055, reserve=0.235):
    """安全排版区：默认在底部预留字幕带，避免正文与字幕打架。"""
    mx = int(w * margin_ratio)
    my = int(h * margin_ratio)
    return (mx, my, w - mx, int(h * (1 - reserve)))


def lower_third(c: Canvas, box, title, sub, color, t_local, a=1.0):
    x0, y0, x1, y1 = box
    reveal = ease_out_cubic(progress(t_local, 0, 0.5))
    c.rect([x0, y0, x0 + (x1 - x0) * reveal, y1], fill=INK, r=14, a=0.55 * a)
    c.rect([x0, y0, x0 + 5 * reveal, y1], fill=color, r=2, a=0.9 * a)
    if reveal > 0.55:
        c.text((x0 + 24, y0 + (y1 - y0) * 0.32), title, 30, "sans", PAPER, anchor="lm", a=a)
        c.text((x0 + 24, y0 + (y1 - y0) * 0.72), sub, 22, "mono", color, anchor="lm", a=a * 0.9)
