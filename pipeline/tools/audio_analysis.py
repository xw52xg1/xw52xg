#!/usr/bin/env python3
"""音频分析：把旁白变成可绘制的数据。

* RMS 包络 → 波形可视化（真实声音，不是假随机）
* 频段能量 → 频谱条
* 句级时间轴 → 字幕/镜头切换的依据

纯 numpy + ffmpeg 解码，无外部音频库。
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from media import ffmpeg_bin  # noqa: E402

SR = 16000


def decode(path: Path, sr: int = SR) -> np.ndarray:
    raw = subprocess.run(
        [ffmpeg_bin(), "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr),
         "-f", "s16le", "-"],
        capture_output=True,
    ).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def envelope(x: np.ndarray, fps: int, sr: int = SR) -> np.ndarray:
    """每帧一个 RMS 值（归一化到 0..1）。"""
    hop = sr // fps
    n = len(x) // hop
    frames = x[: n * hop].reshape(n, hop)
    rms = np.sqrt((frames.astype(np.float32) ** 2).mean(axis=1))
    peak = max(1e-6, float(np.percentile(rms, 98)))
    return np.clip(rms / peak, 0, 1)


def bands(x: np.ndarray, fps: int, n_bands: int = 28, sr: int = SR) -> np.ndarray:
    hop = sr // fps
    n = len(x) // hop
    frames = x[: n * hop].reshape(n, hop)
    win = np.hanning(hop).astype(np.float32)
    spec = np.abs(np.fft.rfft(frames * win, axis=1))
    freqs = np.fft.rfftfreq(hop, 1 / sr)
    edges = np.geomspace(90, min(6000, sr / 2 - 100), n_bands + 1)
    out = np.zeros((n, n_bands), dtype=np.float32)
    for i in range(n_bands):
        m = (freqs >= edges[i]) & (freqs < edges[i + 1])
        if m.any():
            out[:, i] = spec[:, m].mean(axis=1)
    out /= max(1e-6, float(np.percentile(out, 99)))
    return np.clip(out, 0, 1)


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args()

    x = decode(Path(args.audio))
    env = envelope(x, args.fps)
    bd = bands(x, args.fps)
    payload = {
        "audio": args.audio,
        "fps": args.fps,
        "duration": round(len(x) / SR, 3),
        "envelope": [round(float(v), 4) for v in env],
        "bands": [[round(float(v), 3) for v in row] for row in bd],
    }
    Path(args.out).write_text(json.dumps(payload, ensure_ascii=False))
    print(f"{args.out}: {len(env)} 帧 @ {args.fps}fps, {payload['duration']}s, "
          f"{bd.shape[1]} 个频段")


if __name__ == "__main__":
    main()
