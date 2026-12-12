#!/usr/bin/env python3
"""确定性渲染器：脚本 → 帧 → MP4。

特性（对应各仓库长处）：
* 帧即函数：frame N 的像素只依赖 N 与静态数据，任意并发顺序一致；
* 双比例重排：横屏 1920×1080；竖屏 1080×1920 用"标题带 + 内容方图 + 大字幕带"
  重新排版，而不是把横屏裁成竖屏；
* 字幕来自真实 TTS 对齐结果（timeline.json），关键词自动高亮；
* 音频：旁白 + 确定性氛围垫乐，loudnorm 统一响度；
* 转场：场景边界 12 帧交叉淡入，不硬切。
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
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import scenes as SC  # noqa: E402
from media import encode_frames, ffmpeg_bin  # noqa: E402
from vkit import (AMBER, CYAN, DIM, INK, MINT, MUTED, PAPER, SHADE, Canvas,  # noqa: E402
                  caption, clamp, ease_in_out, font, mix, progress, safe_box,
                  text_size, wrap)

FPS = 30
TRANSITION = 0.40  # 秒

KEYWORDS = ["六个仓库", "中文", "全自动", "确定", "字幕", "音效", "旁白", "流水线",
            "拆解", "重建", "渲染", "排版", "回退", "免费", "离线", "语义", "声音",
            "视频", "镜头", "主题", "团队", "画风", "分镜", "配音"]


# ------------------------------------------------------------------ 数据

def load_film(film_id: str) -> dict:
    """返回可直接传给子进程的纯数据场景表。"""
    film = SC.FILMS[film_id]
    scenes = []
    for name, label, start, end, fn in film["scenes"]:
        scenes.append({
            "name": name, "label": label, "start": start, "end": end,
            "fn": fn.__name__, "module": fn.__module__,
        })
    out = {k: v for k, v in film.items() if k != "scenes"}
    out["scenes"] = scenes
    return out


def load_captions(path: Path) -> list[dict]:
    data = json.loads(path.read_text())
    return data["lines"]


def active_caption(lines: list[dict], t: float, pad: float = 0.18) -> list[str]:
    for ln in lines:
        if ln["start"] - 0.05 <= t < ln["end"] + pad:
            return [ln["text"]]
    return []


# ------------------------------------------------------------------ 排版

def layout(w: int, h: int, portrait: bool) -> dict:
    if not portrait:
        m = int(w * 0.055)
        return {
            "frame": (w, h),
            "content": (0, 0, w, h),
            "caption": (int(w * 0.09), int(h * 0.795), int(w * 0.91), int(h * 0.915)),
            "title_band": None,
            "portrait": False,
            "content_size": (w, h),
        }
    # 竖屏：顶标题带 + 正方形内容区 + 大字幕带
    band = int(h * 0.115)
    bottom = int(h * 0.235)
    sq = min(w, h - band - bottom)
    cx = (w - sq) // 2
    return {
        "frame": (w, h),
        "content": (cx, band, cx + sq, band + sq),
        "caption": (int(w * 0.07), band + sq + int(h * 0.020),
                    int(w * 0.93), band + sq + bottom - int(h * 0.02)),
        "title_band": (0, 0, w, band),
        "portrait": True,
        "content_size": (sq, sq),
    }


def render_scene(film: dict, scene: dict, t_local: float, ctx: dict,
                 size: tuple[int, int], portrait: bool) -> Canvas:
    fn = getattr(SC, scene["fn"])
    c = Canvas(size[0], size[1])
    c.portrait = portrait
    fn(c, t_local, ctx)
    return c


def backdrop_fill(img: Image.Image, box, w: int, h: int) -> Image.Image:
    """用内容图顶部/底部像素向外延展，避免竖屏出现纯色空洞。"""
    x0, y0, x1, y1 = box
    base = Image.new("RGB", (w, h), INK)
    top_row = img.crop((0, 0, img.width, 1)).resize((w, max(1, y0)), Image.BILINEAR)
    base.paste(top_row, (0, 0))
    bot_row = img.crop((0, img.height - 1, img.width, img.height)).resize(
        (w, max(1, h - y1)), Image.BILINEAR)
    base.paste(bot_row, (0, y1))
    return base


def compose_frame(film: dict, t: float, ctx: dict, lay: dict) -> Image.Image:
    w, h = lay["frame"]
    x0, y0, x1, y1 = lay["content"]
    cw, ch = lay["content_size"]
    scene = ctx["scene"]
    t_local = t - scene["start"]

    cur = render_scene(film, scene, t_local, ctx, (cw, ch), lay["portrait"])
    img = cur.img

    # 场景交叉淡入
    if t_local < TRANSITION:
        idx = ctx["scene_index"]
        if idx > 0:
            prev = ctx["scenes"][idx - 1]
            prev_ctx = dict(ctx, scene=prev, scene_index=idx - 1,
                            t_local=prev["end"] - prev["start"] - 0.02)
            prev_canvas = render_scene(film, prev, prev_ctx["t_local"], prev_ctx,
                                       (cw, ch), lay["portrait"])
            k = ease_in_out(t_local / TRANSITION)
            img = Image.blend(prev_canvas.img, img, k)

    # 竖屏重排
    if lay["portrait"]:
        full = backdrop_fill(img, (x0, y0, x1, y1), w, h)
        full.paste(img, (x0, y0))
        canvas = Canvas(w, h)
        canvas.img = full
        canvas.d = __import__("PIL.ImageDraw", fromlist=["ImageDraw"]).Draw(full)
        # 顶部标题带
        tx0, ty0, tx1, ty1 = lay["title_band"]
        canvas.rect([tx0, ty0, tx1, ty1], fill=INK, r=0, a=0.55)
        canvas.line([(tx0 + 40, ty1 - 1), (tx1 - 40, ty1 - 1)], film["primary"], 1.5, 0.25)
        canvas.text((tx0 + 44, ty1 / 2 - 12), film["title"], 30, "sans", PAPER, anchor="lm")
        canvas.text((tx0 + 44, ty1 / 2 + 26), film["style"], 18, "mono", film["primary"],
                    anchor="lm", a=0.85)
        # 内容区描边
        canvas.rect([x0 - 1, y0 - 1, x1 + 1, y1 + 1], outline=film["primary"], r=6,
                    width=1, a=0.25)
    else:
        canvas = Canvas(w, h)
        canvas.img = img
        from PIL import ImageDraw
        canvas.d = ImageDraw.Draw(img)

    # 字幕（来自真实对齐时间轴）
    lines = ctx.get("caption_lines") or []
    caps = active_caption(lines, t)
    if caps:
        cap_h = lay["caption"][3] - lay["caption"][1]
        cap_size = int(cap_h * 0.40) if not lay["portrait"] else int(h * 0.030)
        cap_size = max(26, min(cap_size, 40 if not lay["portrait"] else 46))
        caption(canvas, lay["caption"], caps, t, film["primary"], size=cap_size,
                highlight=KEYWORDS, keyword_color=AMBER)
    # 片尾信息卡
    if ctx.get("final_card") and t > ctx["duration"] - 0.35:
        pass
    return canvas.img


# ------------------------------------------------------------------ 主循环

def _worker_init():
    os.environ.setdefault("OMP_NUM_THREADS", "1")


def _render_one(args):
    film, lay, t, ctx, out_path = args
    img = compose_frame(film, t, ctx, lay)
    img.save(out_path, "JPEG", quality=93, subsampling=0)
    return out_path


def build_context(film: dict, captions, audio: dict) -> dict:
    dur = film["scenes"][-1]["end"]
    return {
        "film": film["id"], "duration": dur, "audio": audio,
        "caption_lines": captions, "scenes": film["scenes"], "scenes_meta": film, "frame": 0,
        "t_global": 0.0, "scene": film["scenes"][0], "scene_index": 0,
    }


def scene_at(scenes, t):
    for i, s in enumerate(scenes):
        if s["start"] <= t < s["end"]:
            return i
    return len(scenes) - 1


def render(film_id: str, portrait: bool, out_dir: Path, workers: int, limit: float | None,
           keep_frames: bool) -> dict:
    film = load_film(film_id)
    audio_meta = json.loads((ROOT / "audio" / f"env_{film_id}.json").read_text())
    caps = load_captions(ROOT / film["captions"])
    base_ctx = build_context(film, caps, audio_meta)

    w, h = (1080, 1920) if portrait else (1920, 1080)
    lay = layout(w, h, portrait)
    dur = film["scenes"][-1]["end"]
    if limit:
        dur = min(dur, limit)
    n = int(math.ceil(dur * FPS))
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = ROOT / "renders" / f"frames_{film_id}_{'portrait' if portrait else 'land'}"
    # 互斥锁：同一 (film, 比例) 只能有一个渲染进程，否则帧目录会被并发写坏
    lock = ROOT / "renders" / f".{frames_dir.name}.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
    except FileExistsError:
        try:
            old = int(lock.read_text() or "0")
        except ValueError:
            old = 0
        alive = old and os.path.exists(f"/proc/{old}")
        if alive:
            raise SystemExit(f"已有一个渲染进程 (pid {old}) 在写 {frames_dir.name}，退出以免冲突")
        lock.unlink(missing_ok=True)
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True)

    jobs = []
    for f in range(n):
        t = f / FPS
        si = scene_at(film["scenes"], t)
        ctx = dict(base_ctx, frame=f, t_global=t, scene=film["scenes"][si],
                   scene_index=si, t_local=t - film["scenes"][si]["start"])
        if limit:
            ctx["duration"] = dur
        jobs.append((film, lay, t, ctx, str(frames_dir / f"{f:05d}.jpg")))

    t0 = time.time()
    done = 0
    with ProcessPoolExecutor(max_workers=workers, initializer=_worker_init) as ex:
        for _ in ex.map(_render_one, jobs, chunksize=4):
            done += 1
            if done % 150 == 0:
                el = time.time() - t0
                print(f"  {film_id} {'竖屏' if portrait else '横屏'}: {done}/{n} 帧 "
                      f"({el:.0f}s, {done / el:.1f} fps)", flush=True)
    elapsed = time.time() - t0

    # 音轨：旁白 + 垫乐
    narration = ROOT / "audio" / f"narration_{film_id}.mp3"
    music = ROOT / "audio" / f"music_{film_id}.wav"
    mixed = ROOT / "audio" / f"mixed_{film_id}.wav"
    mix_audio(narration, music, mixed, dur)

    name = f"film{film_id}_{'9x16' if portrait else '16x9'}.mp4"
    out_path = out_dir / name
    part = out_path.with_suffix(".part.mp4")
    encode_frames(str(frames_dir / "%05d.jpg"), str(part), FPS, str(mixed),
                  crf=19, extra=["-t", f"{dur:.3f}"])
    os.replace(part, out_path)
    errs = int(subprocess.run([ffmpeg_bin(), "-v", "error", "-i", str(out_path),
                               "-f", "null", "-"], capture_output=True, text=True)
               .stderr.lower().count("error"))
    if errs:
        raise RuntimeError(f"编码产物解码失败（{errs} 处错误）：{out_path}")
    if not keep_frames:
        shutil.rmtree(frames_dir)
    lock.unlink(missing_ok=True)
    return {"film": film_id, "portrait": portrait, "path": str(out_path), "frames": n,
            "seconds": round(elapsed, 1), "fps_render": round(n / max(elapsed, 1e-6), 1),
            "duration": round(dur, 2), "size_mb": round(out_path.stat().st_size / 1e6, 2)}


def mix_audio(narration: Path, music: Path, out: Path, dur: float) -> None:
    ff = ffmpeg_bin()
    inputs = ["-i", str(narration)]
    filt = "[0:a]volume=1.0,adelay=80|80[narr]"
    if music.exists():
        inputs += ["-i", str(music)]
        filt += ";[1:a]volume=0.16,afade=t=in:st=0:d=1.2[bed]"
        filt += ";[narr][bed]amix=inputs=2:duration=first:dropout_transition=2"
    else:
        filt += ";[narr]anull"
    filt += ",loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]"
    cmd = [ff, "-y", "-loglevel", "error"] + inputs + [
        "-filter_complex", filt, "-map", "[a]", "-t", f"{dur:.3f}",
        "-c:a", "pcm_s16le", str(out)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr[-3000:])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--film", required=True, choices=["A", "B", "C"])
    ap.add_argument("--portrait", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "out"))
    ap.add_argument("--workers", type=int, default=max(2, (os.cpu_count() or 4) - 1))
    ap.add_argument("--limit", type=float, default=None)
    ap.add_argument("--keep-frames", action="store_true")
    args = ap.parse_args()
    info = render(args.film, args.portrait, Path(args.out), args.workers, args.limit,
                  args.keep_frames)
    print(json.dumps(info, ensure_ascii=False))


if __name__ == "__main__":
    main()
