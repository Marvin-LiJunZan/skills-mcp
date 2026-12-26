#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Automated Health Auditor (wiki-lint) for <WORKSPACE_ROOT>\\Junzan_Wiki.

Checks:
1. Required YAML frontmatter fields (type, title, updated)
2. Broken Obsidian [[wikilinks]] (supports aliases [[path|label]] and .base embeds)
3. Local source_paths & chat_index existence
4. Orphan markdown pages (no inbound wikilinks)
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

WIKILINK_RE = re.compile(r"!?\[\[([^\[\]]+)\]\]")
REQUIRED_FIELDS = ("type", "title", "updated")
ROOT_EXEMPT_ORPHANS = {"INDEX", "SCHEMA", "00_Dashboard/Workbench", "05_Decisions_Logs/LOG"}


def parse_frontmatter(text: str) -> dict[str, object]:
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return {}
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        return {}
    fm_text = parts[1]
    data: dict[str, object] = {}
    current_list_key: str | None = None
    for raw_line in fm_text.splitlines():
        line = raw_line.rstrip()
        if not line.strip() or line.strip().startswith("#"):
            continue
        if re.match(r"^\s*-\s+", line) and current_list_key:
            val = re.sub(r"^\s*-\s+", "", line).strip().strip('"').strip("'")
            data.setdefault(current_list_key, [])
            if isinstance(data[current_list_key], list):
                data[current_list_key].append(val)
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if v == "":
                current_list_key = k
                data[k] = []
            else:
                current_list_key = None
                data[k] = v
    return data


def audit_vault(vault: Path) -> int:
    md_files = sorted(p for p in vault.rglob("*.md") if ".obsidian" not in p.parts)
    base_files = sorted(p for p in vault.rglob("*.base") if ".obsidian" not in p.parts)
    canvas_files = sorted(p for p in vault.rglob("*.canvas") if ".obsidian" not in p.parts)

    # Build lookup index: relative POSIX without .md, plus basename without .md, plus .base/.canvas names
    valid_targets: dict[str, Path] = {}
    basename_map: dict[str, list[str]] = {}
    for p in md_files:
        rel = p.relative_to(vault).as_posix()
        rel_no_ext = rel[:-3]
        valid_targets[rel_no_ext] = p
        valid_targets[rel] = p
        basename_map.setdefault(p.stem, []).append(rel_no_ext)
    for b in [*base_files, *canvas_files]:
        rel = b.relative_to(vault).as_posix()
        valid_targets[rel] = b
        valid_targets[b.name] = b

    missing_yaml: list[str] = []
    broken_links: list[str] = []
    stale_paths: list[str] = []
    inbound_counts: dict[str, int] = {
        p.relative_to(vault).as_posix()[:-3]: 0
        for p in md_files
        if "99_Templates" not in p.parts
    }

    for p in md_files:
        rel = p.relative_to(vault).as_posix()
        is_template = "99_Templates" in p.parts
        text = p.read_text(encoding="utf-8", errors="ignore")
        fm = parse_frontmatter(text)

        if not is_template:
            missing = [f for f in REQUIRED_FIELDS if not fm.get(f)]
            if missing:
                missing_yaml.append(f"{rel}: 缺少 YAML 字段 {missing}")

            # Check local source_paths and chat_index
            sp_list = fm.get("source_paths", [])
            if isinstance(sp_list, str):
                sp_list = [sp_list]
            if isinstance(sp_list, list):
                for sp in sp_list:
                    if sp and not Path(sp).exists():
                        stale_paths.append(f"{rel}: source_path 不存在 -> {sp}")
            chat_idx = fm.get("chat_index")
            if isinstance(chat_idx, str) and chat_idx and not Path(chat_idx).exists():
                stale_paths.append(f"{rel}: chat_index 不存在 -> {chat_idx}")

        # Strip code blocks before checking wikilinks
        body_no_code = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        body_no_code = re.sub(r"`[^`\n]+`", "", body_no_code)
        if is_template:
            continue

        for match in WIKILINK_RE.finditer(body_no_code):
            raw_inner = match.group(1).replace(r"\|", "|")
            raw_target = raw_inner.split("|", 1)[0].split("#", 1)[0].strip()
            raw_target = raw_target.replace("\\", "/")
            if not raw_target:
                continue
            resolved_key: str | None = None
            if raw_target in valid_targets:
                resolved_key = raw_target[:-3] if raw_target.endswith(".md") else raw_target
            elif raw_target in basename_map:
                resolved_key = basename_map[raw_target][0]
            else:
                broken_links.append(f"{rel}: 断链 [[{raw_target}]]")
            if resolved_key and resolved_key in inbound_counts:
                inbound_counts[resolved_key] += 1

    orphans = [
        k for k, cnt in inbound_counts.items()
        if cnt == 0 and k not in ROOT_EXEMPT_ORPHANS
    ]

    print("=" * 64)
    print(f"Junzan_Wiki 体检报告 ({vault})")
    print("=" * 64)
    print(f"Markdown 页面总数 : {len(md_files)} (含模板) | Bases 视图: {len(base_files)}")
    print(f"YAML 缺失         : {len(missing_yaml)}")
    print(f"断链 (Broken)     : {len(broken_links)}")
    print(f"失效本地路径      : {len(stale_paths)}")
    print(f"孤岛页面 (Orphan) : {len(orphans)}")
    print("-" * 64)

    for title, items in [
        ("YAML 缺失项", missing_yaml),
        ("断链清单", broken_links),
        ("失效本地路径", stale_paths),
        ("孤岛页面", orphans),
    ]:
        if items:
            print(f"\n[!] {title}:")
            for item in items:
                print(f"  - {item}")

    total_issues = len(missing_yaml) + len(broken_links) + len(stale_paths) + len(orphans)
    if total_issues == 0:
        print("\n[PASS] 全部体检项 0 问题，知识库状态健康！")
        return 0
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Junzan_Wiki health")
    parser.add_argument(
        "--vault",
        type=Path,
        default=Path(r"<WORKSPACE_ROOT>\Junzan_Wiki"),
        help="Path to Junzan_Wiki vault",
    )
    args = parser.parse_args()
    if not args.vault.exists():
        print(f"[ERROR] Vault not found: {args.vault}", file=sys.stderr)
        return 2
    return audit_vault(args.vault)


if __name__ == "__main__":
    sys.exit(main())
