#!/usr/bin/env bash
# new-deck.sh — scaffold a new HTML deck directory.
# Usage: bash new-deck.sh <target-directory>
# Copies the deck-stage.js runtime and the skeleton starting point.
set -euo pipefail

SKILL_SCRIPTS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:?Usage: bash new-deck.sh <target-directory>}"

mkdir -p "$TARGET"
cp "$SKILL_SCRIPTS_DIR/deck-stage.js" "$TARGET/deck-stage.js"

if [ -e "$TARGET/deck.html" ]; then
  echo "note: $TARGET/deck.html already exists — skeleton not copied" >&2
else
  cp "$SKILL_SCRIPTS_DIR/skeleton.html" "$TARGET/deck.html"
fi

echo "Scaffolded $TARGET/"
echo "  · deck-stage.js   (runtime — do not edit)"
echo "  · deck.html       (skeleton — rename and restyle per SKILL.md)"
