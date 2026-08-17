#!/usr/bin/env bash
# Install Claude Profiles (including Multi-Persona QA) for Claude Code and Cursor
# Usage: ./install.sh [project|global|all] [--skip-mcp] [--force-mcp]

set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
SCOPE="${1:-all}"
SKIP_MCP=0
FORCE_MCP=0

for arg in "$@"; do
  case "$arg" in
    --skip-mcp) SKIP_MCP=1 ;;
    --force-mcp) FORCE_MCP=1 ;;
  esac
done

find_python() {
  for candidate in python3 python py; do
    if command -v "$candidate" >/dev/null 2>&1; then
      echo "$candidate"
      return 0
    fi
  done
  return 1
}

install_profiles() {
  local profile_scope="$1"
  local deploy_script="$SRC/scripts/deploy_profiles.py"
  if [[ ! -f "$deploy_script" ]]; then
    echo "ERROR: Profile deploy script not found: $deploy_script" >&2
    exit 1
  fi

  local python=""
  python="$(find_python)" || {
    echo "ERROR: Python not found — required for profile deployment." >&2
    exit 1
  }

  "$python" "$deploy_script" --repo-root "$SRC" --scope "$profile_scope"
}

install_mcp() {
  local mcp_scope="$1"
  local merge_script="$SRC/scripts/merge_mcp.py"
  if [[ ! -f "$merge_script" ]]; then
    echo "WARNING: MCP merge script not found: $merge_script" >&2
    return 0
  fi

  local python=""
  python="$(find_python)" || {
    echo "WARNING: Python not found — skipping MCP auto-configuration." >&2
    return 0
  }

  local args=(--repo-root "$SRC" --scope "$mcp_scope")
  if [[ "$FORCE_MCP" -eq 1 ]]; then
    args+=(--force)
  fi
  "$python" "$merge_script" "${args[@]}"
}

profile_scope="all"
case "$SCOPE" in
  global) profile_scope="global" ;;
  project) profile_scope="project" ;;
  all) profile_scope="all" ;;
  *)
    echo "Usage: $0 [project|global|all] [--skip-mcp] [--force-mcp]" >&2
    exit 1
    ;;
esac

install_profiles "$profile_scope"

if [[ "$SKIP_MCP" -eq 0 ]]; then
  install_mcp "$profile_scope"
fi

echo "Done. Restart Claude Code / Cursor chat sessions to pick up changes."
