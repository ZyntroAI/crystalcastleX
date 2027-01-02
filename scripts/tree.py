#!/usr/bin/env python3
"""แสดงโครงสร้างโฟลเดอร์แบบต้นไม้ (รองรับ --root, --depth, --exclude)."""
from __future__ import annotations

import argparse
from pathlib import Path

DEFAULT_EXCLUDES = {".git", "__pycache__", "node_modules", ".venv", "venv", ".next", "dist"}


def print_tree(
    directory: Path,
    prefix: str = "",
    max_depth: int = 4,
    excludes: set[str] | None = None,
) -> None:
    if max_depth <= 0:
        return
    excluded = excludes or DEFAULT_EXCLUDES
    try:
        entries = list(directory.iterdir())
    except PermissionError:
        print(f"{prefix}└── [permission denied]")
        return

    items = sorted(
        (p for p in entries if p.name not in excluded and not p.name.startswith(".")),
        key=lambda x: (not x.is_dir(), x.name.lower()),
    )
    for i, item in enumerate(items):
        is_last = i == len(items) - 1
        connector = "└── " if is_last else "├── "
        suffix = "/" if item.is_dir() else ""
        print(f"{prefix}{connector}{item.name}{suffix}")
        if item.is_dir() and not item.is_symlink():
            extension = "    " if is_last else "│   "
            print_tree(item, prefix + extension, max_depth - 1, excluded)


def main() -> None:
    parser = argparse.ArgumentParser(description="แสดงโครงสร้างโฟลเดอร์แบบต้นไม้")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="โฟลเดอร์เริ่มต้น")
    parser.add_argument("--depth", type=int, default=4, help="ความลึกสูงสุด")
    parser.add_argument("--exclude", nargs="*", default=[], help="ชื่อโฟลเดอร์ที่ยกเว้นเพิ่ม")
    args = parser.parse_args()

    root = args.root.resolve()
    excludes = DEFAULT_EXCLUDES | set(args.exclude)
    print(f"📂 {root}\n")
    print_tree(root, max_depth=args.depth, excludes=excludes)


if __name__ == "__main__":
    main()
