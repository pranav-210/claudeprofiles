#!/usr/bin/env python3
"""Merge claudeprofiles MCP manifest into IDE host config files (idempotent)."""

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


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    return data if isinstance(data, dict) else {}


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")


def expand_path(raw: str, repo_root: Path) -> Path:
    if raw.startswith("~/"):
        return Path.home() / raw[2:]
    if raw.startswith("./"):
        return repo_root / raw[2:]
    if not raw.startswith("."):
        return Path(raw).expanduser()
    return repo_root / raw


def resolve_server_config(server: dict[str, Any]) -> dict[str, Any]:
    platform_key = "windows" if platform.system() == "Windows" else "default"
    platform_cfg = server.get("platforms", {}).get(platform_key) or server.get(
        "platforms", {}
    ).get("default", {})
    if not platform_cfg:
        raise ValueError(f"Server {server!r} has no platform config")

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
    compare_keys = ("command", "args", "env", "description")
    for key in compare_keys:
        if existing.get(key) != desired.get(key):
            return False
    return True


def get_mcp_servers_root(doc: dict[str, Any], host_format: str) -> dict[str, Any]:
    if host_format == "mcpServers-root":
        servers = doc.setdefault("mcpServers", {})
    elif host_format == "mcpServers-nested":
        servers = doc.setdefault("mcpServers", {})
    elif host_format == "vscode-mcp":
        servers = doc.setdefault("mcp", {}).setdefault("servers", {})
    else:
        raise ValueError(f"Unsupported host format: {host_format}")
    if not isinstance(servers, dict):
        servers = {}
        if host_format == "vscode-mcp":
            doc["mcp"]["servers"] = servers
        else:
            doc["mcpServers"] = servers
    return servers


def merge_manifest_into_host(
    host_path: Path,
    host_format: str,
    manifest_servers: dict[str, Any],
    force: bool,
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
            skipped.append(f"{name} (existing entry is not an object)")
            continue

        if is_managed_entry(existing) or is_managed_entry(desired):
            if configs_equal(existing, desired):
                skipped.append(f"{name} (already configured)")
            elif force:
                servers[name] = desired
                updated.append(name)
            else:
                skipped.append(f"{name} (exists with different config; use -ForceMcp to update)")
            continue

        skipped.append(f"{name} (user-defined entry preserved)")

    if added or updated:
        save_json(host_path, doc)

    return added, updated, skipped


def check_prerequisites() -> list[str]:
    warnings: list[str] = []
    if not shutil_which("node"):
        warnings.append("Node.js not found on PATH — chrome-devtools MCP requires Node.js 18+.")
    if not shutil_which("npx") and platform.system() != "Windows":
        warnings.append("npx not found on PATH — MCP servers may fail to start.")
    return warnings


def shutil_which(cmd: str) -> str | None:
    from shutil import which

    return which(cmd)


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
        help="Update claudeprofiles-managed MCP entries even when config differs",
    )
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    manifest = load_json(repo_root / "mcp" / "manifest.json")
    hosts_doc = load_json(repo_root / "mcp" / "hosts.json")
    manifest_servers = manifest.get("servers", {})
    hosts = hosts_doc.get("hosts", {})

    if not manifest_servers:
        print("No MCP servers defined in manifest — nothing to do.")
        return 0

    scopes = {"global", "project"} if args.scope == "all" else {args.scope}
    any_change = False

    for host_id, host in hosts.items():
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
                host_path, host_format, manifest_servers, args.force
            )
        except ValueError as exc:
            print(f"ERROR {label}: {exc}")
            continue

        if added or updated:
            any_change = True
            print(f"MCP {label}: {host_path}")
            if added:
                print(f"  added: {', '.join(added)}")
            if updated:
                print(f"  updated: {', '.join(updated)}")
        else:
            print(f"MCP {label}: no changes")

        for item in skipped:
            print(f"  skipped: {item}")

    for warning in check_prerequisites():
        print(f"WARNING: {warning}")

    if any_change:
        print("Restart Cursor / Claude Code chat sessions to load MCP changes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
