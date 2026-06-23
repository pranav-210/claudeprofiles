#!/usr/bin/env bash
# Install Claude Profiles (including Multi-Persona QA) for Claude Code and Cursor
# Usage: ./install.sh [project|global|all]

set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
SCOPE="${1:-all}"

PROFILES=(pm tpm ba architect techlead ux ui engineer specialized-engineer debugger qa qa-classic sdet)

install_claude() {
  local commands_dir="$1"
  local qa_dir="$2"
  mkdir -p "$commands_dir"
  for p in "${PROFILES[@]}"; do
    cp -f "$SRC/$p.md" "$commands_dir/$p.md"
  done
  rm -rf "$qa_dir"
  cp -r "$SRC/qa" "$qa_dir"
  echo "Claude: $commands_dir + $qa_dir"
}

install_cursor() {
  local skills_dir="$1"
  mkdir -p "$skills_dir/qa/personas" "$skills_dir/qa-classic"
  cp -f "$SRC/cursor/qa/SKILL.md" "$skills_dir/qa/SKILL.md"
  cp -f "$SRC/cursor/qa-classic/SKILL.md" "$skills_dir/qa-classic/SKILL.md"
  cp -f "$SRC/qa/personas/"* "$skills_dir/qa/personas/"
  echo "Cursor: $skills_dir (qa + qa-classic skills)"
}

case "$SCOPE" in
  global)
    install_claude "$HOME/.claude/commands" "$HOME/.claude/qa"
    install_cursor "$HOME/.cursor/skills"
    ;;
  project)
    install_claude "$SRC/.claude/commands" "$SRC/.claude/qa"
    install_cursor "$SRC/.cursor/skills"
    ;;
  all)
    install_claude "$HOME/.claude/commands" "$HOME/.claude/qa"
    install_cursor "$HOME/.cursor/skills"
    install_claude "$SRC/.claude/commands" "$SRC/.claude/qa"
    install_cursor "$SRC/.cursor/skills"
    ;;
  *)
    echo "Usage: $0 [project|global|all]" >&2
    exit 1
    ;;
esac

echo "Done. Restart Claude Code / Cursor chat sessions to pick up changes."
