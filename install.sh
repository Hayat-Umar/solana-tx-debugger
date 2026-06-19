#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:-${CLAUDE_HOME:-$HOME/.claude}}"

SKILL_DEST="$TARGET/skills/solana-tx-debugger"
mkdir -p "$SKILL_DEST"
cp -R "$ROOT/skill/." "$SKILL_DEST/"

if [ -d "$ROOT/commands" ]; then
  mkdir -p "$TARGET/commands/solana-tx-debugger"
  cp "$ROOT"/commands/*.md "$TARGET/commands/solana-tx-debugger/"
fi

if [ -d "$ROOT/agents" ]; then
  mkdir -p "$TARGET/agents"
  cp "$ROOT"/agents/*.md "$TARGET/agents/"
fi

if [ -d "$ROOT/rules" ]; then
  mkdir -p "$TARGET/rules/solana-tx-debugger"
  cp "$ROOT"/rules/*.md "$TARGET/rules/solana-tx-debugger/"
fi

echo "Installed solana-tx-debugger into $TARGET"

