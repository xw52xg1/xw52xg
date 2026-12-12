#!/usr/bin/env bash
# Fetch Noto Serif SC (SIL OFL) through the GitHub API for local CJK typesetting.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT/assets/fonts/NotoSerifSC-Variable.ttf"
if [[ -s "$OUT" ]]; then
  echo "Font already present: $OUT"
  exit 0
fi
mkdir -p "$(dirname "$OUT")"
META="$(gh api 'repos/google/fonts/contents/ofl/notoserifsc/NotoSerifSC%5Bwght%5D.ttf')"
SHA="$(printf '%s' "$META" | python -c 'import json,sys; print(json.load(sys.stdin)["sha"])')"
gh api "repos/google/fonts/git/blobs/$SHA" -H 'Accept: application/vnd.github.raw+json' > "$OUT"
echo "Saved $OUT"
