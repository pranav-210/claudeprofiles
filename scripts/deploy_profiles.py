#!/usr/bin/env python3
"""Deploy canonical profiles to agent-specific host paths (install time).

Also supports `--validate` for CI / pre-install consistency checks and `--dry-run`
to preview actions without writing.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any


class DeployError(Exception):
    """User-facing configuration/deploy error (printed without a traceback)."""


def load_json(path: Path) -> dict[str, Any]:
    """Load a JSON object, tolerating a UTF-8 BOM and reporting problems clearly."""
    if not path.exists():
        raise DeployError(f"Missing required file: {path}")
    try:
        # utf-8-sig strips a BOM if present (PowerShell redirects add one).
        with path.open(encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise DeployError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise DeployError(f"Expected a JSON object at the top level of {path}")
    return data


def expand_path(raw: str, repo_root: Path) -> Path:
    if raw.startswith("~/"):
        return Path.home() / raw[2:]
    if raw.startswith("./"):
        return repo_root / raw[2:]
    if raw.startswith("."):
        return repo_root / raw
    return Path(raw).expanduser()


# YAML plain scalars must not start with one of these indicator characters,
# and must not contain flow/indicator characters that change parsing.
_YAML_LEADING_INDICATORS = set("-?:,[]{}#&*!|>'\"%@`")
_YAML_UNSAFE_INLINE = re.compile(r'[:#\[\]{}"\'\\]')
_YAML_BOOL_NUM = re.compile(r"^(true|false|null|yes|no|on|off|~|[-+]?\d+(\.\d+)?)$", re.IGNORECASE)


def yaml_quote(value: str) -> str:
    """Return `value` as a safe YAML scalar (double-quoted only when required)."""
    if value == "":
        return '""'
    needs_quote = (
        value.strip() != value
        or value[0] in _YAML_LEADING_INDICATORS
        or bool(_YAML_UNSAFE_INLINE.search(value))
        or bool(_YAML_BOOL_NUM.match(value))
        or "\n" in value
        or "\t" in value
    )
    if not needs_quote:
        return value
    escaped = (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\t", "\\t")
    )
    return f'"{escaped}"'


def render_skill(skill: dict[str, Any], body: str) -> str:
    """Render a SKILL.md with generated YAML frontmatter."""
    if body.lstrip().startswith("---"):
        raise DeployError(
            f"Source for skill '{skill.get('name', '?')}' begins with its own frontmatter; "
            "canonical *.md bodies must not carry a --- block."
        )
    lines = [
        "---",
        f"name: {yaml_quote(skill['name'])}",
        f"description: {yaml_quote(skill['description'])}",
    ]
    if skill.get("disableModelInvocation"):
        lines.append("disable-model-invocation: true")
    lines.append("---")
    lines.append("")
    return "\n".join(lines) + body.strip() + "\n"


def _copy_tree_atomic(source: Path, dest_dir: Path) -> None:
    """Replace dest_dir with a copy of source as atomically as the OS allows."""
    tmp = dest_dir.parent / f".{dest_dir.name}.tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    dest_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, tmp)
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    tmp.replace(dest_dir)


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
    content = render_skill(skill, source_body)
    actions.append(f"{'would write' if dry_run else 'write'} {dest}")
    if not dry_run:
        skill_dir.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8", newline="\n")

    for asset in profile.get("assets", []):
        host_cfg = asset.get(asset_host_key)
        if not host_cfg:
            continue
        source = repo_root / asset["source"]
        if not source.exists():
            raise DeployError(
                f"Profile '{skill['name']}' asset source does not exist: {source}"
            )
        dest_dir = skill_dir / host_cfg["dest"]
        actions.append(f"{'would copy' if dry_run else 'copy'}-tree {source} -> {dest_dir}")
        if not dry_run:
            _copy_tree_atomic(source, dest_dir)

    return actions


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

    scopes = ["global", "project"] if scope == "all" else [scope]
    all_actions: list[str] = []

    adapter_key = {"claude-skill": "claude-code", "cursor-skill": "cursor"}

    for host_id, host in sorted(hosts.items()):
        if host_filter and host_id not in host_filter:
            continue

        adapter = host.get("profileAdapter")
        if adapter not in adapter_key:
            raise DeployError(f"Unknown profile adapter '{adapter}' for host '{host_id}'")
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
                    raise DeployError(f"Missing canonical source: {source_path}")

                source_body = source_path.read_text(encoding="utf-8-sig")
                prefix = f"{label} ({scope_name})"
                skills_dir = expand_path(target["skills"], repo_root)
                actions = deploy_skill(
                    profile,
                    source_body,
                    skills_dir,
                    repo_root,
                    dry_run,
                    adapter_key[adapter],
                )

                deployed_count += 1
                for action in actions:
                    all_actions.append(f"{prefix}: {profile_id} — {action}")

            if deployed_count:
                verb = "would deploy" if dry_run else "deployed"
                print(f"{prefix}: {verb} {deployed_count} profile(s)")

    return all_actions


def validate(repo_root: Path) -> list[str]:
    """Check manifest <-> filesystem <-> hosts consistency. Returns a list of problems."""
    problems: list[str] = []
    manifest = load_json(repo_root / "profiles" / "manifest.json")
    hosts_doc = load_json(repo_root / "packaging" / "hosts.json")
    profiles = manifest.get("profiles", {})
    known_hosts = set(hosts_doc.get("hosts", {}))

    if not profiles:
        problems.append("profiles/manifest.json has no 'profiles' entries")

    referenced_sources: set[str] = set()
    for profile_id, profile in profiles.items():
        for key in ("source", "skill", "hosts"):
            if key not in profile:
                problems.append(f"[{profile_id}] missing required key '{key}'")
        source = profile.get("source")
        if source:
            referenced_sources.add(source)
            if not (repo_root / source).exists():
                problems.append(f"[{profile_id}] source not found: {source}")
        skill = profile.get("skill", {})
        for key in ("name", "description"):
            if not skill.get(key):
                problems.append(f"[{profile_id}] skill.{key} missing/empty")
        desc = skill.get("description", "")
        if "\n" in desc:
            problems.append(f"[{profile_id}] skill.description must be a single line")
        name = skill.get("name", "")
        if name and not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
            problems.append(
                f"[{profile_id}] skill.name '{name}' must be lowercase/hyphen (it becomes a directory)"
            )
        for host_id in profile.get("hosts", []):
            if host_id not in known_hosts:
                problems.append(
                    f"[{profile_id}] host '{host_id}' not registered in packaging/hosts.json"
                )
        for asset in profile.get("assets", []):
            src = asset.get("source")
            if not src:
                problems.append(f"[{profile_id}] asset missing 'source'")
            elif not (repo_root / src).exists():
                problems.append(f"[{profile_id}] asset source not found: {src}")

    # Orphan detection: root *.md files with no manifest entry (excluding docs/README).
    ignore = {"README.md"}
    for md in sorted(repo_root.glob("*.md")):
        if md.name in ignore:
            continue
        if md.name not in referenced_sources:
            problems.append(f"orphan: {md.name} is not referenced by any manifest profile")

    return problems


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
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Check manifest/filesystem/hosts consistency and exit (no writes)",
    )
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()

    try:
        if args.validate:
            problems = validate(repo_root)
            if problems:
                print("VALIDATION FAILED:", file=sys.stderr)
                for p in problems:
                    print(f"  - {p}", file=sys.stderr)
                return 1
            print("Validation OK — manifest, sources, assets, and hosts are consistent.")
            return 0

        host_filter = set(args.hosts) if args.hosts else None
        actions = deploy_profiles(repo_root, args.scope, args.dry_run, host_filter)
    except DeployError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except (KeyError, PermissionError, OSError) as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        for action in actions:
            print(action)
    else:
        print("Restart Claude Code / Cursor chat sessions to pick up profile changes.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
