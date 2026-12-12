#!/usr/bin/env python3
"""Generate original, deterministic electronic scores and timing tracks (no external APIs)."""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pipeline" / "public" / "audio"
OUT.mkdir(parents=True, exist_ok=True)
SR = 48_000
RNG = np.random.default_rng(20261212)


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69.0) / 12.0)


def pan_gains(pan: float) -> tuple[float, float]:
    angle = (max(-1.0, min(1.0, pan)) + 1.0) * math.pi / 4
    return math.cos(angle), math.sin(angle)


def place(track: np.ndarray, signal: np.ndarray, start: float, pan: float = 0.0) -> None:
    i = max(0, int(start * SR))
    if i >= len(track):
        return
    n = min(len(signal), len(track) - i)
    left, right = pan_gains(pan)
    track[i : i + n, 0] += signal[:n] * left
    track[i : i + n, 1] += signal[:n] * right


def note(freq: float, duration: float, amp: float, kind: str = "pluck") -> np.ndarray:
    n = max(1, int(duration * SR))
    t = np.arange(n, dtype=np.float64) / SR
    if kind == "pad":
        attack = np.minimum(1.0, t / 0.35)
        release = np.minimum(1.0, (duration - t) / 0.55)
        env = np.maximum(0.0, attack * release)
        sig = (
            np.sin(2 * np.pi * freq * t)
            + 0.30 * np.sin(2 * np.pi * freq * 2.002 * t + 0.3)
            + 0.13 * np.sin(2 * np.pi * freq * 0.5 * t)
        ) / 1.43
    elif kind == "bass":
        env = np.minimum(1.0, t / 0.012) * np.exp(-t * 3.3)
        sig = np.sin(2 * np.pi * freq * t) + 0.22 * np.sin(2 * np.pi * freq * 2 * t)
    elif kind == "marimba":
        env = np.minimum(1.0, t / 0.004) * np.exp(-t * 6.8)
        sig = (
            np.sin(2 * np.pi * freq * t)
            + 0.38 * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-t * 13)
            + 0.12 * np.sin(2 * np.pi * freq * 9.1 * t) * np.exp(-t * 20)
        )
    elif kind == "chime":
        env = np.minimum(1.0, t / 0.006) * np.exp(-t * 3.4)
        sig = np.sin(2 * np.pi * freq * t) + 0.24 * np.sin(2 * np.pi * freq * 2.76 * t)
    else:
        env = np.minimum(1.0, t / 0.006) * np.exp(-t * 5.0)
        sig = (
            np.sin(2 * np.pi * freq * t)
            + 0.24 * np.sin(2 * np.pi * freq * 2 * t)
            + 0.08 * np.sin(2 * np.pi * freq * 3 * t)
        ) / 1.32
    return (sig * env * amp).astype(np.float32)


def kick(amp: float = 0.34) -> np.ndarray:
    duration = 0.34
    t = np.arange(int(duration * SR), dtype=np.float64) / SR
    phase = 2 * np.pi * (48 * t + 65 * (1 - np.exp(-t * 28)) / 28)
    return (np.sin(phase) * np.exp(-t * 13) * amp).astype(np.float32)


def hat(amp: float = 0.045, duration: float = 0.075) -> np.ndarray:
    t = np.arange(int(duration * SR), dtype=np.float64) / SR
    noise = RNG.standard_normal(len(t))
    high = np.concatenate(([0.0], np.diff(noise)))
    return (high * np.exp(-t * 55) * amp).astype(np.float32)


def clap(amp: float = 0.09) -> np.ndarray:
    duration = 0.20
    t = np.arange(int(duration * SR), dtype=np.float64) / SR
    noise = RNG.standard_normal(len(t))
    env = np.exp(-t * 24) * (0.65 + 0.35 * np.sin(2 * np.pi * 31 * t) ** 2)
    return (noise * env * amp).astype(np.float32)


def whoosh(duration: float = 0.38, amp: float = 0.07) -> np.ndarray:
    t = np.arange(int(duration * SR), dtype=np.float64) / SR
    noise = RNG.standard_normal(len(t))
    # Smooth noise into a soft, cinematic transition rather than harsh white noise.
    smooth = np.convolve(noise, np.ones(18) / 18, mode="same")
    env = np.sin(np.pi * np.clip(t / duration, 0, 1)) ** 2
    return (smooth * env * amp).astype(np.float32)


def write_wav(path: Path, data: np.ndarray, peak: float = 0.88, target_mean_dbfs: float = -22.5) -> None:
    # Short stereo cross-delay creates space without external impulse assets.
    wet = data.copy()
    for delay_s, gain in [(0.113, 0.13), (0.227, 0.075)]:
        d = int(delay_s * SR)
        if d < len(data):
            wet[d:, 0] += data[:-d, 1] * gain
            wet[d:, 1] += data[:-d, 0] * gain
    fade_in = min(len(wet), int(0.18 * SR))
    fade_out = min(len(wet), int(0.85 * SR))
    wet[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    wet[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    # Match average programme level across sparse and percussive arrangements.
    # Leave generous true-peak-style headroom; attenuate rather than squash if needed.
    measured_mean = 10 * math.log10(float(np.mean(wet * wet)) + 1e-12)
    gain = min(10 ** ((target_mean_dbfs - measured_mean) / 20), 4.0)
    wet *= gain
    maxima = float(np.max(np.abs(wet))) or 1.0
    if maxima > peak:
        wet *= peak / maxima
    pcm = (np.clip(wet, -1, 1) * 32767).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(2)
        handle.setsampwidth(2)
        handle.setframerate(SR)
        handle.writeframes(pcm.tobytes())


def score(name: str, seconds: float, style: str, cuts: list[float]) -> None:
    bpm = {"craft": 96, "rea": 104, "stickman": 108, "pixelle": 100}.get(style, 120)
    beat = 60.0 / bpm
    bar = beat * 4
    track = np.zeros((int(seconds * SR), 2), dtype=np.float32)
    progression = [
        (48, [0, 4, 7, 14]),
        (45, [0, 3, 7, 12]),
        (41, [0, 4, 7, 14]),
        (43, [0, 4, 7, 11]),
    ]
    sparse = style in {"craft", "rea"}
    playful = style == "stickman"
    warm = style == "pixelle"
    bars = math.ceil(seconds / bar)
    for b in range(bars):
        start = b * bar
        root, intervals = progression[b % len(progression)]
        if start >= seconds:
            break
        pad_amp = 0.036 if sparse else (0.042 if playful else 0.052)
        for j, interval in enumerate(intervals):
            place(track, note(hz(root + 12 + interval), bar + 0.25, pad_amp, "pad"), start, (j - 1.5) * 0.28)
        arp = [0, 1, 2, 3, 2, 1, 3, 2]
        steps = 8 if not sparse else 4
        for s in range(steps):
            at = start + s * (bar / steps)
            if at >= seconds:
                continue
            interval = intervals[arp[s % len(arp)]]
            kind = "marimba" if playful or warm else "pluck"
            amp = 0.115 if playful else (0.075 if sparse else 0.095)
            place(track, note(hz(root + 24 + interval), beat * 0.9, amp, kind), at, -0.45 + 0.9 * (s / max(1, steps - 1)))
        if not sparse:
            for q in range(4):
                at = start + q * beat
                place(track, note(hz(root), beat * 0.8, 0.12, "bass"), at, 0)
                if not playful or q in (0, 2):
                    place(track, kick(0.25 if playful else 0.34), at, 0)
                if q in (1, 3):
                    place(track, clap(0.045 if playful else 0.075), at, 0.08)
                place(track, hat(0.022 if playful else 0.035), at + beat * 0.5, 0.35 if q % 2 else -0.35)
    for cut in cuts:
        if 0.35 < cut < seconds - 0.2:
            place(track, whoosh(), cut - 0.34, -0.15)
            place(track, note(hz(84), 0.65, 0.075, "chime"), cut, 0.2)
    # A small resolving motif at the end.
    for k, interval in enumerate([0, 4, 7, 12]):
        at = seconds - 1.25 + k * 0.16
        if at > 0:
            place(track, note(hz(72 + interval), 0.9, 0.06, "chime"), at, (k - 1.5) * 0.22)
    write_wav(OUT / f"{name}.wav", track)


def pixelle_timing_tracks() -> None:
    roots = [60, 62, 65, 67]
    for i, root in enumerate(roots):
        seconds = 2.5
        data = np.zeros((int(seconds * SR), 2), dtype=np.float32)
        for k, interval in enumerate([0, 7, 12]):
            place(data, note(hz(root + interval), 1.8, 0.055, "chime"), 0.12 + k * 0.22, (k - 1) * 0.3)
        write_wav(OUT / f"pixelle_scene_{i}.wav", data, peak=0.65)


if __name__ == "__main__":
    specs = [
        ("craft", 10.0, "craft", [2.5, 5.0, 7.5]),
        ("rea", 10.0, "rea", [2.0, 4.0, 6.0, 8.0]),
        ("remotion", 8.0, "remotion", [8 / 3, 5.5]),
        ("hyperframes", 10.0, "hyperframes", [2.8, 6.3]),
        ("pixelle", 10.0, "pixelle", [2.5, 5.0, 7.5]),
        ("stickman", 12.0, "stickman", [4.0, 8.0]),
        ("combined", 48.0, "combined", [4, 9, 15, 20, 26, 32, 38, 44]),
    ]
    for args in specs:
        score(*args)
        print(f"generated {args[0]}.wav ({args[1]:.1f}s)")
    pixelle_timing_tracks()
    print("generated 4 Pixelle timing tracks")
