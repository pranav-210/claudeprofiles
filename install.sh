#!/usr/bin/env bash
# Install Claude Profiles (including Multi-Persona QA) for Claude Code and Cursor
# Usage: ./install.sh [project|global|all] [--skip-mcp] [--force-mcp] [--dry-run] [--validate]

set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
SCOPE="all"
SKIP_MCP=0
FORCE_MCP=0
DRY_RUN=0
VALIDATE=0

# Parse args positionally-agnostic: the first non-flag token is the scope; flags may
# appear in any order. Unknown flags are rejected.
for arg in "$@"; do
  case "$arg" in
    project|global|all) SCOPE="$arg" ;;
    --skip-mcp) SKIP_MCP=1 ;;
    --force-mcp) FORCE_MCP=1 ;;
    --dry-run) DRY_RUN=1 ;;
    --validate) VALIDATE=1 ;;
    -h|--help)
      echo "Usage: $0 [project|global|all] [--skip-mcp] [--force-mcp] [--dry-run] [--validate]"
      exit 0
      ;;
    *)
      echo "ERROR: unknown argument '$arg'" >&2
      echo "Usage: $0 [project|global|all] [--skip-mcp] [--force-mcp] [--dry-run] [--validate]" >&2
      exit 1
      ;;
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

PYTHON=""
require_python() {
  if [[ -z "$PYTHON" ]]; then
    PYTHON="$(find_python)" || {
      echo "ERROR: Python not found — required for $1." >&2
      exit 1
    }
  fi
}

install_profiles() {
  local profile_scope="$1"
  local deploy_script="$SRC/scripts/deploy_profiles.py"
  if [[ ! -f "$deploy_script" ]]; then
    echo "ERROR: Profile deploy script not found: $deploy_script" >&2
    exit 1
  fi
  require_python "profile deployment"
  local args=("$deploy_script" --repo-root "$SRC" --scope "$profile_scope")
  [[ "$DRY_RUN" -eq 1 ]] && args+=(--dry-run)
  "$PYTHON" "${args[@]}"
}

install_mcp() {
  local mcp_scope="$1"
  local merge_script="$SRC/scripts/merge_mcp.py"
  if [[ ! -f "$merge_script" ]]; then
    echo "WARNING: MCP merge script not found: $merge_script" >&2
    return 0
  fi
  require_python "MCP configuration"
  local args=("$merge_script" --repo-root "$SRC" --scope "$mcp_scope")
  [[ "$FORCE_MCP" -eq 1 ]] && args+=(--force)
  [[ "$DRY_RUN" -eq 1 ]] && args+=(--dry-run)
  "$PYTHON" "${args[@]}"
}

if [[ "$VALIDATE" -eq 1 ]]; then
  require_python "profile validation"
  "$PYTHON" "$SRC/scripts/deploy_profiles.py" --repo-root "$SRC" --validate
  echo "Validation complete."
  exit 0
fi

install_profiles "$SCOPE"

if [[ "$SKIP_MCP" -eq 0 ]]; then
  install_mcp "$SCOPE"
fi

if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "Dry run complete — no files were written."
else
  echo "Done. Restart Claude Code / Cursor chat sessions to pick up changes."
fi
