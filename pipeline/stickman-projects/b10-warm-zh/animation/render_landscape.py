"""Render the external B10 Chinese localization at 1280x720 / 24fps.

Adapted only in the external project from upstream landscape-warm-v1. The original
960-frame / 60fps timing becomes 384 frames / 24fps over the same 16 seconds.
"""
import argparse
import os
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw
from landscape import frame

p = argparse.ArgumentParser()
p.add_argument('--output', type=Path, required=True)
p.add_argument('--width', type=int, default=1280)
p.add_argument('--fps', type=int, default=24)
p.add_argument('--duration', type=float, default=16.0)
p.add_argument('--contact', action='store_true')
p.add_argument('--frame', type=float)
a = p.parse_args()
a.output.parent.mkdir(parents=True, exist_ok=True)

if a.frame is not None:
    frame(a.frame, a.width).save(a.output)
    raise SystemExit()
if a.contact:
    ts = [.3, 1.8, 4.5, 6.2, 8.9, 10.3, 11.4, 12.3, 15.6]
    sheet = Image.new('RGB', (1440, 870), '#222731')
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(ts):
        x = i % 3 * 480
        y = i // 3 * 290
        sheet.paste(frame(t, 960).resize((480, 270), Image.Resampling.LANCZOS), (x, y + 20))
        d.text((x + 8, y + 4), f'{t:.2f}s', fill='white')
    sheet.save(a.output, quality=94)
    raise SystemExit()

height = round(a.width * 9 / 16)
ffmpeg = os.environ.get('FFMPEG', 'ffmpeg')
cmd = [
    ffmpeg, '-hide_banner', '-loglevel', 'warning', '-y',
    '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{a.width}x{height}',
    '-r', str(a.fps), '-i', 'pipe:0', '-an', '-c:v', 'libx264',
    '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', str(a.output),
]
total = round(a.fps * a.duration)
start = time.time()
with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
    for i in range(total):
        proc.stdin.write(frame(i / a.fps, a.width).tobytes())
        if i % 48 == 0:
            print(f'frame {i}/{total}; elapsed {time.time() - start:.1f}s', flush=True)
    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        raise SystemExit(proc.returncode)
print(f'Finished {a.output}; elapsed {time.time() - start:.1f}s', flush=True)
