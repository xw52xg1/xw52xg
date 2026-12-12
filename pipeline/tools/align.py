#!/usr/bin/env python3
"""句级字幕对齐：把旁白脚本对齐到真实 TTS 音频。

策略（确定性，无随机）：
1. 按字符数（去标点）估算每句的时长占比；
2. 用 ffmpeg silencedetect 找真实停顿；
3. 句末为 。！？ 的边界，吸附到 ±window 内最近的停顿中心；
4. 输出 sentence-level SRT + JSON 时间轴，供渲染器与质检共同使用。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from media import ffmpeg_bin  # noqa: E402

FINAL = "。！？!?"


@dataclass
class Line:
    text: str
    start: float
    end: float

    @property
    def dur(self) -> float:
        return max(0.01, self.end - self.start)


def char_weight(s: str) -> int:
    return len(re.sub(r"[\s，。！？、：；,.!?:;“”\"'（）()《》—…\-]", "", s)) or 1


def probe_duration(path: Path) -> float:
    out = subprocess.run(
        [ffmpeg_bin(), "-hide_banner", "-i", str(path)],
        capture_output=True, text=True,
    ).stderr
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", out)
    if not m:
        raise RuntimeError(f"无法读取时长: {path}")
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def detect_gaps(path: Path, noise: str = "-32dB", dur: float = 0.18) -> list[tuple[float, float]]:
    out = subprocess.run(
        [ffmpeg_bin(), "-hide_banner", "-i", str(path),
         "-af", f"silencedetect=noise={noise}:d={dur}", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    starts = [float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", out)]
    gaps = list(zip(starts, ends))
    return gaps


def align(sentences: list[str], audio: Path, lead_in: float = 0.0,
          tail: float = 0.45, snap_window: float = 1.1) -> list[Line]:
    total = probe_duration(audio)
    gaps = detect_gaps(audio)
    centers = [(a + b) / 2 for a, b in gaps if b - a >= 0.18]
    weights = [char_weight(s) for s in sentences]
    spoken = total - lead_in - tail
    wsum = sum(weights)
    cursor = lead_in
    lines: list[Line] = []
    for i, (text, w) in enumerate(zip(sentences, weights)):
        natural = spoken * w / wsum
        start = cursor
        end = cursor + natural
        if i < len(sentences) - 1 and text.rstrip()[-1:] in FINAL:
            # 吸附到最近的停顿中心
            near = [c for c in centers if abs(c - end) <= snap_window]
            if near:
                end = min(near, key=lambda c: abs(c - end))
        lines.append(Line(text, round(start, 3), round(end, 3)))
        cursor = end
    lines[-1].end = round(min(total, total - 0.02), 3)
    return lines


def to_srt(lines: list[Line], offset: float = 0.0) -> str:
    def ts(t: float) -> str:
        t = max(0.0, t + offset)
        h = int(t // 3600)
        m = int((t % 3600) // 60)
        s = int(t % 60)
        ms = int(round((t - int(t)) * 1000))
        if ms == 1000:
            s, ms = s + 1, 0
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    out = []
    for i, ln in enumerate(lines, 1):
        out.append(f"{i}\n{ts(ln.start)} --> {ts(ln.end)}\n{ln.text}\n")
    return "\n".join(out)


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("script", help="JSON：{audio, sentences[]}")
    ap.add_argument("-o", "--out", default="timeline.json")
    args = ap.parse_args()

    payload = json.loads(Path(args.script).read_text())
    lines = align(payload["sentences"], Path(payload["audio"]))
    Path(args.out).write_text(json.dumps(
        {"audio": payload["audio"], "lines": [asdict(l) for l in lines]},
        ensure_ascii=False, indent=2))
    srt = Path(args.out).with_suffix(".srt")
    srt.write_text(to_srt(lines), encoding="utf-8")
    for ln in lines:
        print(f"{ln.start:7.2f} → {ln.end:7.2f}  {ln.text}")
    print(f"\n写入 {args.out} / {srt}")


if __name__ == "__main__":
    main()
