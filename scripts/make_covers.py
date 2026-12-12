#!/usr/bin/env python3
"""Extract deterministic 1280x720 JPEG covers from the actual delivered clips."""
from pathlib import Path
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CLIPS = ROOT / "pipeline/public/clips"
COVERS = ROOT / "pipeline/public/covers"
COVERS.mkdir(parents=True, exist_ok=True)
ITEMS = {
    "craft": 9.375,
    "rea": 4.8,
    "remotion": 4.4,
    "hyperframes": 4.2,
    "pixelle": 0.5,
    "stickman": 15.0,
}
ffmpeg = os.environ.get("FFMPEG", "ffmpeg")
for name, seconds in ITEMS.items():
    subprocess.run([
        ffmpeg, "-v", "error", "-y", "-ss", str(seconds), "-i", str(CLIPS / f"{name}.mp4"),
        "-frames:v", "1", "-q:v", "2", str(COVERS / f"{name}.jpg"),
    ], check=True)
combined_still = ROOT / "pipeline/out/combined-cover.png"
if combined_still.exists():
    subprocess.run([
        ffmpeg, "-v", "error", "-y", "-i", str(combined_still),
        "-frames:v", "1", "-q:v", "2", str(COVERS / "combined.jpg"),
    ], check=True)
print(f"Wrote {len(ITEMS) + int(combined_still.exists())} covers to {COVERS}")
