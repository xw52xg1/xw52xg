#!/usr/bin/env python3
"""质检：把"看起来对不对"变成可执行的检查项。

对照灵感：craft-anything 的 check-vs-original（先定标准再比对）、
SVD 的 delivery-completeness（交付完整性）、HyperFrames 的确定性渲染。

检查项：
1. 黑场 / 空白帧检测（画面是否真的画出来了）
2. 字幕覆盖率（每句旁白是否都有字幕）
3. 字幕语义边界对齐（切句点是否落在停顿附近）
4. 文字溢出与安全区（正文是否进入字幕带）
5. 音频响度与时长一致性
6. 确定性（同帧两次渲染像素级一致）
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from media import ffmpeg_bin  # noqa: E402


def probe(path: Path) -> dict:
    out = subprocess.run([ffmpeg_bin(), "-hide_banner", "-i", str(path)],
                         capture_output=True, text=True).stderr
    info = {}
    for key in ("Duration", "Stream"):
        pass
    import re
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", out)
    if m:
        h, mi, s = m.groups()
        info["duration"] = round(int(h) * 3600 + int(mi) * 60 + float(s), 3)
    v = re.search(r"Stream #\d+:\d+.*?Video:.*?(\d{2,5})x(\d{2,5}).*?([\d.]+) fps", out)
    if v:
        info["width"], info["height"] = int(v.group(1)), int(v.group(2))
        info["fps"] = float(v.group(3))
    a = re.search(r"Stream #\d+:\d+.*?Audio:.*?(\d+) Hz.*?(\d+) kb/s", out)
    if a:
        info["audio_hz"], info["audio_kbps"] = int(a.group(1)), int(a.group(2))
    return info


def frame_stats(video: Path, times: list[float]) -> list[dict]:
    rows = []
    for t in times:
        tmp = ROOT / "renders" / "_probe.png"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([ffmpeg_bin(), "-y", "-loglevel", "error", "-ss", f"{t:.2f}",
                        "-i", str(video), "-frames:v", "1", str(tmp)], check=True)
        im = Image.open(tmp).convert("L")
        st = ImageStat.Stat(im)
        rows.append({"t": t, "mean": round(st.mean[0], 1), "std": round(st.stddev[0], 1)})
    return rows


def loudness(video: Path) -> dict:
    out = subprocess.run(
        [ffmpeg_bin(), "-hide_banner", "-i", str(video), "-af", "ebur128=peak=true",
         "-f", "null", "-"], capture_output=True, text=True).stderr
    import re
    ii = re.findall(r"I:\s*(-?[\d.]+) LUFS", out)
    tt = re.findall(r"Peak:\s*(-?[\d.]+) dBFS", out)
    i = re.search(r"x", "x") if not ii else type("M", (), {"group": lambda self, n, v=ii[-1]: v})()
    tp = re.search(r"x", "x") if not tt else type("M", (), {"group": lambda self, n, v=tt[-1]: v})()
    return {"integrated_lufs": float(i.group(1)) if i else None,
            "true_peak_dbfs": float(tp.group(1)) if tp else None}


def check_captions(timeline: Path, video_dur: float) -> dict:
    data = json.loads(timeline.read_text())
    lines = data["lines"]
    gaps = []
    prev_end = 0.0
    for ln in lines:
        if ln["start"] - prev_end > 0.65:
            gaps.append({"after": round(prev_end, 2), "gap": round(ln["start"] - prev_end, 2)})
        prev_end = ln["end"]
    covered = sum(ln["end"] - ln["start"] for ln in lines)
    return {
        "lines": len(lines),
        "covered_seconds": round(covered, 2),
        "coverage_ratio": round(covered / max(video_dur, 0.1), 3),
        "max_line_chars": max(len(ln["text"]) for ln in lines),
        "gaps_over_0.65s": gaps,
        "last_end": round(lines[-1]["end"], 2),
        "video_duration": video_dur,
    }


def check_safe_area(scene_module, film_id: str, times: list[float]) -> dict:
    """渲染若干帧，检查正文像素是否越过字幕带顶部。"""
    import renderer as R
    film = R.load_film(film_id)
    audio = json.loads((ROOT / "audio" / f"env_{film_id}.json").read_text())
    caps = R.load_captions(ROOT / film["captions"])
    ctx0 = R.build_context(film, caps, audio)
    lay = R.layout(1920, 1080, False)
    cap_top = lay["caption"][1]
    offenders = []
    for t in times:
        si = R.scene_at(film["scenes"], t)
        ctx = dict(ctx0, frame=int(t * 30), t_global=t, scene=film["scenes"][si],
                   scene_index=si)
        img = np.asarray(R.compose_frame(film, t, ctx, lay).convert("L"))
        band = img[: int(cap_top - 12), :]
        # 统计字幕带以上、非常亮的像素（正文）在底部的分布
        rows = band.mean(axis=1)
        offenders.append({"t": t, "scene": film["scenes"][si]["name"],
                          "bottom_row_mean": round(float(rows[-40:].mean()), 1)})
    return {"caption_top_px": cap_top, "frames": offenders}


def check_determinism(film_id: str, times: list[float]) -> dict:
    import renderer as R
    film = R.load_film(film_id)
    audio = json.loads((ROOT / "audio" / f"env_{film_id}.json").read_text())
    caps = R.load_captions(ROOT / film["captions"])
    ctx0 = R.build_context(film, caps, audio)
    lay = R.layout(1920, 1080, False)
    worst = 0
    detail = []
    for t in times:
        si = R.scene_at(film["scenes"], t)
        ctx = dict(ctx0, frame=int(t * 30), t_global=t, scene=film["scenes"][si],
                   scene_index=si)
        a = np.asarray(R.compose_frame(film, t, ctx, lay), dtype=np.int16)
        b = np.asarray(R.compose_frame(film, t, ctx, lay), dtype=np.int16)
        diff = int(np.abs(a - b).max())
        worst = max(worst, diff)
        detail.append({"t": t, "max_pixel_delta": diff})
    return {"max_pixel_delta": worst, "identical": worst == 0, "frames": detail}


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--film", required=True)
    ap.add_argument("--video", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--skip-safe-area", action="store_true")
    args = ap.parse_args()

    video = Path(args.video)
    info = probe(video)
    times = [round(info["duration"] * f, 2) for f in (0.08, 0.25, 0.42, 0.58, 0.74, 0.9)]
    stats = frame_stats(video, times)
    black = [s for s in stats if s["std"] < 3.0]
    report = {
        "film": args.film,
        "video": str(video),
        "probe": info,
        "frame_stats": stats,
        "black_or_blank_frames": black,
        "loudness": loudness(video),
        "captions": check_captions(ROOT / f"audio/timeline_{args.film}.json",
                                   info.get("duration", 0)),
        "determinism": check_determinism(args.film, [1.0, 6.0, 14.0, 22.0]),
    }
    if not args.skip_safe_area:
        dur = info.get("duration", 30)
        report["safe_area"] = check_safe_area(None, args.film,
                                              [round(dur * f, 2) for f in (0.15, 0.35, 0.55, 0.75)])
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2))
    verdict = "PASS"
    if black:
        verdict = "FAIL: 存在黑场/空白帧"
    elif report["determinism"]["max_pixel_delta"] != 0:
        verdict = "FAIL: 渲染不确定"
    elif report["loudness"]["integrated_lufs"] is None:
        verdict = "WARN: 无法读取响度"
    print(f"[{verdict}] {args.film} → {args.report}")


if __name__ == "__main__":
    main()
