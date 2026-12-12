#!/usr/bin/env python3
"""确定性氛围垫乐：无采样、无外部资源，纯合成。

和弦走向 + 低通铺底 + 缓慢 LFO，写 16-bit WAV。
用途：旁白底下的 BGM，音量压到 0.16，不抢人声。
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100


def adsr(n: int, a=0.02, d=0.1, s=0.7, r=0.3) -> np.ndarray:
    env = np.ones(n)
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = min(na, n)
    env[:na] = np.linspace(0, 1, na)
    nd = min(nd, n - na)
    if nd > 0:
        env[na:na + nd] = np.linspace(1, s, nd)
    env[na + nd:] = np.linspace(s, 0, max(0, n - na - nd))
    return env


def chord(freqs, dur, gain=0.12, detune=0.004):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for i, f in enumerate(freqs):
        for k, amp in ((1, 1.0), (2, 0.35), (3, 0.12)):
            out += amp * np.sin(2 * np.pi * f * k * (1 + detune * (i - 1)) * t + i)
    lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * t)
    return (out / (len(freqs) * 1.5)) * adsr(n, 0.35, 0.4, 0.55, 0.9) * lfo * gain


def note(semi: int) -> float:
    return 440.0 * 2 ** ((semi - 9) / 12)


CHORDS = [
    [-9, -2, 3],    # Fm-ish 相对 A=0 -> 用半音数表达
    [-5, 2, 7],
    [-7, 0, 5],
    [-4, 3, 8],
    [-9, -2, 3],
    [-5, 2, 7],
    [-7, 0, 5],
    [-2, 5, 10],
]


def build(duration: float, seed: int = 7) -> np.ndarray:
    total = int(duration * SR) + SR
    buf = np.zeros(total)
    rng = np.random.default_rng(seed)
    pos = 0
    i = 0
    while pos < total:
        c = CHORDS[i % len(CHORDS)]
        d = 3.4 + 0.6 * (i % 3)
        seg = chord([note(s) for s in c], d, gain=0.10)
        end = pos + len(seg)
        buf[pos:end] += seg[: max(0, min(len(seg), total - pos))]
        pos += int(d * 0.92 * SR)
        i += 1
        # 稀疏的高音点缀
        if i % 4 == 0:
            f = note(c[2] + 12)
            n = int(1.6 * SR)
            t = np.arange(n) / SR
            spark = np.sin(2 * np.pi * f * t) * np.exp(-3.2 * t) * 0.035
            st = min(pos, total - n)
            if st > 0:
                buf[st:st + n] += spark
    # 低频铺底
    t = np.arange(total) / SR
    sub = 0.035 * np.sin(2 * np.pi * note(-21) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t))
    buf += sub
    # 淡入淡出 + 轻微噪声底
    fade = int(1.5 * SR)
    buf[:fade] *= np.linspace(0, 1, fade)
    buf[-fade:] *= np.linspace(1, 0, fade)
    buf += rng.normal(0, 0.0016, total)
    peak = np.max(np.abs(buf)) or 1
    buf = buf / peak * 0.7
    return buf


def write_wav(path: Path, data: np.ndarray) -> None:
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    data = build(args.duration, args.seed)
    write_wav(Path(args.out), data)
    print(f"{args.out}: {len(data) / SR:.1f}s")


if __name__ == "__main__":
    main()
