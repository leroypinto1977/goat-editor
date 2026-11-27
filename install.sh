#!/usr/bin/env bash
# Install the GOAT editor skill (/goat-editor) for Claude Code (personal skills folder).
set -euo pipefail
REPO="https://github.com/leroypinto1977/goat-editor"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}/goat-editor"
TMP="$(mktemp -d -t reelskill)"
trap 'rm -rf -- "${TMP:?}"' EXIT
git clone --depth 1 "$REPO" "$TMP/repo" >/dev/null 2>&1
mkdir -p "$DEST"
# keeps any fonts you already added to assets/fonts
rsync -a --exclude "assets/fonts/*.otf" --exclude "assets/fonts/*.ttf" \
  "$TMP/repo/skills/goat-editor/" "$DEST/"
echo "Installed to $DEST"
echo "Restart Claude Code, then type /goat-editor to start."
echo "Optional: put your font files in $DEST/assets/fonts (see the README there)."
echo "Needs: ffmpeg, Node 22+, Python 3, and the HyperFrames plugin for Claude Code."
