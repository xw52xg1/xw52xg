#!/usr/bin/env python3
"""固定 IP 音色分句：把一条"整片台词轨"切成 10 句独立音频。

为什么这么做：
* 固定 IP 要求同一角色在每一轮里音色一致。逐句调用 TTS 会让音高、语速漂移；
  一次性合成整条轨道再按真实停顿切开，音色绝对稳定，且停顿位置来自真实音频。
* 切点来自 ffmpeg silencedetect，不靠猜时长。

输出：ip_audio/seg/<role>/<NN>.wav + ip_audio/segments.json
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "pipeline" / "tools"))
from media import ffmpeg_bin  # noqa: E402


def probe_duration(path: Path) -> float:
    out = subprocess.run([ffmpeg_bin(), "-hide_banner", "-i", str(path)],
                         capture_output=True, text=True).stderr
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", out)
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def silences(path: Path, noise="-33dB", dur=0.22) -> list[tuple[float, float]]:
    out = subprocess.run(
        [ffmpeg_bin(), "-hide_banner", "-i", str(path),
         "-af", f"silencedetect=noise={noise}:d={dur}", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", out)]
    return list(zip(starts, ends))


def split(path: Path, n: int, out_dir: Path, pad_head=0.06, pad_tail=0.10):
    total = probe_duration(path)
    gaps = [g for g in silences(path) if g[1] - g[0] >= 0.15]
    internal = [g for g in gaps if g[1] < total - 0.05]
    if len(internal) < n - 1:
        raise RuntimeError(f"{path.name}: 只找到 {len(internal)} 个停顿，需要 {n - 1} 个")
    cuts = internal[: n - 1]
    bounds = [(0.0, cuts[0][0])]
    for i, g in enumerate(cuts):
        end = cuts[i + 1][0] if i + 1 < len(cuts) else total
        bounds.append((g[1], end))
    bounds = [(max(0.0, a - pad_head), min(total, b + pad_tail)) for a, b in bounds]

    out_dir.mkdir(parents=True, exist_ok=True)
    segs = []
    for i, (a, b) in enumerate(bounds, 1):
        wav = out_dir / f"{i:02d}.wav"
        subprocess.run(
            [ffmpeg_bin(), "-y", "-loglevel", "error", "-ss", f"{a:.3f}",
             "-to", f"{b:.3f}", "-i", str(path),
             "-af", "afade=t=in:st=0:d=0.02,afade=t=out:st={:.3f}:d=0.04".format(
                 max(0.0, (b - a) - 0.05)),
             "-ac", "1", "-ar", "44100", "-c:a", "pcm_s16le", str(wav)],
            check=True)
        segs.append({"index": i, "start": round(a, 3), "end": round(b, 3),
                     "dur": round(b - a, 3), "file": str(wav)})
    return segs


def main() -> None:
    base = ROOT.parent  # 仓库根目录
    roles = {"yier": ("ip_audio/voice_yier.mp3", 10),
             "bubu": ("ip_audio/voice_bubu.mp3", 10)}
    allsegs = {}
    for role, (src, n) in roles.items():
        segs = split(base / src, n, base / "ip_audio" / "seg" / role)
        allsegs[role] = segs
        print(f"{role}: {len(segs)} 句, 总 {sum(s['dur'] for s in segs):.2f}s")
        for s in segs:
            print(f"   {s['index']:02d}  {s['dur']:.2f}s")
    (base / "ip_audio" / "segments.json").write_text(
        json.dumps(allsegs, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
