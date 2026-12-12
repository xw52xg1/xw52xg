"""媒体工具：把 imageio-ffmpeg 的静态二进制暴露给整个流水线。"""
from __future__ import annotations

import os
import shutil
import subprocess


def ffmpeg_bin() -> str:
    env = os.environ.get("FFMPEG_BIN")
    if env and os.path.exists(env):
        return env
    cand = shutil.which("ffmpeg")
    if cand:
        return cand
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def encode_frames(pattern: str, out: str, fps: int, audio: str | None = None,
                  crf: int = 20, extra: list[str] | None = None) -> None:
    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error", "-framerate", str(fps),
           "-i", pattern]
    if audio:
        cmd += ["-i", audio]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    if extra:
        cmd += extra
    cmd += [out]
    res = run(cmd)
    if res.returncode != 0:
        raise RuntimeError(res.stderr[-4000:])
