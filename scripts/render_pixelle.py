#!/usr/bin/env python3
"""Run Pixelle-Video's real HTMLFrameGenerator + VideoService without network APIs."""
from __future__ import annotations

import asyncio
import hashlib
import json
import math
import os
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pixelle_video.services.frame_html import HTMLFrameGenerator
from pixelle_video.services.video import VideoService

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = json.loads((ROOT / ".tools/runtime.json").read_text())
WORK = ROOT / "pipeline/.cache/pixelle/standalone"
PROJECT = ROOT / "pipeline/pixelle-projects/standalone"
OUT = ROOT / "pipeline/out/05_pixelle-video_html-pipeline.mp4"
TEMPLATE = ROOT / "third_party/Pixelle-Video/templates/1920x1080/image_wide_darktech.html"
FONT = ROOT / ".tools/fonts/NotoSansCJKsc-Regular.otf"
MONO = ROOT / "pipeline/public/fonts/JetBrainsMono-Regular.ttf"

SCENES = [
    {"title": "先拆，再做。", "text": "rea-video 把参考片<br/>拆成 3 个可复核镜头", "badge": "01 / EVIDENCE", "accent": "#aa8cff"},
    {"title": "文案进模板。", "text": "固定中文内容<br/>无需 LLM 也能离线排版", "badge": "02 / TEMPLATE", "accent": "#78f6c2"},
    {"title": "页面变分镜。", "text": "Playwright 逐镜截图<br/>统一尺寸、节奏与字幕", "badge": "03 / FRAMES", "accent": "#6c8cff"},
    {"title": "四镜汇成片。", "text": "VideoService 拼接混音<br/>交付 10 秒 H.264 / AAC", "badge": "04 / ASSEMBLY", "accent": "#ffd166"},
]


def fnt(size: int, mono: bool = False):
    return ImageFont.truetype(str(MONO if mono else FONT), size)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def base_visual(index: int, badge: str, accent: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (1024, 1024), "#0a1324")
    d = ImageDraw.Draw(im)
    for x in range(0, 1024, 64):
        d.line((x, 0, x, 1024), fill="#14243d", width=1)
    for y in range(0, 1024, 64):
        d.line((0, y, 1024, y), fill="#14243d", width=1)
    d.rounded_rectangle((48, 86, 976, 938), radius=42, fill="#0e192c", outline="#28446b", width=3)
    d.rounded_rectangle((82, 120, 360, 170), radius=24, fill="#172842", outline=accent, width=2)
    d.text((105, 131), badge, font=fnt(23, True), fill=accent)
    d.text((790, 128), "PIXELLE / 05", font=fnt(21, True), fill="#91a6c4")
    d.rectangle((82, 868, 942, 874), fill="#223753")
    d.rectangle((82, 868, 82 + round(860 * (index + 1) / 4), 874), fill=accent)
    d.text((84, 892), f"SCENE {index + 1:02d} / 04   ·   2.50 SECONDS", font=fnt(22, True), fill="#8fa3c0")
    return im, d


def visual_0(path: Path, scene: dict):
    im, d = base_visual(0, scene["badge"], scene["accent"])
    data = json.loads((ROOT / "pipeline/public/analysis/summary.json").read_text())
    d.text((82, 215), "REFERENCE → STRUCTURED SHOTS", font=fnt(25, True), fill="#b8c6dc")
    d.text((80, 265), str(data["shotCount"]), font=fnt(150, True), fill=scene["accent"])
    d.text((300, 326), f"REVIEWED SHOTS · {round(data['overallConfidence'] * 100)}%", font=fnt(28, True), fill="#ffffff")
    colors = ["#78f6c2", "#6c8cff", "#ff715b"]
    for i, shot in enumerate(data["shots"]):
        x = 82 + i * 292
        d.rounded_rectangle((x, 470, x + 272, 755), radius=22, fill="#15243a", outline=colors[i], width=3)
        d.rectangle((x + 20, 494, x + 252, 514), fill=colors[i])
        d.text((x + 20, 540), shot["id"], font=fnt(38, True), fill="#ffffff")
        d.text((x + 20, 600), f"{shot['start']:.2f}—{shot['end']:.2f}s", font=fnt(25, True), fill="#b8c8df")
        d.text((x + 20, 652), "CODE RENDER", font=fnt(22, True), fill=colors[i])
        d.text((x + 20, 700), f"{round(shot['confidence'] * 100)}% ✓", font=fnt(28, True), fill="#ffffff")
    d.text((84, 798), "真实输出：VIDEO.md · breakdown.json · report.html", font=fnt(28), fill="#dbe5f4")
    im.save(path)


def visual_1(path: Path, scene: dict):
    im, d = base_visual(1, scene["badge"], scene["accent"])
    d.text((82, 218), "FIXED COPY · ZERO LLM CALLS", font=fnt(27, True), fill="#b8c6dc")
    d.rounded_rectangle((82, 282, 942, 686), radius=24, fill="#08101e", outline="#34556d", width=3)
    for i, c in enumerate(["#ff715b", "#ffd166", "#78f6c2"]):
        d.ellipse((112 + i * 34, 310, 128 + i * 34, 326), fill=c)
    d.text((720, 306), "wide_darktech.html", font=fnt(21, True), fill="#7f95b4")
    lines = [("<main>", "#6c8cff"), ('  <h1>{{title}}</h1>', "#f4f7fb"), ('  <p>{{text}}</p>', "#f4f7fb"), ('  <img src="{{image}}"/>', scene["accent"]), ("</main>", "#6c8cff")]
    for i, (line, color) in enumerate(lines):
        d.text((122, 366 + i * 57), line, font=fnt(32, True), fill=color)
    for i, label in enumerate(["TITLE", "TEXT", "IMAGE"]):
        x = 84 + i * 294
        d.rounded_rectangle((x, 728, x + 268, 818), radius=18, fill="#15243a", outline=scene["accent"], width=2)
        d.text((x + 24, 752), f"{i + 1:02d}  {label}  ✓", font=fnt(27, True), fill=scene["accent"])
    im.save(path)


def visual_2(path: Path, scene: dict):
    im, d = base_visual(2, scene["badge"], scene["accent"])
    d.text((82, 214), "HTMLFrameGenerator.generate_frame()", font=fnt(27, True), fill=scene["accent"])
    for i in range(4):
        x = 82 + (i % 2) * 440
        y = 282 + (i // 2) * 268
        d.rounded_rectangle((x, y, x + 418, y + 240), radius=22, fill="#14243c", outline="#365c91", width=3)
        d.rectangle((x + 20, y + 24, x + 398, y + 166), fill=["#3e2c64", "#1e5149", "#284b8a", "#695525"][i])
        d.text((x + 38, y + 60), ["拆解证据", "模板参数", "本地截图", "混音交付"][i], font=fnt(38), fill="#ffffff")
        d.text((x + 22, y + 184), f"frame_{i}.png   1920×1080", font=fnt(23, True), fill="#b7c7dd")
    d.text((84, 830), "Chromium 截图 → 4 张全高清分镜帧", font=fnt(29), fill="#e3ebf7")
    im.save(path)


def visual_3(path: Path, scene: dict):
    im, d = base_visual(3, scene["badge"], scene["accent"])
    d.text((82, 212), "VideoService · CONCAT + BGM", font=fnt(27, True), fill=scene["accent"])
    d.text((80, 270), "10.0s", font=fnt(132, True), fill="#ffffff")
    d.text((535, 346), "MP4  ✓", font=fnt(42, True), fill=scene["accent"])
    tracks = [("VIDEO", 4, "#6c8cff"), ("SCENE AUDIO", 4, "#3b5271"), ("ORIGINAL BGM", 1, scene["accent"])]
    for row, (label, count, color) in enumerate(tracks):
        y = 476 + row * 112
        d.text((84, y + 18), label, font=fnt(23, True), fill="#a8bad3")
        for j in range(count):
            w = 620 // count
            x = 310 + j * w
            d.rounded_rectangle((x + 3, y, x + w - 5, y + 70), radius=12, fill=color)
    d.rounded_rectangle((82, 820, 942, 852), radius=14, fill="#1a2d47")
    d.text((105, 814), "1280×720   ·   24 FPS   ·   H.264 / AAC", font=fnt(25, True), fill="#ffffff")
    im.save(path)


class LocalChromiumGenerator(HTMLFrameGenerator):
    """Upstream generator with only the sandbox's verified Chromium path injected."""

    @classmethod
    async def _ensure_browser(cls):
        current_loop = asyncio.get_running_loop()
        if cls._browser is not None and cls._browser_loop is current_loop and cls._browser.is_connected():
            return cls._browser
        from playwright.async_api import async_playwright
        cls._playwright = await async_playwright().start()
        cls._browser = await cls._playwright.chromium.launch(
            executable_path=RUNTIME["chromium"],
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--disable-extensions"],
        )
        cls._browser_loop = current_loop
        return cls._browser


async def main():
    for sub in ("assets", "frames", "audio", "segments"):
        (WORK / sub).mkdir(parents=True, exist_ok=True)
    PROJECT.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    builders = [visual_0, visual_1, visual_2, visual_3]
    visuals = []
    for i, (scene, builder) in enumerate(zip(SCENES, builders)):
        path = WORK / f"assets/visual_{i}.png"
        builder(path, scene)
        visuals.append(path)

    generator = LocalChromiumGenerator(str(TEMPLATE))
    frames = []
    try:
        for i, (scene, visual) in enumerate(zip(SCENES, visuals)):
            frame = await generator.generate_frame(
                title=scene["title"], text=scene["text"], image=str(visual),
                output_path=str(WORK / f"frames/frame_{i}.png"),
            )
            frames.append(frame)
    finally:
        await generator.close_browser()

    service = VideoService()
    segments = []
    for i, frame in enumerate(frames):
        silence = WORK / f"audio/silence_{i}.wav"
        with wave.open(str(silence), "wb") as wav:
            wav.setnchannels(2)
            wav.setsampwidth(2)
            wav.setframerate(48000)
            wav.writeframes(b"\0\0\0\0" * (48000 * 5 // 2))
        segment = str(WORK / f"segments/scene_{i}.mp4")
        service.create_video_from_image(frame, str(silence), segment, fps=24)
        segments.append(segment)

    assembled = WORK / "pixelle-upstream-1920x1080.mp4"
    service.concat_videos(
        segments, str(assembled), method="demuxer",
        bgm_path=str(ROOT / "pipeline/public/audio/pixelle.wav"), bgm_volume=0.82, bgm_mode="once",
    )
    subprocess.run([
        os.environ.get("FFMPEG", "ffmpeg"), "-v", "error", "-y", "-i", str(assembled),
        "-vf", "setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=0.2,scale=1280:720:flags=lanczos,fps=24",
        # Upstream amix equally weights the silent picture track and BGM (-6 dB).
        # Restore that known 2:1 attenuation after add_bgm already applied bgm_volume=0.82.
        "-af", "asetpts=PTS-STARTPTS,volume=2.0", "-frames:v", "240", "-t", "10",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT),
    ], check=True)

    sheet = Image.new("RGB", (1280, 720), "#08101e")
    for i, frame in enumerate(frames):
        tile = Image.open(frame).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
        sheet.paste(tile, ((i % 2) * 640, (i // 2) * 360))
    sheet_path = OUT.with_name("05_pixelle-video_contact-sheet.jpg")
    sheet.save(sheet_path, quality=93)
    manifest = {
        "schema": "pixelle-local-run/1",
        "upstream": "ATH-MaaS/Pixelle-Video@848b054e",
        "template": str(TEMPLATE.relative_to(ROOT)),
        "templateSha256": sha(TEMPLATE),
        "actualCalls": [
            "HTMLFrameGenerator.generate_frame × 4 (local Chromium executable injected)",
            "VideoService.create_video_from_image × 4 (fps=24)",
            "VideoService.concat_videos(method=demuxer, bgm_path=original score, bgm_volume=0.82, bgm_mode=once)",
            "FFmpeg delivery normalization: zero PTS, 1280x720/24fps, volume=2.0 to compensate upstream equal-weight amix with silent picture audio",
        ],
        "externalApiCalls": 0,
        "llmUsed": False,
        "upstreamFrameSize": [1920, 1080],
        "deliveryFrameSize": [1280, 720],
        "scenes": SCENES,
        "output": str(OUT.relative_to(ROOT)),
        "outputSha256": sha(OUT),
        "contactSheet": str(sheet_path.relative_to(ROOT)),
    }
    (PROJECT / "run-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "pipeline/public/clips/pixelle.mp4").write_bytes(OUT.read_bytes())
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
