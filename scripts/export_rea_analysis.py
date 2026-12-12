#!/usr/bin/env python3
"""Export only reviewed rea-video outputs for Remotion and the persistent delivery folder."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "pipeline/.cache/rea/reference"
PUBLIC = ROOT / "pipeline/public/analysis"
DOCS = ROOT / "docs/analysis/rea-reference"
DELIVERY = ROOT / "deliverables/2026-12-12/analysis/rea-reference"

breakdown = json.loads((SOURCE / "breakdown.json").read_text(encoding="utf-8"))
review = breakdown.get("analysis", {}).get("review", {})
if review.get("shots") != len(breakdown["shots"]) or review.get("shots") != 3:
    raise RuntimeError(f"Refusing to export an incomplete visual review: {review}")
if any(not s.get("review", {}).get("description") for s in breakdown["shots"]):
    raise RuntimeError("Every shot must contain the agent's actual visual description")

clip_sha256 = hashlib.sha256((ROOT / "pipeline/public/clips/remotion.mp4").read_bytes()).hexdigest()
analyzed_sha256 = breakdown.get("source", {}).get("sha256_head")
if analyzed_sha256 and analyzed_sha256 != clip_sha256:
    raise RuntimeError(f"Refusing stale analysis: rea analyzed {analyzed_sha256}, current clip is {clip_sha256}")

short_descriptions = {
    "shot_001": "深色轨道、实时帧计数与中文标题入场",
    "shot_002": "React 代码卡与四条时间线同步推进",
    "shot_003": "六张变量卡片依次弹入，演示批量输出",
}
summary = {
    "schema": "six-repo-analysis-summary/1",
    "source": "remotion.mp4",
    "sourceSha256": clip_sha256,
    "duration": breakdown["source"]["duration"],
    "shotCount": len(breakdown["shots"]),
    "fps": breakdown["source"]["fps"],
    "width": breakdown["source"]["width"],
    "height": breakdown["source"]["height"],
    "overallConfidence": breakdown["summary"]["confidence"],
    "vlm": "off · tools-only",
    "review": f"{review['by']} · {review['shots']}/{review['of']} shots",
    "storyboard": "analysis/storyboard.jpg",
    "shots": [
        {
            "id": s["id"].replace("shot_", "S"),
            "upstreamId": s["id"],
            "start": s["start"],
            "end": s["end"],
            "label": s["base"]["label"],
            "labelZh": s["base"]["label_zh"],
            "confidence": s["base"]["confidence"],
            "thumbnail": f"analysis/{s['id']}.jpg",
            "description": short_descriptions[s["id"]],
            "narrativeRole": s["narrative"]["role"],
            "evidence": s["review"]["evidence"],
        }
        for s in breakdown["shots"]
    ],
    "knownSourceCorrections": [
        "BGM 是本项目用 NumPy 确定性合成的原创音轨，不是现成曲库音乐；上游报告中的来源仅为其概率推断。",
        "本次禁用外部 VLM、OCR 与 ASR；三个镜头均由 Agent 查看故事板、逐镜联系表后复核。",
    ],
}

for directory in (PUBLIC, DOCS, DELIVERY):
    if directory.exists():
        shutil.rmtree(directory)
    directory.mkdir(parents=True)
shutil.copytree(SOURCE, DELIVERY, dirs_exist_ok=True)

(PUBLIC / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
shutil.copy2(SOURCE / "storyboard.jpg", PUBLIC / "storyboard.jpg")
for shot in breakdown["shots"]:
    shutil.copy2(SOURCE / shot["assets"]["sheet"], PUBLIC / f"{shot['id']}.jpg")

# Git-persistent evidence: structured data, human/agent documents and visual sheets.
for name in ("VIDEO.md", "breakdown.json", "report.html", "report.md", "storyboard.jpg", "audio.png", "review_answers.json", "review_tasks.json"):
    if (SOURCE / name).exists():
        shutil.copy2(SOURCE / name, DOCS / name)
for name in ("video", "shots"):
    if (SOURCE / name).exists():
        shutil.copytree(SOURCE / name, DOCS / name, dirs_exist_ok=True)
(DOCS / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"exported": str(PUBLIC), "delivery": str(DELIVERY), "shots": len(summary["shots"]), "confidence": summary["overallConfidence"]}, ensure_ascii=False))
