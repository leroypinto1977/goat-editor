#!/usr/bin/env bash
# Install the talking-head-reel-edit skill for Claude Code (personal skills folder).
set -euo pipefail
REPO="https://github.com/leroypinto1977/talking-head-reel-edit"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}/talking-head-reel-edit"
TMP="$(mktemp -d -t reelskill)"
trap 'rm -rf -- "${TMP:?}"' EXIT
git clone --depth 1 "$REPO" "$TMP/repo" >/dev/null 2>&1
mkdir -p "$DEST"
# keeps any fonts you already added to assets/fonts
rsync -a --exclude "assets/fonts/*.otf" --exclude "assets/fonts/*.ttf" \
  "$TMP/repo/skills/talking-head-reel-edit/" "$DEST/"
echo "Installed to $DEST"
echo "Optional: put your font files in $DEST/assets/fonts (see the README there)."
echo "Needs: ffmpeg, Node 22+, Python 3, and the HyperFrames plugin for Claude Code."
