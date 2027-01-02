#!/usr/bin/env python3
"""ตรวจหา wikilink [[...]] ที่ไม่มีไฟล์ปลายทาง (ข้าม fenced code block)"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)


def find_broken_links(vault_path: Path) -> list[tuple[str, str, str]]:
    md_files = [
        f for f in vault_path.rglob("*.md")
        if not any(part.startswith(".") for part in f.parts) and not f.is_symlink()
    ]
    by_stem = {f.stem.lower() for f in md_files}
    by_rel = {f.relative_to(vault_path).with_suffix("").as_posix().lower() for f in md_files}

    broken: list[tuple[str, str, str]] = []
    for md_file in md_files:
        try:
            raw = md_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        stripped = FENCED_CODE_RE.sub("", raw)
        rel_source = md_file.relative_to(vault_path).as_posix()

        for match in WIKILINK_RE.finditer(stripped):
            target = match.group(1).strip().lstrip("/")
            key = target.lower()
            if key not in by_stem and key not in by_rel:
                broken.append((rel_source, target, "missing_note"))
    return broken


def main() -> None:
    parser = argparse.ArgumentParser(description="ตรวจลิงก์เสียใน Obsidian vault")
    parser.add_argument("--vault", type=Path, default=Path.cwd())
    parser.add_argument("--strict", action="store_true", help="exit 1 เมื่อพบลิงก์เสีย")
    args = parser.parse_args()

    broken = find_broken_links(args.vault.resolve())
    if broken:
        print(f"⚠️ พบลิงก์เสีย {len(broken)} รายการ:\n")
        for source, target, _ in broken:
            print(f"  ใน '{source}' → [[{target}]]")
        if args.strict:
            raise SystemExit(1)
    else:
        print("✅ ไม่พบลิงก์เสีย")


if __name__ == "__main__":
    main()
