#!/usr/bin/env python3
"""ค้นหาข้อความในไฟล์แบบ case-insensitive หรือ regex"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

DEFAULT_EXCLUDES = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}


def search_in_files(
    root: Path,
    keyword: str,
    extensions: set[str],
    excludes: set[str],
    use_regex: bool = False,
) -> list[tuple[Path, int, str]]:
    pattern = re.compile(keyword, re.IGNORECASE) if use_regex else None
    needle = keyword.lower()
    results: list[tuple[Path, int, str]] = []

    for path in root.rglob("*"):
        if any(part in excludes for part in path.parts):
            continue
        if not path.is_file() or path.is_symlink():
            continue
        if extensions and path.suffix.lower() not in extensions:
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, PermissionError, OSError):
            continue

        for line_no, line in enumerate(lines, 1):
            matched = bool(pattern.search(line)) if pattern else (needle in line.lower())
            if matched:
                results.append((path, line_no, line.strip()))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="ค้นหาข้อความในไฟล์")
    parser.add_argument("keyword", nargs="?", help="คำหรือ regex ที่ต้องการค้นหา")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--ext", nargs="*", default=[".py", ".md", ".txt", ".ts", ".tsx", ".json"])
    parser.add_argument("--regex", action="store_true", help="ใช้ regular expression")
    args = parser.parse_args()

    keyword = (args.keyword or input("🔍 ป้อนคำที่ต้องการค้นหา: ")).strip()
    if not keyword:
        return

    root = args.root.resolve()
    exts = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in args.ext}
    results = search_in_files(root, keyword, exts, DEFAULT_EXCLUDES, args.regex)

    if not results:
        print(f"❌ ไม่พบ '{keyword}'")
        return

    print(f"🔍 พบ '{keyword}' ใน {len(results)} ตำแหน่ง:\n")
    for path, ln, line in results:
        print(f"📄 {path.relative_to(root)}:{ln}\n   {line[:200]}")


if __name__ == "__main__":
    main()
