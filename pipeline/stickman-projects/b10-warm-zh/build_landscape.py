"""Build the external B10 16:9 Chinese localization with the documented source AAC."""
from pathlib import Path
import argparse
import os
import subprocess
import sys

root = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument('--output', type=Path, default=root / 'output/stickman-b10-zh.mp4')
a = p.parse_args()
a.output.parent.mkdir(parents=True, exist_ok=True)
picture = root / 'output/landscape-picture-720p24.mp4'
subprocess.run([
    sys.executable, str(root / 'animation/render_landscape.py'),
    '--width', '1280', '--fps', '24', '--duration', '16', '--output', str(picture),
], check=True)
subprocess.run([
    os.environ.get('FFMPEG', 'ffmpeg'), '-v', 'error', '-y',
    '-i', str(picture), '-i', str(root / 'audio.m4a'),
    '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
    '-t', '16', '-movflags', '+faststart', str(a.output),
], check=True)
print(a.output)
