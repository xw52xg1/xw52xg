#!/usr/bin/env python3
"""一二布布 · 动物头套对白漫画 → 视频

一条时间轴，两种排版：
* 竖屏 1080×1920（主版，适合抖音/小红书）
* 横屏 1920×1080（副版，更适合播放器/网页）

每个「节拍」= 一句对白：先亮气泡 + 逐字弹出 + 角色张嘴，停顿后再进入下一句。
角色音色来自 ip_audio/seg/<role>/NN.wav（同一角色整片一次合成后切分，音色固定）。
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(BASE / "pipeline" / "tools"))

import ipcard as C  # noqa: E402
from ipcard import circle, rounded  # noqa: E402
from media import ffmpeg_bin  # noqa: E402

FPS = 30

# 第 12 轮 · 十张图与对白（顺序 = 对白清单顺序）
SCENES = [
    dict(id="111", file="111_小兔邮差.png", title="小兔邮差", a="有你的信！", b="装满想念！"),
    dict(id="112", file="112_小鸭泡泡.png", title="小鸭泡泡", a="抓住泡泡！", b="抓住快乐！"),
    dict(id="113", file="113_青蛙音乐会.png", title="青蛙音乐会", a="开演啦！", b="听众就位！"),
    dict(id="114", file="114_蜜蜂面包店.png", title="蜜蜂面包店", a="甜度够吗？", b="你最甜！"),
    dict(id="115", file="115_猫咪看书.png", title="猫咪看书", a="读到哪里啦？", b="读到喜欢你！"),
    dict(id="116", file="116_小羊云朵.png", title="小羊云朵", a="那朵云像你！", b="圆圆的呀！"),
    dict(id="117", file="117_恐龙整理术.png", title="恐龙整理术", a="玩具归位！", b="我也归位！"),
    dict(id="118", file="118_狐狸枫叶伞.png", title="狐狸枫叶伞", a="风有点凉！", b="靠近一点！"),
    dict(id="119", file="119_企鹅热可可.png", title="企鹅热可可", a="手手好冷！", b="可可暖暖！"),
    dict(id="120", file="120_小熊猫星星.png", title="小熊猫星星", a="许什么愿？", b="每天有你！"),
]

OPEN_TITLE = "一二布布 · 动物头套对白"
CLOSING = "一二布布 · 第 12 轮\n十张图，十句对白\n明天也要开开心心呀"


# ------------------------------------------------------------------ 时间轴
def build_timeline() -> dict:
    segs = json.loads((BASE / "ip_audio" / "segments.json").read_text())

    def d(role, i):
        return segs[role][i]["dur"]

    t = 0.0
    beats = []
    # 开场
    open_dur = 1.55
    beats.append({"kind": "open", "start": t, "end": t + open_dur, "dur": open_dur,
                  "scene": None})
    t += open_dur
    for i, sc in enumerate(SCENES):
        a, b = d("yier", i), d("bubu", i)
        # 气泡弹出 0.26s，A 说完停 0.16s，B 说完停 0.42s
        beat = 0.26 + a + 0.16 + b + 0.42
        beats.append({"kind": "beat", "start": t, "end": t + beat, "dur": beat,
                      "scene": i, "bubble_t": 0.02, "a_start": 0.18,
                      "b_start": 0.18 + a + 0.16, "a_dur": a, "b_dur": b})
        t += beat
    close_dur = 3.5
    beats.append({"kind": "close", "start": t, "end": t + close_dur, "dur": close_dur,
                  "scene": None})
    t += close_dur
    return {"beats": beats, "duration": round(t, 3), "segments": segs}


def beat_at(tl, t):
    for i, b in enumerate(tl["beats"]):
        if b["start"] <= t < b["end"]:
            return i, b
    return len(tl["beats"]) - 1, tl["beats"][-1]


# ------------------------------------------------------------------ 音频
def build_audio(tl, out_wav: Path) -> None:
    ff = ffmpeg_bin()
    filters = []
    inputs = []
    idx = 0
    for b in tl["beats"]:
        if b["kind"] != "beat":
            continue
        sc = SCENES[b["scene"]]
        i = b["scene"] + 1
        for role, key, start in (("yier", "a_start", b["a_start"]),
                                 ("bubu", "b_start", b["b_start"])):
            wav = BASE / "ip_audio" / "seg" / role / f"{i:02d}.wav"
            inputs += ["-i", str(wav)]
            ms = int(round((b["start"] + start) * 1000))
            filters.append(f"[{idx}:a]adelay={ms}|{ms},volume=1.0[v{idx}]")
            idx += 1
    music = BASE / "ip_audio" / "bgm_cute.wav"
    if music.exists():
        inputs += ["-i", str(music)]
        filters.append(f"[{idx}:a]volume=0.17,afade=t=in:st=0:d=1.0[bed]")
        n_voice = idx
        filters.append("".join(f"[v{i}]" for i in range(n_voice))
                       + f"[bed]amix=inputs={n_voice + 1}:duration=longest:dropout_transition=2[m]")
    else:
        n_voice = idx
        filters.append("".join(f"[v{i}]" for i in range(n_voice))
                       + f"amix=inputs={n_voice}:duration=longest[m]")
    filters.append(f"[m]loudnorm=I=-15:TP=-1.2:LRA=9,aresample=48000[a]")
    cmd = [ff, "-y", "-loglevel", "error"] + inputs + [
        "-filter_complex", ";".join(filters), "-map", "[a]",
        "-t", f"{tl['duration']:.3f}", "-c:a", "pcm_s16le", str(out_wav)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr[-3000:])


# ------------------------------------------------------------------ 排版
def layout(portrait: bool):
    if portrait:
        W, H = 1080, 1920
        return dict(W=W, H=H, portrait=True,
                    title=(0, 0, W, 150),
                    card=(60, 262, W - 60, 1562),
                    bubble_a=(96, 168, 600, 424),
                    bubble_b=(490, 168, 992, 424),
                    chars_y=1652, char_scale=0.92,
                    cx_a=300, cx_b=790,
                    label_y=1712, label_size=44,
                    brand_y=1786,
                    close=(0, 0, W, H))
    W, H = 1920, 1080
    return dict(W=W, H=H, portrait=False,
                title=(0, 0, W, 150),
                card=(150, 240, 800, 940),
                bubble_a=(60, 120, 420, 300),
                bubble_b=(60, 120, 420, 300),
                chars_y=1000, char_scale=0.66,
                cx_a=300, cx_b=1110,
                label_y=1042, label_size=34,
                brand_y=1030,
                say_a=(868, 246, 1852, 470),
                say_b=(868, 500, 1852, 724),
                close=(0, 0, W, H))


def cream_bg(W, H) -> Image.Image:
    img = Image.new("RGB", (W, H), C.CREAM)
    # 细米色网点 + 四角柔光
    d = ImageDraw.Draw(img)
    step = 46 if W > 1200 else 38
    for y in range(0, H, step):
        for x in range((y // step % 2) * step // 2, W, step):
            d.ellipse([x, y, x + 3, y + 3], fill=(246, 236, 222))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-W * 0.2, -H * 0.15, W * 0.7, H * 0.5], fill=(255, 246, 228, 120))
    gd.ellipse([W * 0.4, H * 0.5, W * 1.2, H * 1.1], fill=(255, 240, 218, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(W * 0.08))
    img.paste(glow, (0, 0), glow)
    return img


def header(img, lay, t, beat_index, total_beats):
    W = lay["W"]
    x0, y0, x1, y1 = lay["title"]
    # 顶部品牌条
    rounded(img, (x0 + 40, y0 + 26, x1 - 40, y1 - 18), 26,
            (255, 242, 226), (232, 206, 176), 4)
    f_t = C.font(58 if lay["portrait"] else 44)
    cy = (y0 + 26 + y1 - 18) / 2 - (0 if lay["portrait"] else 6)
    C.draw_text(img, (W / 2, cy - 14), "一二布布 · 动物头套对白", f_t, C.INK, anchor="mm")
    f_s = C.font(30 if lay["portrait"] else 24)
    C.draw_text(img, (W / 2, cy + 26), "第 12 轮", f_s, C.INK_SOFT, anchor="mm")


def scene_header(img, lay, sc, idx, t_local):
    W = lay["W"]
    f_t = C.font(46 if lay["portrait"] else 34, "bold")
    f_n = C.font(34 if lay["portrait"] else 26)
    y = lay["card"][1] - (52 if lay["portrait"] else 44)
    C.draw_text(img, (lay["card"][0] + 6, y), f"{sc['id']}", f_n, C.ACCENT, anchor="lm")
    C.draw_text(img, (lay["card"][0] + (74 if lay["portrait"] else 60), y), sc["title"],
                f_t, C.INK, anchor="lm")
    # 右侧小节进度点
    n = len(SCENES)
    for i in range(n):
        r = 7 if lay["portrait"] else 5
        cx = lay["card"][2] - (n - i) * (r * 3.1)
        C.circle(img, cx, y, r, C.ACCENT if i <= idx else (236, 220, 200), None, 0,
                 1.0 if i == idx else 0.75)


def brand(img, lay, t, tl):
    W = lay["W"]
    f = C.font(30 if lay["portrait"] else 24, "bold")
    C.draw_text(img, (W / 2, lay["brand_y"]), "固定IP · 一二 & 布布", f, C.INK_SOFT, anchor="mm")
    # 进度条
    p = min(1.0, t / max(0.1, tl["duration"]))
    bw = (lay["card"][2] - lay["card"][0]) * 0.52
    bx = (W - bw) / 2
    by = lay["brand_y"] + (34 if lay["portrait"] else 26)
    rounded(img, (bx, by, bx + bw, by + (8 if lay["portrait"] else 6)),
            (4 if lay["portrait"] else 3), (238, 222, 202), None, 0)
    rounded(img, (bx, by, bx + max(8, bw * p), by + (8 if lay["portrait"] else 6)),
            (4 if lay["portrait"] else 3), C.ACCENT, None, 0)


def render_frame(tl, t, lay, images) -> Image.Image:
    W, H = lay["W"], lay["H"]
    img = cream_bg(W, H)
    bi, b = beat_at(tl, t)
    tl_local = t - b["start"]
    header(img, lay, t, bi, len(tl["beats"]))

    if b["kind"] == "open":
        # 开场：标题卡 + 两个角色挥手 + 张开的信封（不塞气泡，避免和标题打架）
        k = C.ease_back(tl_local / 0.7)
        por = lay["portrait"]
        f_big = C.font(96 if por else 66, "cute")
        C.draw_text(img, (W / 2, H * (0.19 if por else 0.20) + (1 - k) * 46),
                    "一二布布", f_big, C.INK, anchor="mm")
        C.draw_text(img, (W / 2, H * (0.235 if por else 0.27)),
                    "动物头套 · 对白漫画", C.font(42 if por else 30), C.INK_SOFT, anchor="mm")
        # 两张宝丽来小卡并排，露出原画
        ids = ("111", "112") if por else ("114", "119")
        card_h = int(H * (0.30 if por else 0.56))
        pads = int(card_h * 0.045)
        for j, pid in enumerate(ids):
            im = images[pid]
            inner_h = card_h - pads * 2
            inner_w = int(inner_h * im.width / im.height)
            inner = im.resize((inner_w, inner_h), Image.LANCZOS)
            ph, pw = inner_h + pads * 2, inner_w + pads * 2
            card_im = Image.new("RGB", (pw, ph), (255, 252, 246))
            ImageDraw.Draw(card_im).rectangle([1, 1, pw - 2, ph - 2],
                                              outline=(214, 190, 162), width=3)
            card_im.paste(inner, (pads, pads))
            ang = -5 if j == 0 else 5
            rot = card_im.rotate(ang, expand=True, resample=Image.BICUBIC,
                                 fillcolor=(252, 246, 236))
            px = int(W * ((0.30, 0.56)[j] if por else (0.38, 0.62)[j]) - rot.width / 2)
            py = int(H * (0.27 if por else 0.32))
            shp = Image.new("RGBA", (rot.width + 60, rot.height + 60), (0, 0, 0, 0))
            ImageDraw.Draw(shp).rectangle([30, 38, rot.width + 24, rot.height + 30],
                                          fill=(150, 120, 90, 70))
            shp = shp.filter(ImageFilter.GaussianBlur(16))
            img.paste(shp, (px - 30, py - 30), shp)
            img.paste(rot, (px, py))
        if por:
            C.character(img, lay["cx_a"], lay["chars_y"], lay["char_scale"], "yier",
                        t, 0.0, wave=1.0)
            C.character(img, lay["cx_b"], lay["chars_y"], lay["char_scale"], "bubu",
                        t + 0.4, 0.0, wave=1.0)
        C.draw_text(img, (W / 2, lay["brand_y"]), "十张图 · 十句对白 · 可爱普通话",
                    C.font(32 if por else 28), C.INK_SOFT, anchor="mm")
        return img

    if b["kind"] == "close":
        # 结尾：十张图 2×5 网格 + 星星 + 收尾文案
        por = lay["portrait"]
        cols, rows = 5, 2
        gx = int(W * (0.90 if por else 0.50))
        cw = gx // cols
        ch = int(cw * (1.44 if por else 1.30))
        gy = ch * rows
        gx0 = int(W / 2 - gx / 2)
        gy0 = int(H * (0.135 if por else 0.165))
        cw, ch = gx // cols, gy // rows
        pads = max(4, int(cw * 0.045))
        for i, sc in enumerate(SCENES):
            im = images[sc["id"]]
            ih = ch - pads * 2
            iw = int(ih * im.width / im.height)
            if iw > cw - pads * 2:
                iw = cw - pads * 2
                ih = int(iw * im.height / im.width)
            inner = im.resize((iw, ih), Image.LANCZOS)
            pw, ph = iw + pads * 2, ih + pads * 2
            tile = Image.new("RGB", (pw, ph), (255, 252, 246))
            ImageDraw.Draw(tile).rectangle([0, 0, pw - 1, ph - 1],
                                           outline=(216, 194, 168), width=2)
            tile.paste(inner, (pads, pads))
            col, row = i % cols, i // cols
            px = gx0 + col * cw + (cw - pw) // 2
            py = gy0 + row * ch + (ch - ph) // 2
            # 逐张弹出
            k = C.ease_back(C.clamp((tl_local - 0.10 - i * 0.055) / 0.42))
            if k <= 0.02:
                continue
            if k < 0.999:
                tile = tile.resize((max(1, int(pw * k)), max(1, int(ph * k))), Image.LANCZOS)
                px += (pw - tile.width) // 2
                py += (ph - tile.height) // 2
            img.paste(tile, (px, py))
        for i in range(7):
            ax = W * (0.12 + 0.13 * i)
            ay = H * (0.055 if por else 0.10) + math.sin(t * 2 + i) * 8
            star = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
            d = ImageDraw.Draw(star)
            pts = []
            for k2 in range(10):
                a2 = -math.pi / 2 + k2 * math.pi / 5
                rr = 18 if k2 % 2 == 0 else 7
                pts.append((20 + math.cos(a2) * rr, 20 + math.sin(a2) * rr))
            d.polygon(pts, fill=(255, 214, 140, 235))
            img.paste(star, (int(ax), int(ay)), star)
        C.draw_text(img, (W / 2, H * (0.60 if por else 0.70)),
                    "一二布布 · 第 12 轮", C.font(62 if por else 44), C.INK, anchor="mm")
        C.draw_text(img, (W / 2, H * (0.638 if por else 0.795)),
                    "十张图，十句对白", C.font(38 if por else 27), C.INK_SOFT, anchor="mm")
        C.draw_text(img, (W / 2, H * (0.673 if por else 0.885)),
                    "明天也要开开心心呀", C.font(38 if por else 27), C.ACCENT, anchor="mm")
        if por:
            for who, cx in (("yier", W * 0.34), ("bubu", W * 0.66)):
                C.character(img, cx, H * 0.90, 0.95, who, t + (0.4 if who == "bubu" else 0),
                            0.0, wave=0.55)
        return img

    sc = SCENES[b["scene"]]
    im = images[sc["id"]]
    # 卡片整体入场
    card_k = C.ease_out((tl_local + 0.10) / 0.55)
    x0, y0, x1, y1 = lay["card"]
    C.card(img, (x0, y0, x1, y1))
    tl_local_card = tl_local
    # 图片轻微推近，避免死板
    z = 1.0 + 0.012 * min(1.0, tl_local / max(0.1, b["dur"]))
    zw, zh = int((x1 - x0) * z), int((y1 - y0) * z)
    trim = min(0.12, max(0.0, min(C.BUBBLE_RECTS[sc["id"]][0][1], C.BUBBLE_RECTS[sc["id"]][1][1]) - 0.055))
    placed_box = (x0 + (x1 - x0 - zw) / 2, y0 + (y1 - y0 - zh) / 2,
                  x0 + (x1 - x0 + zw) / 2, y0 + (y1 - y0 + zh) / 2)
    m = C.polaroid(img, im, placed_box, trim_top=(0.0 if not lay["portrait"] else trim),
                   fit="cover" if lay["portrait"] else "contain")
    if lay["portrait"]:
        scene_header(img, lay, sc, b["scene"], tl_local)

    # 两个角色（一二左、布布右），谁说话谁张嘴
    def env_at(role_start, dur):
        if tl_local < role_start:
            return 0.0
        p = (tl_local - role_start) / max(0.05, dur)
        if p > 1.15:
            return 0.0
        return max(0.0, math.sin(min(1.0, p) * math.pi) ** 0.6) * (0.6 + 0.4 * abs(math.sin(tl_local * 13)))

    mo_a = env_at(b["a_start"], b["a_dur"])
    mo_b = env_at(b["b_start"], b["b_dur"])
    if lay["portrait"]:
        C.character(img, lay["cx_a"], lay["chars_y"], lay["char_scale"], "yier", t, mo_a,
                    wave=0.35 if mo_a > 0.1 else 0.0)
        C.character(img, lay["cx_b"], lay["chars_y"], lay["char_scale"], "bubu", t + 0.6, mo_b,
                    wave=0.35 if mo_b > 0.1 else 0.0)

    # 气泡：在**原图气泡内**换字，谁说话谁高亮
    rect_a, rect_b = C.BUBBLE_RECTS[sc["id"]]
    ba = C.map_rect(m, rect_a)
    bb = C.map_rect(m, rect_b)
    speak_a = 1.0 if tl_local < b["a_start"] + b["a_dur"] + 0.12 else 0.0
    speak_b = 1.0 if b["b_start"] <= tl_local < b["b_start"] + b["b_dur"] + 0.12 else 0.0
    if lay["portrait"]:
        C.speak_in_bubble(img, ba, sc["a"], "yier",
                          max(0.0, tl_local - b["bubble_t"]), speak_a)
        C.speak_in_bubble(img, bb, sc["b"], "bubu",
                          max(0.0, tl_local - b["b_start"]), speak_b)
    else:
        # 横屏：原图气泡本身印的就是这句台词，保留不擦；右侧加放大对白牌
        pass
        C.dialogue_panel(img, lay["say_a"], sc["a"], "yier",
                         max(0.0, tl_local - b["bubble_t"]), speak_a, "一二",
                         tl_local < b["a_start"] + b["a_dur"] + 0.20)
        C.dialogue_panel(img, lay["say_b"], sc["b"], "bubu",
                         max(0.0, tl_local - b["b_start"]), speak_b, "布布",
                         tl_local >= b["b_start"] - 0.05)

    # 角色名牌（竖版才有小人）
    if lay["portrait"]:
        f_l = C.font(lay["label_size"], "bold")
        C.draw_text(img, (lay["cx_a"], lay["label_y"]), "一二", f_l, C.INK, anchor="mm")
        C.draw_text(img, (lay["cx_b"], lay["label_y"]), "布布", f_l, C.INK, anchor="mm")
    elif lay["portrait"] is False:
        # 横版：标题压在最后，确保不被擦字块盖住
        scene_header(img, lay, sc, b["scene"], tl_local)
    brand(img, lay, t, tl)
    return img


# ------------------------------------------------------------------ 渲染
def _init():
    os.environ.setdefault("OMP_NUM_THREADS", "1")


def _job(args):
    tl, t, portrait, out = args
    lay = layout(portrait)
    images = load_images()
    render_frame(tl, t, lay, images).save(out, "JPEG", quality=94, subsampling=0)
    return out


_IMG_CACHE: dict = {}


def load_images():
    if _IMG_CACHE:
        return _IMG_CACHE
    for sc in SCENES:
        p = BASE / "google_drive" / sc["file"]
        _IMG_CACHE[sc["id"]] = Image.open(p).convert("RGB")
    return _IMG_CACHE


def render(portrait: bool, workers: int, out_dir: Path, limit: float | None):
    tl = build_timeline()
    dur = tl["duration"] if not limit else min(limit, tl["duration"])
    n = int(math.ceil(dur * FPS))
    tag = "9x16" if portrait else "16x9"
    frames = ROOT / "renders" / f"frames_{tag}"
    lock = ROOT / "renders" / f".{tag}.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
    except FileExistsError:
        raise SystemExit(f"{tag} 正在被另一个进程渲染")
    if frames.exists():
        shutil.rmtree(frames)
    frames.mkdir(parents=True)

    jobs = [(tl, f / FPS, portrait, str(frames / f"{f:05d}.jpg")) for f in range(n)]
    t0 = time.time()
    done = 0
    with ProcessPoolExecutor(max_workers=workers, initializer=_init) as ex:
        for _ in ex.map(_job, jobs, chunksize=6):
            done += 1
            if done % 200 == 0:
                el = time.time() - t0
                print(f"  {tag}: {done}/{n} 帧 ({el:.0f}s, {done / el:.1f} fps)", flush=True)
    el = time.time() - t0

    wav = ROOT / "audio" / f"mix_{tag}.wav"
    wav.parent.mkdir(exist_ok=True)
    build_audio(tl, wav)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"yierbubu_12_animal_hoods_{tag}.mp4"
    part = out.with_suffix(".part.mp4")
    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error", "-framerate", str(FPS),
           "-i", str(frames / "%05d.jpg"), "-i", str(wav),
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
           "-movflags", "+faststart", "-t", f"{dur:.3f}", str(part)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr[-3000:])
    errs = subprocess.run([ffmpeg_bin(), "-v", "error", "-i", str(part), "-f", "null", "-"],
                          capture_output=True, text=True).stderr.lower().count("error")
    if errs:
        raise RuntimeError(f"解码自检失败：{errs}")
    os.replace(part, out)
    shutil.rmtree(frames)
    lock.unlink(missing_ok=True)
    return {"tag": tag, "path": str(out), "frames": n, "seconds": round(el, 1),
            "fps": round(n / el, 1), "duration": round(dur, 2),
            "size_mb": round(out.stat().st_size / 1e6, 2)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--portrait", action="store_true")
    ap.add_argument("--workers", type=int, default=max(2, (os.cpu_count() or 4) - 1))
    ap.add_argument("--out", default=str(ROOT / "out"))
    ap.add_argument("--limit", type=float, default=None)
    args = ap.parse_args()
    info = render(args.portrait, args.workers, Path(args.out), args.limit)
    print(json.dumps(info, ensure_ascii=False))


if __name__ == "__main__":
    main()
