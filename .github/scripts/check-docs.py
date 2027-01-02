#!/usr/bin/env python3
"""Validate MkDocs documentation: orphan Markdown files and relative links."""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

import yaml

DEFAULT_EXCLUDED_DIRS = {"drafts", "_drafts", "_partials", "_snippets"}
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
FENCE_RE = re.compile(r"^(`{3,}|~{3,})")


def collect_nav_files(node: object, docs_dir: Path, out: set[Path]) -> None:
    if isinstance(node, str):
        rel = node.split("#", 1)[0].strip()
        if rel.endswith(".md"):
            out.add((docs_dir / rel).resolve())
    elif isinstance(node, list):
        for item in node:
            collect_nav_files(item, docs_dir, out)
    elif isinstance(node, dict):
        for value in node.values():
            collect_nav_files(value, docs_dir, out)


def is_ignored_doc(path: Path, docs_dir: Path, excluded_dirs: set[str]) -> bool:
    rel_parts = path.relative_to(docs_dir).parts
    if any(
        part.startswith("_") or part.lower() in excluded_dirs
        for part in rel_parts[:-1]
    ):
        return True
    return path.name.startswith("_")


def strip_fenced_code(text: str) -> str:
    lines: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        match = FENCE_RE.match(line.lstrip())
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker[0] * len(marker)
                continue
            if line.lstrip().startswith(fence[0] * 3) and len(marker) >= len(fence):
                fence = None
                continue
        if fence is None:
            lines.append(line)
    return "\n".join(lines)


def check_orphans(
    docs_dir: Path,
    nav: object,
    excluded_dirs: set[str],
) -> tuple[dict[str, int], list[Path], list[Path]]:
    nav_files: set[Path] = set()
    if nav is not None:
        collect_nav_files(nav, docs_dir, nav_files)

    discovered_md = {p.resolve() for p in docs_dir.rglob("*.md")}
    ignored_md = {p for p in discovered_md if is_ignored_doc(p, docs_dir, excluded_dirs)}
    active_md = discovered_md - ignored_md
    orphans = sorted(active_md - nav_files)
    referenced_active = len(active_md & nav_files)

    metrics = {
        "discovered": len(discovered_md),
        "excluded": len(ignored_md),
        "active": len(active_md),
        "referenced": referenced_active,
        "orphans": len(orphans),
    }
    return metrics, sorted(ignored_md), orphans


def check_relative_links(docs_dir: Path, repo_root: Path) -> list[tuple[str, int, str]]:
    broken: list[tuple[str, int, str]] = []

    for md_path in sorted(docs_dir.rglob("*.md")):
        cleaned = strip_fenced_code(md_path.read_text(encoding="utf-8"))
        for lineno, line in enumerate(cleaned.splitlines(), start=1):
            line_no_code = re.sub(r"`[^`]*`", "", line)
            for match in LINK_RE.finditer(line_no_code):
                raw_target = match.group(1).strip()
                if not raw_target or raw_target.startswith("#"):
                    continue
                if raw_target.startswith(
                    ("http://", "https://", "mailto:", "tel:", "data:")
                ):
                    continue

                target_part = raw_target.split()[0]
                target_path_str = target_part.split("#", 1)[0].split("?", 1)[0]
                if not target_path_str:
                    continue

                if target_path_str.startswith("/"):
                    candidates = [(docs_dir / target_path_str.lstrip("/")).resolve()]
                else:
                    candidates = [
                        (md_path.parent / target_path_str).resolve(),
                        (docs_dir / target_path_str).resolve(),
                    ]

                if not any(c.exists() for c in candidates):
                    rel_src = md_path.relative_to(repo_root)
                    broken.append((str(rel_src), lineno, target_part))

    return broken


def write_summary(
    summary_path: Path,
    repo_root: Path,
    metrics: dict[str, int],
    ignored_md: list[Path],
    orphans: list[Path],
    broken_links: list[tuple[str, int, str]],
) -> None:
    orphan_status = "FAIL" if orphans else "PASS"
    link_status = "FAIL" if broken_links else "PASS"

    lines = [
        "### Docs Validation Summary",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Total Markdown files discovered | {metrics['discovered']} |",
        f"| Excluded (drafts / `_` prefixes) | {metrics['excluded']} |",
        f"| Active Markdown files checked | {metrics['active']} |",
        f"| Referenced in `nav` | {metrics['referenced']} |",
        f"| Unreferenced (orphans) | {metrics['orphans']} ({orphan_status}) |",
        f"| Broken relative links | {len(broken_links)} ({link_status}) |",
    ]

    if ignored_md:
        lines.extend(["", "<details><summary>Excluded files</summary>", ""])
        for path in ignored_md:
            lines.append(f"- `{path.relative_to(repo_root)}`")
        lines.extend(["", "</details>"])

    if orphans:
        lines.extend(["", "**Orphan files:**", ""])
        for path in orphans:
            lines.append(f"- `{path.relative_to(repo_root)}`")

    if broken_links:
        lines.extend(
            ["", "**Broken relative links:**", "", "| File | Line | Target |", "| --- | ---: | --- |"]
        )
        for src, lineno, target in broken_links:
            lines.append(f"| `{src}` | {lineno} | `{target}` |")

    with summary_path.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate MkDocs docs directory.")
    parser.add_argument(
        "--config",
        default="mkdocs.yml",
        help="Path to mkdocs.yml (default: mkdocs.yml)",
    )
    parser.add_argument(
        "--docs-dir",
        default=None,
        help="Override docs directory (defaults to docs_dir in mkdocs.yml or 'docs')",
    )
    parser.add_argument(
        "--exclude-dir",
        action="append",
        default=[],
        help="Additional directory name to exclude from orphan checks (repeatable)",
    )
    parser.add_argument(
        "--summary-file",
        default=os.environ.get("GITHUB_STEP_SUMMARY", ""),
        help="Optional Markdown summary file path (defaults to GITHUB_STEP_SUMMARY)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    config_path = Path(args.config).resolve()
    repo_root = config_path.parent

    if not config_path.exists():
        print(f"::error::MkDocs config not found: {config_path}")
        return 1

    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    docs_dir_raw = args.docs_dir or config.get("docs_dir", "docs")
    docs_dir = (repo_root / docs_dir_raw).resolve()

    if not docs_dir.exists():
        print(f"::error::Docs directory not found: {docs_dir}")
        return 1

    excluded_dirs = set(DEFAULT_EXCLUDED_DIRS) | {
        d.strip().lower() for d in args.exclude_dir if d.strip()
    }

    metrics, ignored_md, orphans = check_orphans(
        docs_dir=docs_dir,
        nav=config.get("nav"),
        excluded_dirs=excluded_dirs,
    )
    broken_links = check_relative_links(docs_dir=docs_dir, repo_root=repo_root)

    if args.summary_file:
        write_summary(
            summary_path=Path(args.summary_file),
            repo_root=repo_root,
            metrics=metrics,
            ignored_md=ignored_md,
            orphans=orphans,
            broken_links=broken_links,
        )

    failed = False
    if orphans:
        failed = True
        print("::error::Found Markdown files under docs/ not listed in mkdocs.yml nav:")
        for path in orphans:
            print(f"  - {path.relative_to(repo_root)}")

    if broken_links:
        failed = True
        for src, lineno, target in broken_links:
            print(f"::error file={src},line={lineno}::Broken relative link target '{target}'")

    if failed:
        return 1

    print(
        f"Docs check passed: {metrics['active']} active file(s) in nav, 0 broken relative links."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
