#!/usr/bin/env bash
# Install Knowledge Atlas + Concept Orbit 3D into an Agent Skills directory.
# Usage: ./install.sh [target_dir]
#   ./install.sh                    -> ~/.workbuddy/skills  (WorkBuddy)
#   ./install.sh ~/.claude/skills   -> Claude Code / other SKILL.md-compatible agents
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)/skills"
DEST="${1:-$HOME/.workbuddy/skills}"
SKILLS=(knowledge-atlas concept-orbit-3d)

mkdir -p "$DEST"
for s in "${SKILLS[@]}"; do
  if [ ! -f "$SRC/$s/SKILL.md" ]; then
    echo "skip $s: $SRC/$s/SKILL.md not found" >&2
    continue
  fi
  rm -rf "$DEST/$s"
  cp -R "$SRC/$s" "$DEST/$s"
  echo "installed $s -> $DEST/$s"
done
echo "done. Start a new conversation so the skills get indexed."
