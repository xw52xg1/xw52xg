#!/usr/bin/env bash
# 一键重跑：分析 → 对齐 → BGM → 渲染(3片×2比例) → 质检
set -euo pipefail
cd "$(dirname "$0")"

WORKERS=${WORKERS:-$(( $(nproc) > 2 ? $(nproc) - 1 : 2 ))}

for f in A B C; do
  echo "== ① 音频分析 $f"
  python3 tools/audio_analysis.py "audio/narration_$f.mp3" --fps 30 -o "audio/env_$f.json"
  echo "== ② 字幕对齐 $f"
  python3 tools/align.py "scripts/narr_$f.json" -o "audio/timeline_$f.json"
done

for f in A B C; do
  case $f in
    A) d=34 ;; B) d=57 ;; C) d=36 ;;
  esac
  echo "== ③ BGM $f"
  python3 tools/make_music.py --duration $d -o "audio/music_$f.wav"
done

for f in A B C; do
  echo "== ④ 渲染 $f 16:9"
  python3 tools/renderer.py --film $f --out out/ --workers "$WORKERS"
  echo "== ④ 渲染 $f 9:16"
  python3 tools/renderer.py --film $f --out out/ --workers "$WORKERS" --portrait
done

for f in A B C; do
  for r in 16x9 9x16; do
    echo "== ⑤ 质检 $f $r"
    python3 tools/verify.py --film $f --video "out/film${f}_${r}.mp4" \
      --report "out/qa_film${f}_${r}.json" --skip-safe-area
  done
done

echo "全部完成 → out/"
