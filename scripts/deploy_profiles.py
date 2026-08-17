#!/usr/bin/env python3
"""Deploy canonical profiles to agent-specific host paths (install time)."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    return data if isinstance(data, dict) else {}


def expand_path(raw: str, repo_root: Path) -> Path:
    if raw.startswith("~/"):
        return Path.home() / raw[2:]
    if raw.startswith("./"):
        return repo_root / raw[2:]
    if raw.startswith("."):
        return repo_root / raw
    return Path(raw).expanduser()


def yaml_quote(value: str) -> str:
    if re.search(r'[:#\[\]{}"\'\\]', value) or value.strip() != value:
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return value


def render_cursor_skill(skill: dict[str, Any], body: str) -> str:
    lines = [
        "---",
        f"name: {skill['name']}",
        f"description: {yaml_quote(skill['description'])}",
    ]
    if skill.get("disableModelInvocation"):
        lines.append("disable-model-invocation: true")
    lines.append("---")
    lines.append("")
    return "\n".join(lines) + body.strip() + "\n"


def deploy_skill(
    profile: dict[str, Any],
    source_body: str,
    skills_dir: Path,
    repo_root: Path,
    dry_run: bool,
    asset_host_key: str,
) -> list[str]:
    actions: list[str] = []
    skill = profile["skill"]
    skill_dir = skills_dir / skill["name"]
    dest = skill_dir / "SKILL.md"
    content = render_cursor_skill(skill, source_body)
    actions.append(f"write {dest}")
    if not dry_run:
        skill_dir.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8", newline="\n")

    for asset in profile.get("assets", []):
        host_cfg = asset.get(asset_host_key)
        if not host_cfg:
            continue
        source = repo_root / asset["source"]
        dest_dir = skill_dir / host_cfg["dest"]
        actions.append(f"copy-tree {source} -> {dest_dir}")
        if not dry_run:
            if dest_dir.exists():
                shutil.rmtree(dest_dir)
            dest_dir.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source, dest_dir)

    return actions


def deploy_cursor_skill(
    profile: dict[str, Any],
    source_body: str,
    skills_dir: Path,
    repo_root: Path,
    dry_run: bool,
) -> list[str]:
    return deploy_skill(profile, source_body, skills_dir, repo_root, dry_run, "cursor")


def deploy_claude_skill(
    profile: dict[str, Any],
    source_body: str,
    skills_dir: Path,
    repo_root: Path,
    dry_run: bool,
) -> list[str]:
    return deploy_skill(profile, source_body, skills_dir, repo_root, dry_run, "claude-code")


def deploy_profiles(
    repo_root: Path,
    scope: str,
    dry_run: bool,
    host_filter: set[str] | None,
) -> list[str]:
    manifest = load_json(repo_root / "profiles" / "manifest.json")
    hosts_doc = load_json(repo_root / "packaging" / "hosts.json")
    profiles = manifest.get("profiles", {})
    hosts = hosts_doc.get("hosts", {})

    scopes = {"global", "project"} if scope == "all" else {scope}
    all_actions: list[str] = []

    for host_id, host in hosts.items():
        if host_filter and host_id not in host_filter:
            continue

        adapter = host.get("profileAdapter")
        label = host.get("label", host_id)
        targets = host.get("targets", {})

        for scope_name in scopes:
            target = targets.get(scope_name)
            if not target:
                continue

            deployed_count = 0
            for profile_id, profile in profiles.items():
                if host_id not in profile.get("hosts", []):
                    continue

                source_path = repo_root / profile["source"]
                if not source_path.exists():
                    raise FileNotFoundError(f"Missing canonical source: {source_path}")

                source_body = source_path.read_text(encoding="utf-8")
                prefix = f"{label} ({scope_name})"

                if adapter == "claude-skill":
                    skills_dir = expand_path(target["skills"], repo_root)
                    actions = deploy_claude_skill(
                        profile,
                        source_body,
                        skills_dir,
                        repo_root,
                        dry_run,
                    )
                elif adapter == "cursor-skill":
                    skills_dir = expand_path(target["skills"], repo_root)
                    actions = deploy_cursor_skill(
                        profile,
                        source_body,
                        skills_dir,
                        repo_root,
                        dry_run,
                    )
                else:
                    raise ValueError(f"Unknown profile adapter: {adapter}")

                deployed_count += 1
                for action in actions:
                    all_actions.append(f"{prefix}: {profile_id} — {action}")

            if deployed_count:
                print(f"{prefix}: deployed {deployed_count} profile(s)")

    return all_actions


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="claudeprofiles repository root",
    )
    parser.add_argument(
        "--scope",
        choices=("global", "project", "all"),
        default="all",
        help="Which host target paths to update",
    )
    parser.add_argument(
        "--host",
        action="append",
        dest="hosts",
        help="Deploy only to this host id (repeatable), e.g. cursor",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print actions without writing files",
    )
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    host_filter = set(args.hosts) if args.hosts else None

    try:
        actions = deploy_profiles(repo_root, args.scope, args.dry_run, host_filter)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        for action in actions:
            print(action)

    if not args.dry_run:
        print("Restart Claude Code / Cursor chat sessions to pick up profile changes.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
