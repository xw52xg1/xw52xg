#!/usr/bin/env python3
"""Verify actual MP4 streams/decode/audio and build a source-free Drive staging tree."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pipeline/out"
PUBLIC = ROOT / "pipeline/public"
DOCS = ROOT / "docs"
DELIVERY = ROOT / "deliverables/2026-12-12"
REA_SOURCE = ROOT / "pipeline/.cache/rea/reference"
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")
MAX_DRIVE_BYTES = 100 * 1024 * 1024
FONT = ImageFont.truetype(str(ROOT / ".tools/fonts/NotoSansCJKsc-Bold.otf"), 26)
FONT_SMALL = ImageFont.truetype(str(ROOT / ".tools/fonts/NotoSansCJKsc-Regular.otf"), 21)

FILMS = [
    {"key": "craft", "source": "01_craft-anything_clean-room.mp4", "delivery": "01_craft-anything_clean-room.mp4", "title": "Craft Anything · 能力复刻", "duration": 10, "frames": 240, "mode": "Remotion 能力复刻（Craft 引擎未运行）"},
    {"key": "rea", "source": "02_rea-video_breakdown.mp4", "delivery": "02_rea-video_breakdown.mp4", "title": "rea-video · 真实拆片", "duration": 10, "frames": 240, "mode": "离线 decompose + 3/3 Agent 看图复核 + Remotion"},
    {"key": "remotion", "source": "01-reference_remotion.mp4", "delivery": "03_remotion_react-reference.mp4", "title": "Remotion · React 参考片", "duration": 8, "frames": 192, "mode": "Remotion 4.0.549 实际渲染"},
    {"key": "hyperframes", "source": "04_hyperframes_html-to-mp4.mp4", "delivery": "04_hyperframes_html-to-mp4.mp4", "title": "HyperFrames · HTML 时间线", "duration": 10, "frames": 240, "mode": "HyperFrames CLI 0.10.36 实际渲染"},
    {"key": "pixelle", "source": "05_pixelle-video_html-pipeline.mp4", "delivery": "05_pixelle-video_html-pipeline.mp4", "title": "Pixelle-Video · 模板流水线", "duration": 10, "frames": 240, "mode": "HTMLFrameGenerator + VideoService 实际运行"},
    {"key": "stickman", "source": "06_stickman-video-director_B10-zh.mp4", "delivery": "06_stickman-video-director_B10-zh.mp4", "title": "Stickman B10 · 中文本地化", "duration": 16, "frames": 384, "mode": "B10 上游暖色工程外部本地化（本地候选）"},
    {"key": "combined", "source": "07_six-repos_combined-film.mp4", "delivery": "07_six-repos_combined-film.mp4", "title": "六仓库协作 · 48 秒综合片", "duration": 48, "frames": 1152, "mode": "Remotion 嵌入六路真实 MP4 + 连续原创总谱"},
]


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, text=True, capture_output=True, check=True)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def audio_payload_sha(path: Path) -> str:
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-map", "0:a:0", "-c", "copy", "-f", "data", "-"], capture_output=True, check=True).stdout
    return hashlib.sha256(raw).hexdigest()


def probe(path: Path) -> dict:
    return json.loads(run([
        FFPROBE, "-v", "error", "-count_frames", "-show_entries",
        "format=duration,size,bit_rate:stream=index,codec_name,codec_type,width,height,pix_fmt,color_range,r_frame_rate,avg_frame_rate,start_time,duration,nb_frames,nb_read_frames,sample_rate,channels,bit_rate",
        "-of", "json", str(path),
    ]).stdout)


def audio_stats(path: Path) -> dict:
    p = run([FFMPEG, "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"])
    mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", p.stderr)
    peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", p.stderr)
    if not mean or not peak:
        raise RuntimeError(f"Could not measure audio: {path}\n{p.stderr[-1500:]}")
    silence = run([FFMPEG, "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af", "silencedetect=n=-50dB:d=2.5", "-f", "null", "-"])
    return {
        "meanDbfs": float(mean.group(1)),
        "peakDbfs": float(peak.group(1)),
        "silenceIntervalsOver2_5sAtMinus50dB": len(re.findall(r"silence_start:", silence.stderr)),
        "reviewScope": "signal-level decode/level/silence checks; not a human listening pass",
    }


def black_events(path: Path) -> list[str]:
    p = run([FFMPEG, "-hide_banner", "-nostats", "-i", str(path), "-map", "0:v:0", "-vf", "blackdetect=d=0.25:pix_th=0.02", "-an", "-f", "null", "-"])
    return re.findall(r"black_start:[^\n]+", p.stderr)


def contact_sheet(path: Path, film: dict, destination: Path):
    combined = film["key"] == "combined"
    preferred = {
        # At 25.0s the combined film shows B10 source t=14.5s (the closing payoff).
        "combined": [2.0, 6.0, 11.5, 17.5, 25.0, 28.5, 35.8, 40.5, 46.5],
        "stickman": [0.8, 3.0, 6.2, 8.9, 11.4, 15.2],
        "craft": [0.8, 2.7, 5.1, 7.6, 8.8, 9.75],
    }
    times = preferred.get(film["key"], [round((i + 0.5) * film["duration"] / 6, 3) for i in range(6)])
    indices = [min(film["frames"] - 1, round(t * 24)) for t in times]
    expression = "+".join(f"eq(n,{i})" for i in indices)
    rows = 3 if combined else 2
    raw = destination.with_suffix(".raw.jpg")
    run([
        FFMPEG, "-v", "error", "-y", "-i", str(path), "-vf",
        f"select='{expression}',scale=640:360,tile=3x{rows}", "-frames:v", "1", "-q:v", "2", str(raw),
    ])
    grid = Image.open(raw).convert("RGB")
    raw.unlink()
    header = 66
    sheet = Image.new("RGB", (1920, grid.height + header), "#080d18")
    sheet.paste(grid, (0, header))
    d = ImageDraw.Draw(sheet)
    d.text((24, 16), f"{film['title']}   ·   1280×720 / 24fps / {film['frames']} frames", font=FONT, fill="#eef4ff")
    for i, (t, frame) in enumerate(zip(times, indices)):
        x = (i % 3) * 640
        y = header + (i // 3) * 360
        d.rectangle((x + 10, y + 10, x + 208, y + 44), fill="#080d18")
        d.text((x + 18, y + 12), f"{t:05.2f}s · f{frame:04d}", font=FONT_SMALL, fill="#78f6c2")
    destination.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(destination, quality=92)


def zip_tree(source: Path, destination: Path, prefix: str):
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for file in sorted(source.rglob("*")):
            if file.is_file() and file.resolve() != destination.resolve():
                z.write(file, str(Path(prefix) / file.relative_to(source)))


def verify_film(film: dict) -> dict:
    path = OUT / film["source"]
    if not path.is_file():
        raise FileNotFoundError(path)
    size = path.stat().st_size
    if not 0 < size < MAX_DRIVE_BYTES:
        raise RuntimeError(f"Drive size gate failed: {path} = {size}")
    data = probe(path)
    videos = [s for s in data["streams"] if s["codec_type"] == "video"]
    audios = [s for s in data["streams"] if s["codec_type"] == "audio"]
    assert len(videos) == 1 and len(audios) == 1, (path, data)
    v, a = videos[0], audios[0]
    actual_frames = int(v.get("nb_read_frames") or 0)
    checks = {
        "h264": v["codec_name"] == "h264",
        "aac": a["codec_name"] == "aac",
        "1280x720": (v.get("width"), v.get("height")) == (1280, 720),
        "24fps": v.get("r_frame_rate") == "24/1" and v.get("avg_frame_rate") == "24/1",
        "exactDecodedFrames": actual_frames == film["frames"],
        "duration": abs(float(v["duration"]) - film["duration"]) < 0.02 and abs(float(data["format"]["duration"]) - film["duration"]) < 0.03,
        "zeroStart": abs(float(v.get("start_time", 0))) < 0.001 and abs(float(a.get("start_time", 0))) < 0.001,
        "audio48kStereo": a.get("sample_rate") == "48000" and a.get("channels") == 2,
        "planar420": v.get("pix_fmt") in {"yuv420p", "yuvj420p"},
        "under100MiB": size < MAX_DRIVE_BYTES,
    }
    decoded = run([FFMPEG, "-v", "error", "-i", str(path), "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"])
    checks["fullDecodeNoErrors"] = not decoded.stderr.strip()
    audio = audio_stats(path)
    mean_range = (-23.0, -17.0) if film["key"] == "stickman" else (-27.0, -22.0)
    peak_range = (-6.0, -1.0) if film["key"] == "stickman" else (-12.0, -5.0)
    checks["programmeLevelWithinDeliveryRange"] = mean_range[0] <= audio["meanDbfs"] <= mean_range[1] and peak_range[0] <= audio["peakDbfs"] <= peak_range[1]
    checks["noLongSilenceOver2_5sAtMinus50dB"] = audio["silenceIntervalsOver2_5sAtMinus50dB"] == 0
    blacks = black_events(path)
    checks["noUnintendedBlackIntervalOver0_25s"] = len(blacks) == 0
    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        raise RuntimeError(f"QA failed for {path.name}: {failed}; video={v}; audio={audio}; black={blacks}; decode={decoded.stderr[-500:]}")
    return {
        **film,
        "bytes": size,
        "sha256": sha(path),
        "video": v,
        "audioStream": a,
        "formatDuration": float(data["format"]["duration"]),
        "actualDecodedFrames": actual_frames,
        "audioMeasurement": audio,
        "blackEvents": blacks,
        "checks": checks,
    }


def main():
    # Preserve upstream diagnostic evidence in Git before staging.
    evidence = DOCS / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    checks = sorted((ROOT / "pipeline/hyperframes-projects/standalone/.hyperframes/artifacts/checks").glob("*.json"), key=lambda p: p.stat().st_mtime)
    hyper = json.loads(checks[-1].read_text())
    if not hyper.get("ok"):
        raise RuntimeError("Latest HyperFrames check is not ok")
    shutil.copy2(checks[-1], evidence / "hyperframes-check.json")

    results = [verify_film(f) for f in FILMS]
    by_key = {r["key"]: r for r in results}
    for key, result in by_key.items():
        if key == "combined":
            continue
        clip = PUBLIC / "clips" / f"{key}.mp4"
        if not clip.is_file() or sha(clip) != result["sha256"]:
            raise RuntimeError(f"Combined input clip is stale or missing: {clip}")
    analysis_summary = json.loads((PUBLIC / "analysis/summary.json").read_text())
    if analysis_summary.get("sourceSha256") != by_key["remotion"]["sha256"]:
        raise RuntimeError("rea summary sourceSha256 does not match the delivered Remotion reference MP4")
    stickman = by_key["stickman"]
    b10_audio_path = ROOT / "pipeline/stickman-projects/b10-warm-zh/audio.m4a"
    b10_source_payload_sha = audio_payload_sha(b10_audio_path)
    b10_output_payload_sha = audio_payload_sha(OUT / stickman["source"])
    if b10_source_payload_sha != b10_output_payload_sha:
        raise RuntimeError("B10 output AAC payload differs from the upstream source audio")
    b10_manifest = {
        "schema": "stickman-b10-localization-run/1",
        "upstream": "kaomei/stickman-video-director@638c095e301c4836c9d498816b77746dee65510e",
        "upstreamSource": "skills/directing-stickman-videos/assets/b10/landscape-warm-v1/source",
        "route": "B · Code Engine / B10 project-local Python + Pillow + NumPy + FFmpeg",
        "scope": "Chinese localization of the upstream warm landscape sample; not a new story",
        "changes": ["1280x720 / 24fps / 384 frames", "Simplified Chinese semantic captions", "Noto Sans CJK SC Bold", "stronger top shade", "pendant shifted clear of captions"],
        "audio": {"file": "audio.m4a", "sha256": sha(b10_audio_path), "compressedPayloadSha256": b10_source_payload_sha, "outputPayloadMatches": True, "handling": "exact AAC stream copy", "origin": "upstream local synthesis; no narration"},
        "outputSha256": stickman["sha256"],
        "technicalChecks": stickman["checks"],
        "visualInspection": {"contactSheetTimesSeconds": [0.3, 1.8, 4.5, 6.2, 8.9, 10.3, 11.4, 12.3, 15.6], "fullSizeFinalFrame": True},
        "creativeAcceptance": "pending: full original-speed independent playback/listening gates and user review not claimed",
        "deliveryState": "local_candidate / pending_user_review",
    }
    b10_dir = ROOT / "pipeline/stickman-projects/b10-warm-zh"
    (b10_dir / "run-manifest.json").write_text(json.dumps(b10_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Human-readable automated QA report; visual contact-sheet review is separate.
    lines = [
        "# 自动技术验收报告", "", "日期：2026-12-12", "",
        "范围：ffprobe 实际计帧、全片音视频解码、流规格、起始时间戳、音频电平/长静音、0.25s 黑场、单文件 <100 MiB、SHA256。", "",
        "> 本报告不冒充人工全片听审或上游创意/用户验收。逐片联系表看图记录另见 `VISUAL_REVIEW.md`。", "",
        "| 成片 | 时长 | 实际解码帧 | 视频 / 像素格式 | 音频 | 平均 / 峰值 dBFS | 大小 | 自动检查 |", "| --- | ---: | ---: | --- | --- | ---: | ---: | --- |",
    ]
    for r in results:
        v, a, m = r["video"], r["audioStream"], r["audioMeasurement"]
        lines.append(f"| `{r['delivery']}` | {float(v['duration']):.3f}s | {r['actualDecodedFrames']} / {r['frames']} | H.264 {v['width']}×{v['height']} 24fps / {v['pix_fmt']} | AAC {a['sample_rate']}Hz {a['channels']}ch | {m['meanDbfs']:.1f} / {m['peakDbfs']:.1f} | {r['bytes'] / 1048576:.2f} MiB | {len(r['checks'])}/{len(r['checks'])} PASS |")
    original_means = [r["audioMeasurement"]["meanDbfs"] for r in results if r["key"] != "stickman"]
    lines += ["", "## 结论", "", "- 7/7 MP4 均为 1280×720、24fps、H.264 视频 + 48kHz 双声道 AAC；实际解码帧数与 Composition/构建规格完全一致。", "- 所有影片音视频起始时间均为 0；全片解码无错误；未检出超过 0.25s 的全黑区间或超过 2.5s 的 -50dB 长静音。", f"- 六条本轮原创配乐成片平均电平为 {min(original_means):.1f}～{max(original_means):.1f} dBFS，峰值均保留至少 5 dB 余量；B10 独立保留上游 AAC（约 -19.7 dBFS）。", "- Remotion 的 JPEG 帧路径输出为带色彩范围信息的 `yuvj420p`，其他路径为 `yuv420p`，均属 H.264 4:2:0。", "- 10 秒不是 AAC 1024-sample 帧的整数倍，因此 Craft/Rea 容器 metadata 为 10.005s；其视频流仍严格为 10.000s / 240 帧。", "- Pixelle 的四个静态 HTML 分镜是有意的模板硬切，不把静帧持续误判为渲染冻结。", "", "精确哈希见 `manifest.json` 与 Drive 根目录 `SHA256SUMS.txt`。", ""]
    (DOCS / "QA_REPORT.md").write_text("\n".join(lines), encoding="utf-8")

    if DELIVERY.exists():
        shutil.rmtree(DELIVERY)
    for sub in ("videos", "covers", "contact-sheets", "analysis", "audio/original-scores", "reports/licenses", "reports/evidence"):
        (DELIVERY / sub).mkdir(parents=True, exist_ok=True)

    for r in results:
        shutil.copy2(OUT / r["source"], DELIVERY / "videos" / r["delivery"])
        contact_sheet(OUT / r["source"], r, DELIVERY / "contact-sheets" / f"{Path(r['delivery']).stem}_contact-sheet.jpg")
    for cover in sorted((PUBLIC / "covers").glob("*.jpg")):
        with Image.open(cover) as im:
            if im.size != (1280, 720):
                raise RuntimeError(f"Bad cover size: {cover} {im.size}")
        shutil.copy2(cover, DELIVERY / "covers" / cover.name)

    # Real reviewed analysis, convenient entry points + complete archive.
    shutil.copytree(REA_SOURCE, DELIVERY / "analysis/rea-reference")
    for name in ("VIDEO.md", "report.html", "storyboard.jpg", "summary.json", "breakdown.json"):
        shutil.copy2(DOCS / "analysis/rea-reference" / name, DELIVERY / "analysis" / name)
    zip_tree(REA_SOURCE, DELIVERY / "analysis/rea-reference-complete.zip", "rea-reference")

    used_scores = ["craft", "rea", "remotion", "hyperframes", "pixelle", "combined"]
    for name in used_scores:
        shutil.copy2(PUBLIC / f"audio/{name}.wav", DELIVERY / f"audio/original-scores/{name}.wav")
    zip_tree(DELIVERY / "audio/original-scores", DELIVERY / "audio/original-scores.zip", "original-scores")
    shutil.copy2(b10_dir / "audio.m4a", DELIVERY / "audio/B10-upstream-source-audio.m4a")
    (DELIVERY / "audio/README.md").write_text(
        "# 音频交付说明\n\n- `original-scores.zip`：craft / rea / remotion / hyperframes / pixelle / combined 六条本轮 NumPy 确定性原创配乐，48kHz 双声道 PCM WAV，无第三方采样、无 AI 配音。\n"
        "- `B10-upstream-source-audio.m4a`：Stickman 上游 `landscape-warm-v1/source/audio.m4a` 原文件；其时间线记录为本地合成音乐、同步 Foley 和低环境声、无旁白。仅作本地复刻候选素材，权利边界见报告。\n"
        "- 所有 MP4 内已含 AAC 音轨；综合片嵌入片段静音，使用连续 `combined.wav`。\n", encoding="utf-8")

    # Reports and licenses only: never copy source directories or executable code.
    report_files = ["ORIGINAL_PROMPT_AND_BRANCH.md", "REPRODUCE.md", "TASK_REPORT.md", "LICENSES_AND_LIMITATIONS.md", "QA_REPORT.md", "DRIVE_DELIVERY.md"]
    if (DOCS / "VISUAL_REVIEW.md").exists():
        report_files.append("VISUAL_REVIEW.md")
    for name in report_files:
        shutil.copy2(DOCS / name, DELIVERY / "reports" / name)
    for file in (DOCS / "licenses").glob("*"):
        if file.is_file():
            shutil.copy2(file, DELIVERY / "reports/licenses" / file.name)
    shutil.copy2(evidence / "hyperframes-check.json", DELIVERY / "reports/evidence/hyperframes-check.json")
    shutil.copy2(ROOT / "pipeline/pixelle-projects/standalone/run-manifest.json", DELIVERY / "reports/evidence/pixelle-run-manifest.json")
    shutil.copy2(b10_dir / "run-manifest.json", DELIVERY / "reports/evidence/stickman-b10-run-manifest.json")
    shutil.copy2(b10_dir / "README.md", DELIVERY / "reports/evidence/Stickman-B10-本地化说明.md")
    shutil.copy2(ROOT / "README.md", DELIVERY / "reports/GitHub-README.md")
    folder_file = ROOT / "deliverables/drive-folders.json"
    folder_data = json.loads(folder_file.read_text()) if folder_file.exists() else {"root": {"url": ""}, "folders": {}}
    def folder_md(name: str) -> str:
        item = folder_data["folders"].get(name)
        return f"[{name}]({item['url']})" if item else f"`{name}`"
    root_url = folder_data["root"].get("url", "")
    (DELIVERY / "README.md").write_text(f"""# 六仓库协作出片 · 2026-12-12

**先看成品**：{folder_md('01_视频')} 中的 `07_six-repos_combined-film.mp4`（48 秒）；六支完整独立演示也在同一目录。

## 交付目录

- {folder_md('01_视频')}：7 支 MP4，均为 1280×720 / 24fps / H.264 + 48kHz AAC。
- {folder_md('02_封面与联系表')}：交付总览、7 张封面、7 张带时间戳联系表与预览 ZIP。
- {folder_md('03_拆片分析')}：rea-video 的 `VIDEO.md`、`summary.json`、故事板、HTML 报告和完整结果 ZIP。
- {folder_md('04_音频')}：六条本轮 NumPy 原创配乐 ZIP、B10 上游源 AAC 与音频说明。
- {folder_md('05_报告与许可')}：原始任务/分支、复现台账、任务报告、技术/看图 QA、许可证与限制。

日期根目录：{root_url}

## 读片前必须知道

1. **Craft** 独立片是基于固定源码与官方界面的 Remotion 能力复刻，**不是 Craft GUI 实录，Craft 引擎未在本沙箱运行**。
2. **Stickman B10** 是上游暖色样片的 720p/24fps 中文本地化候选，保留上游 AAC；不是全新故事，仍待完整原速听审与用户验收。
3. 48 秒综合片嵌入六路真实 MP4 的**标注节选**，并统一覆盖连续原创总谱；B10 槽位取 `9.5–15.5s` 保留结尾 payoff，完整 16 秒片独立交付。
4. 全部影片无旁白、无付费 AI API 调用。代码动画不称为视频模型生成，合成配乐不称为 AI 配音。

## 校验与代码定位

- `manifest.json`：实际计帧、流参数、电平、自动 QA 项和逐片 SHA256。
- `SHA256SUMS.txt`：媒体、封面、联系表与 ZIP 校验值。
- `GITHUB.json`：Git 分支、精确代码提交、六个固定上游提交及链接。
- 本目录**不含源码**；HTML 文件仅为 rea-video 生成的分析报告。完整 HTML 报告请下载对应 ZIP 解压后打开。
""", encoding="utf-8")
    zip_tree(DELIVERY / "reports", DELIVERY / "reports/reports-and-licenses.zip", "reports")
    # Build one visual archive with covers, all film sheets and overview after overview creation.

    # Overview board from actual covers.
    board = Image.new("RGB", (1920, 660), "#080d18")
    d = ImageDraw.Draw(board)
    d.text((32, 20), "六仓库协作出片 · 6 支独立演示 + 1 支 48 秒综合片", font=FONT, fill="#f5f1e7")
    order = ["craft", "rea", "remotion", "hyperframes", "pixelle", "stickman", "combined"]
    for i, key in enumerate(order):
        x = (i % 4) * 480
        y = 82 + (i // 4) * 286
        cover = Image.open(PUBLIC / f"covers/{key}.jpg").convert("RGB").resize((468, 263), Image.Resampling.LANCZOS)
        board.paste(cover, (x + 6, y))
        d.rectangle((x + 16, y + 12, x + 62, y + 46), fill="#080d18")
        d.text((x + 24, y + 13), f"{i + 1:02d}", font=FONT_SMALL, fill="#78f6c2")
    x, y = 3 * 480 + 24, 82 + 286 + 38
    d.text((x, y), "7 × MP4", font=ImageFont.truetype(str(ROOT / ".tools/fonts/NotoSansCJKsc-Bold.otf"), 48), fill="#78f6c2")
    d.text((x, y + 78), "1280×720 · 24 FPS\nH.264 / AAC · 中文字幕\n0 次付费 AI API 调用", font=FONT, fill="#d7e2f2", spacing=14)
    board.save(DELIVERY / "00_交付总览.jpg", quality=93)
    with zipfile.ZipFile(DELIVERY / "covers-and-contact-sheets.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for folder in ("covers", "contact-sheets"):
            for file in sorted((DELIVERY / folder).glob("*.jpg")):
                z.write(file, str(file.relative_to(DELIVERY)))
        z.write(DELIVERY / "00_交付总览.jpg", "00_交付总览.jpg")

    manifest = {
        "schema": "six-repo-video-delivery/1",
        "date": "2026-12-12",
        "branch": "arena/bf2680d3-xw52xg",
        "baseCommit": "a4002fe5f969861294ef4978cd736b05585632aa",
        "spec": {"width": 1280, "height": 720, "fps": 24, "videoCodec": "h264", "audioCodec": "aac", "audioSampleRate": 48000, "audioChannels": 2},
        "paidAiApiCalls": 0,
        "sourceUploaded": False,
        "craftEngineExecuted": False,
        "stickmanDeliveryState": "local_candidate / pending_user_review",
        "films": results,
    }
    (DELIVERY / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    forbidden_suffixes = {".py", ".pyc", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".rs", ".go", ".c", ".cc", ".cpp", ".toml", ".lock"}
    forbidden_dirs = {"third_party", "node_modules", ".git", "src"}
    for file in DELIVERY.rglob("*"):
        if not file.is_file():
            continue
        if file.stat().st_size >= MAX_DRIVE_BYTES:
            raise RuntimeError(f"File exceeds Drive limit: {file}")
        if file.suffix.lower() in forbidden_suffixes or any(part in forbidden_dirs for part in file.relative_to(DELIVERY).parts):
            raise RuntimeError(f"Source exclusion gate caught: {file}")
        if file.suffix == ".html" and file.name != "report.html":
            raise RuntimeError(f"Unexpected HTML source candidate: {file}")
        if file.suffix == ".zip":
            with zipfile.ZipFile(file) as z:
                for member in z.namelist():
                    p = Path(member)
                    if p.suffix.lower() in forbidden_suffixes or any(part in forbidden_dirs for part in p.parts):
                        raise RuntimeError(f"Source inside ZIP {file}: {member}")
                    if p.suffix == ".html" and p.name != "report.html":
                        raise RuntimeError(f"Unexpected HTML inside ZIP {file}: {member}")

    checksum_targets = [DELIVERY / "00_交付总览.jpg", DELIVERY / "covers-and-contact-sheets.zip"]
    for folder in ("videos", "covers", "contact-sheets"):
        checksum_targets += sorted((DELIVERY / folder).glob("*"))
    checksum_targets += [DELIVERY / "analysis/rea-reference-complete.zip", DELIVERY / "audio/original-scores.zip", DELIVERY / "audio/B10-upstream-source-audio.m4a", DELIVERY / "reports/reports-and-licenses.zip"]
    checksum_lines = [f"{sha(p)}  {p.relative_to(DELIVERY)}" for p in checksum_targets]
    (DELIVERY / "SHA256SUMS.txt").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

    upload_plan = []
    for p in sorted((DELIVERY / "videos").glob("*.mp4")):
        upload_plan.append({"path": str(p), "folder": "01_视频", "mime": "video/mp4"})
    for rel in ("00_交付总览.jpg", "covers-and-contact-sheets.zip"):
        p = DELIVERY / rel
        upload_plan.append({"path": str(p), "folder": "02_封面与联系表", "mime": "image/jpeg" if p.suffix == ".jpg" else "application/zip"})
    for folder in ("covers", "contact-sheets"):
        for p in sorted((DELIVERY / folder).glob("*.jpg")):
            upload_plan.append({"path": str(p), "folder": "02_封面与联系表", "mime": "image/jpeg"})
    for name, mime in (("rea-reference-complete.zip", "application/zip"), ("report.html", "text/html"), ("VIDEO.md", "text/markdown"), ("storyboard.jpg", "image/jpeg"), ("summary.json", "application/json")):
        upload_plan.append({"path": str(DELIVERY / "analysis" / name), "folder": "03_拆片分析", "mime": mime})
    for name, mime in (("original-scores.zip", "application/zip"), ("B10-upstream-source-audio.m4a", "audio/mp4"), ("README.md", "text/markdown")):
        upload_plan.append({"path": str(DELIVERY / "audio" / name), "folder": "04_音频", "mime": mime})
    upload_plan.append({"path": str(DELIVERY / "reports/reports-and-licenses.zip"), "folder": "05_报告与许可", "mime": "application/zip"})
    for name in report_files:
        upload_plan.append({"path": str(DELIVERY / "reports" / name), "folder": "05_报告与许可", "mime": "text/markdown"})
    for name, mime in (("README.md", "text/markdown"), ("manifest.json", "application/json"), ("SHA256SUMS.txt", "text/plain")):
        upload_plan.append({"path": str(DELIVERY / name), "folder": "ROOT", "mime": mime})
    (ROOT / "deliverables/drive-upload-plan.json").write_text(json.dumps(upload_plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "films": len(results), "staging": str(DELIVERY), "uploadFilesPlanned": len(upload_plan), "bytes": sum(p.stat().st_size for p in DELIVERY.rglob('*') if p.is_file())}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
