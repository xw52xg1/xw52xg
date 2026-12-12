#!/usr/bin/env python3
"""可爱感 BGM：五声音阶拨弦 + 软垫，纯合成、确定性、无人声。

比第一轮的氛围垫乐更轻快：拨弦（衰减正弦 + 轻微泛音）、每 4 拍一次点缀、
底下铺一层大三和弦，音量压得很低，只做人声背后的暖场。
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100


def pluck(freq: float, dur: float, gain=0.16) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.exp(-6.5 * t) * (1 - np.exp(-140 * t))
    tone = (np.sin(2 * np.pi * freq * t) * 1.0
            + 0.32 * np.sin(2 * np.pi * freq * 2 * t)
            + 0.12 * np.sin(2 * np.pi * freq * 3 * t)
            + 0.05 * np.sin(2 * np.pi * freq * 4.02 * t))
    return tone * env * gain


def pad(freqs, dur: float, gain=0.05) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for i, f in enumerate(freqs):
        out += np.sin(2 * np.pi * f * t + i) * 0.6
        out += np.sin(2 * np.pi * f * 2 * t) * 0.12
    lfo = 0.86 + 0.14 * np.sin(2 * np.pi * 0.13 * t)
    env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.8)
    return out / (len(freqs) * 1.2) * lfo * env * gain


def midi(semi: float) -> float:
    return 440.0 * 2 ** ((semi - 69) / 12)


# C 大调五声：C D E G A
SCALE = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81]

MELODY = [
    [4, 2, 4, 5], [4, 3, 2, None], [5, 4, 2, 4], [3, 5, 4, None],
    [4, 2, 4, 7], [5, 4, 3, 2], [4, 5, 3, 4], [2, 4, 5, None],
    [4, 2, 3, 5], [4, 5, 4, None],
]
CHORDS = [[48, 52, 55], [53, 57, 60], [55, 59, 62], [48, 52, 55]]


def build(duration: float, seed=11) -> np.ndarray:
    total = int(duration * SR) + SR
    buf = np.zeros(total)
    rng = np.random.default_rng(seed)
    bpm = 92
    beat = 60 / bpm
    # 拨弦旋律
    tpos = 0.35
    for i, bar in enumerate(MELODY):
        for j, note in enumerate(bar):
            if note is None:
                continue
            at = tpos + j * beat * 0.5
            if at >= total / SR:
                break
            seg = pluck(midi(SCALE[note]), 1.5, 0.11 if j == 0 else 0.085)
            s = int(at * SR)
            e = min(total, s + len(seg))
            buf[s:e] += seg[: e - s]
        tpos += beat * 2
    # 软垫和弦
    tpos = 0.0
    k = 0
    while tpos < total / SR:
        ch = CHORDS[k % len(CHORDS)]
        seg = pad([midi(x) for x in ch], beat * 4, 0.045)
        s = int(tpos * SR)
        e = min(total, s + len(seg))
        buf[s:e] += seg[: e - s]
        tpos += beat * 4
        k += 1
    # 轻微铃声点缀
    for i in range(int(duration / 6) + 1):
        at = 3.0 + i * 6.0 + rng.uniform(-0.2, 0.2)
        if at >= total / SR:
            break
        f = midi(SCALE[7 + (i % 2)])
        n = int(1.2 * SR)
        t = np.arange(n) / SR
        bell = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t)) \
            * np.exp(-4.0 * t) * 0.045
        s = int(max(0, at) * SR)
        e = min(total, s + n)
        buf[s:e] += bell[: e - s]
    fade = int(1.2 * SR)
    buf[:fade] *= np.linspace(0, 1, fade)
    buf[-fade:] *= np.linspace(1, 0, fade)
    buf += rng.normal(0, 0.0012, total)
    peak = np.max(np.abs(buf)) or 1
    return buf / peak * 0.62


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args()
    data = build(args.duration)
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    with wave.open(args.out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"{args.out}: {len(data) / SR:.1f}s")


if __name__ == "__main__":
    main()
