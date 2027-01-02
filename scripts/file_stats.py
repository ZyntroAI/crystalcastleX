#!/usr/bin/env python3
"""นับจำนวนไฟล์และขนาดรวมแยกตามนามสกุล"""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

DEFAULT_EXCLUDES = {".git", "__pycache__", "node_modules", ".venv", "venv"}


def human_readable_size(size_bytes: int) -> str:
    value = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{size_bytes} B"


def collect_stats(root: Path, excludes: set[str]) -> dict[str, dict[str, int]]:
    stats: dict[str, dict[str, int]] = defaultdict(lambda: {"count": 0, "size": 0})
    for path in root.rglob("*"):
        if any(part in excludes or part.startswith(".") for part in path.parts):
            continue
        if path.is_file() and not path.is_symlink():
            ext = path.suffix.lower() or "(no extension)"
            try:
                size = path.stat().st_size
            except OSError:
                continue
            stats[ext]["count"] += 1
            stats[ext]["size"] += size
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="สถิติจำนวนไฟล์และขนาดรวม")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--exclude", nargs="*", default=[])
    args = parser.parse_args()

    root = args.root.resolve()
    stats = collect_stats(root, DEFAULT_EXCLUDES | set(args.exclude))

    print(f"📊 สถิติโฟลเดอร์: {root}\n")
    for ext in sorted(stats.keys()):
        print(f"{ext:18} {stats[ext]['count']:>6} ไฟล์  {human_readable_size(stats[ext]['size']):>10}")

    total_files = sum(s["count"] for s in stats.values())
    total_size = sum(s["size"] for s in stats.values())
    print("=" * 48)
    print(f"รวมทั้งหมด: {total_files} ไฟล์  {human_readable_size(total_size)}")


if __name__ == "__main__":
    main()
