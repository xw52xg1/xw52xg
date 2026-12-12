#!/usr/bin/env bash
# Fetch pinned Noto CJK fonts from the official Git repository and verify Git blob IDs.
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FONT_DIR="$ROOT_DIR/.tools/fonts"
mkdir -p "$FONT_DIR"

fetch_blob() {
  local name="$1" blob="$2" tmp
  tmp="$FONT_DIR/.$name.tmp"
  if [[ -f "$FONT_DIR/$name" ]] && [[ "$(git hash-object "$FONT_DIR/$name")" == "$blob" ]]; then
    echo "verified cached $name ($blob)"
  else
    gh api "repos/notofonts/noto-cjk/git/blobs/$blob" --jq '.content' | tr -d '\n' | base64 -d > "$tmp"
    [[ "$(git hash-object "$tmp")" == "$blob" ]] || { echo "Blob checksum mismatch for $name" >&2; exit 1; }
    mv "$tmp" "$FONT_DIR/$name"
    echo "installed $name ($blob)"
  fi
}

fetch_blob NotoSansCJKsc-Regular.otf dc15562470b4f842321894787a0d066879ccff8b
fetch_blob NotoSansCJKsc-Bold.otf ff4c0450e8a5bf0290fbb6013a72dc61a10e8e56

# rea-video's Pillow storyboard checks this standard Linux path first. Browser/Pillow
# adapters also work without this link, but installing it prevents CJK boxes in rea sheets.
if command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
  sudo mkdir -p /usr/share/fonts/opentype/noto
  sudo ln -sfn "$FONT_DIR/NotoSansCJKsc-Regular.otf" /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
  echo "registered rea-video storyboard font"
else
  echo "note: no passwordless sudo; install NotoSansCJKsc-Regular.otf system-wide for rea-video storyboards" >&2
fi
