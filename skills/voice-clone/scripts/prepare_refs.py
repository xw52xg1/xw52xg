#!/usr/bin/env python3
"""
prepare_refs.py — 从《一二的布布熊》对白视频提取「一二（女声）/ 布布（男声）」参考音频。

复现 results/2026-12-12/voice-clone/ 的全部流程：
  抽音轨 → 按字幕帧时间轴切 5 句 → highpass+loudnorm → 按说话人拼接成 yier_ref.wav / bubu_ref.wav
  → 写 manifest.json。

用法：
  python3 prepare_refs.py --video "/path/to/f5a95fc212054d583d59efbb8e13dc0e.mp4" --out ./voice-clone

依赖：ffmpeg（PATH 中，或先 pip install imageio-ffmpeg，脚本会自动回退调用 vendored 二进制）。

注意：
- 时间轴是逐字幕帧人工核对的结果（±0.1–0.3s），不是能量 VAD（BGM 全程满能量，VAD 不可用）。
- 输出参考音频带 BGM 底噪，仅作零样本起点；正式克隆请见 ../../SKILL.md 第 4 节换干净素材。
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

# (name, speaker, t_start, t_end, text)  —— 与 manifest.json 一致
SEGMENTS = [
    ("yier_l1", "一二", 0.85, 2.35, "脚后跟好冷啊"),
    ("bubu_l2", "布布", 2.75, 4.70, "快穿上这个棉拖"),
    ("bubu_l3", "布布", 4.80, 6.35, "可以包住脚后跟"),
    ("yier_l4", "一二", 6.85, 8.10, "哇暖暖的"),
    ("yier_l5", "一二", 8.30, 9.65, "脚后跟不冷啦"),
]

PROMPT_TEXT = {
    "yier": "脚后跟好冷啊。哇暖暖的。脚后跟不冷啦。",
    "bubu": "快穿上这个棉拖。可以包住脚后跟。",
}


def find_ffmpeg():
    if shutil.which("ffmpeg"):
        return shutil.which("ffmpeg")
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit("找不到 ffmpeg：请安装 ffmpeg，或 pip install imageio-ffmpeg")


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, help="源视频路径（如 f5a95fc212054d583d59efbb8e13dc0e.mp4）")
    ap.add_argument("--out", required=True, help="输出目录")
    args = ap.parse_args()

    ff = find_ffmpeg()
    refs = os.path.join(args.out, "refs")
    os.makedirs(refs, exist_ok=True)
    full = os.path.join(args.out, "_full_44k_mono.wav")

    print(f"[1/4] 抽音轨 -> {full}")
    run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", args.video, "-ac", "1", "-ar", "44100", full])

    print("[2/4] 切分 5 句并响度归一 (-23 LUFS, TP=-1.5)")
    for name, speaker, a, b, text in SEGMENTS:
        dur = f"{b - a:.3f}"
        run([ff, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{a}", "-t", dur, "-i", full,
             "-af", "highpass=f=80,loudnorm=I=-23:TP=-1.5:LRA=11",
             "-ac", "1", "-ar", "44100", os.path.join(refs, f"{name}.wav")])

    print("[3/4] 拼接 yier_ref.wav / bubu_ref.wav（句间 0.3s 静音）")
    sil = os.path.join(args.out, "_silence_0.3s.wav")
    run([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
         "-i", "anullsrc=r=44100:cl=mono", "-t", "0.3", sil])

    def concat(parts, out_name):
        cmd = [ff, "-hide_banner", "-loglevel", "error", "-y"]
        for i, p in enumerate(parts):
            cmd += ["-i", p]
            if i != len(parts) - 1:
                cmd += ["-i", sil]
        n = 2 * len(parts) - 1
        filt = "".join(f"[{i}:a]" for i in range(n)) + f"concat=n={n}:v=0:a=1[out]"
        cmd += ["-filter_complex", filt, "-map", "[out]", os.path.join(refs, out_name)]
        run(cmd)

    concat([os.path.join(refs, "yier_l1.wav"),
            os.path.join(refs, "yier_l4.wav"),
            os.path.join(refs, "yier_l5.wav")], "yier_ref.wav")
    concat([os.path.join(refs, "bubu_l2.wav"),
            os.path.join(refs, "bubu_l3.wav")], "bubu_ref.wav")

    print("[4/4] 写 manifest.json")
    manifest = {
        "created": "2026-12-12",
        "source_video": os.path.abspath(args.video),
        "utterances": [
            {"file": f"refs/{name}.wav", "speaker": speaker, "t_start": a, "t_end": b, "text": text}
            for name, speaker, a, b, text in SEGMENTS
        ],
        "references_for_zero_shot": {
            "yier_ref.wav": {"built_from": ["refs/yier_l1.wav", "refs/yier_l4.wav", "refs/yier_l5.wav"], "prompt_text": PROMPT_TEXT["yier"]},
            "bubu_ref.wav": {"built_from": ["refs/bubu_l2.wav", "refs/bubu_l3.wav"], "prompt_text": PROMPT_TEXT["bubu"]},
        },
        "audio_processing": "highpass=f=80 + loudnorm(I=-23:TP=-1.5:LRA=11), mono, 44.1kHz",
        "warning": "参考音频含 BGM 底噪；高保真克隆请按 skill 第 4 节扩充干净素材",
    }
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("完成。零样本 prompt_text:")
    for k, v in PROMPT_TEXT.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
