#!/usr/bin/env python3
"""Merge claudeprofiles MCP manifest into IDE host config files (idempotent).

Adds only claudeprofiles-managed servers. User-created servers with the same name are
never overwritten (even with --force, which only refreshes managed entries). Writes are
atomic with a one-time .bak backup. Supports --dry-run.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any


MANAGED_PREFIX = "claudeprofiles:"


class MergeError(Exception):
    """User-facing config error (printed without a traceback)."""


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        with path.open(encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise MergeError(
            f"{path} is not valid JSON ({exc}). If it contains comments (JSONC), "
            "remove them or configure this server manually; skipping to avoid corrupting it."
        ) from exc
    return data if isinstance(data, dict) else {}


def save_json(path: Path, data: dict[str, Any]) -> None:
    """Write atomically (temp + replace) and keep a one-time .bak of the original."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        backup = path.with_suffix(path.suffix + ".bak")
        if not backup.exists():
            backup.write_bytes(path.read_bytes())
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
    tmp.replace(path)


def expand_path(raw: str, repo_root: Path) -> Path:
    if raw.startswith("~/"):
        return Path.home() / raw[2:]
    if raw.startswith("./"):
        return repo_root / raw[2:]
    if raw.startswith("."):
        return repo_root / raw
    return Path(raw).expanduser()


def resolve_server_config(server: dict[str, Any]) -> dict[str, Any]:
    platform_key = "windows" if platform.system() == "Windows" else "default"
    platform_cfg = server.get("platforms", {}).get(platform_key) or server.get(
        "platforms", {}
    ).get("default", {})
    if not platform_cfg:
        raise MergeError(f"Server {server!r} has no platform config")

    resolved: dict[str, Any] = {
        "command": platform_cfg["command"],
        "args": deepcopy(platform_cfg.get("args", [])),
    }
    if server.get("description"):
        resolved["description"] = server["description"]
    if server.get("env"):
        resolved["env"] = deepcopy(server["env"])
    return resolved


def is_managed_entry(entry: dict[str, Any]) -> bool:
    description = entry.get("description", "")
    return isinstance(description, str) and description.startswith(MANAGED_PREFIX)


def configs_equal(existing: dict[str, Any], desired: dict[str, Any]) -> bool:
    for key in ("command", "args", "env", "description"):
        if existing.get(key) != desired.get(key):
            return False
    return True


def get_mcp_servers_root(doc: dict[str, Any], host_format: str) -> dict[str, Any]:
    if host_format in ("mcpServers-root", "mcpServers-nested"):
        servers = doc.setdefault("mcpServers", {})
        if not isinstance(servers, dict):
            servers = {}
            doc["mcpServers"] = servers
        return servers
    if host_format == "vscode-mcp":
        mcp = doc.setdefault("mcp", {})
        if not isinstance(mcp, dict):
            mcp = {}
            doc["mcp"] = mcp
        servers = mcp.setdefault("servers", {})
        if not isinstance(servers, dict):
            servers = {}
            mcp["servers"] = servers
        return servers
    raise MergeError(f"Unsupported host format: {host_format}")


def merge_manifest_into_host(
    host_path: Path,
    host_format: str,
    manifest_servers: dict[str, Any],
    force: bool,
    dry_run: bool,
) -> tuple[list[str], list[str], list[str]]:
    added: list[str] = []
    updated: list[str] = []
    skipped: list[str] = []

    doc = load_json(host_path)
    servers = get_mcp_servers_root(doc, host_format)

    for name, server_def in manifest_servers.items():
        desired = resolve_server_config(server_def)
        existing = servers.get(name)

        if existing is None:
            servers[name] = desired
            added.append(name)
            continue

        if not isinstance(existing, dict):
            skipped.append(f"{name} (existing entry is not an object — left untouched)")
            continue

        # Only claudeprofiles-managed entries are ever modified. A same-name entry the
        # user created themselves (no managed description prefix) is always preserved.
        if not is_managed_entry(existing):
            skipped.append(f"{name} (user-defined entry preserved)")
            continue

        if configs_equal(existing, desired):
            skipped.append(f"{name} (already configured)")
        elif force:
            servers[name] = desired
            updated.append(name)
        else:
            skipped.append(f"{name} (managed entry differs; use --force to refresh)")

    if (added or updated) and not dry_run:
        save_json(host_path, doc)

    return added, updated, skipped


def shutil_which(cmd: str) -> str | None:
    from shutil import which

    return which(cmd)


def check_prerequisites() -> list[str]:
    warnings: list[str] = []
    if not shutil_which("node"):
        warnings.append("Node.js not found on PATH — chrome-devtools MCP requires Node.js 18+.")
    if platform.system() == "Windows":
        if not shutil_which("cmd"):
            warnings.append("cmd.exe not found on PATH — the Windows npx wrapper may fail.")
    elif not shutil_which("npx"):
        warnings.append("npx not found on PATH — MCP servers may fail to start.")
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        default=Path(__file__).resolve().parents[1],
        type=Path,
        help="claudeprofiles repository root",
    )
    parser.add_argument(
        "--scope",
        choices=("global", "project", "all"),
        default="all",
        help="Which host paths to update",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Refresh claudeprofiles-managed MCP entries when config differs "
        "(never touches user-created entries)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report what would change without writing any config file",
    )
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    try:
        manifest = load_json(repo_root / "mcp" / "manifest.json")
        hosts_doc = load_json(repo_root / "mcp" / "hosts.json")
    except MergeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    manifest_servers = manifest.get("servers", {})
    hosts = hosts_doc.get("hosts", {})

    if not manifest_servers:
        print("No MCP servers defined in manifest — nothing to do.")
        return 0

    scopes = {"global", "project"} if args.scope == "all" else {args.scope}
    any_change = False
    had_error = False

    for host_id, host in sorted(hosts.items()):
        if host.get("enabled") is False:
            print(f"SKIP {host.get('label', host_id)} (disabled in hosts registry)")
            continue
        if host.get("scope") not in scopes:
            continue

        host_path = expand_path(host["path"], repo_root)
        label = host.get("label", host_id)
        host_format = host["format"]

        try:
            added, updated, skipped = merge_manifest_into_host(
                host_path, host_format, manifest_servers, args.force, args.dry_run
            )
        except MergeError as exc:
            print(f"ERROR {label}: {exc}", file=sys.stderr)
            had_error = True
            continue

        verb = "would apply" if args.dry_run else "changes"
        if added or updated:
            any_change = True
            print(f"MCP {label} ({verb}): {host_path}")
            if added:
                print(f"  {'would add' if args.dry_run else 'added'}: {', '.join(added)}")
            if updated:
                print(f"  {'would update' if args.dry_run else 'updated'}: {', '.join(updated)}")
        else:
            print(f"MCP {label}: no changes")

        for item in skipped:
            print(f"  skipped: {item}")

    for warning in check_prerequisites():
        print(f"WARNING: {warning}")

    if any_change and not args.dry_run:
        print("Restart Cursor / Claude Code chat sessions to load MCP changes.")
    return 1 if had_error else 0


if __name__ == "__main__":
    sys.exit(main())
