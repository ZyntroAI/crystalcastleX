#!/usr/bin/env python3
"""สร้างสารบัญรวมจากไฟล์ .md (อ่านเฉพาะ YAML frontmatter สำหรับ type: moc)"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.DOTALL)
MOC_TYPE_RE = re.compile(r"(?im)^type\s*:\s*['\"]?moc['\"]?\s*$")


def is_moc_note(content: str) -> bool:
    match = FRONTMATTER_RE.match(content)
    if not match:
        return False
    return bool(MOC_TYPE_RE.search(match.group(1)))


def generate_index(vault_path: Path, output_file: Path | None = None) -> str:
    mocs: list[tuple[str, Path]] = []
    notes: list[tuple[str, Path]] = []

    for md_file in sorted(vault_path.rglob("*.md")):
        if any(part.startswith(".") for part in md_file.parts):
            continue
        if output_file and md_file.resolve() == output_file.resolve():
            continue
        rel_path = md_file.relative_to(vault_path)
        title = md_file.stem
        try:
            content = md_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        if is_moc_note(content):
            mocs.append((title, rel_path))
        else:
            notes.append((title, rel_path))

    lines = ["# 🗺️ สารบัญรวม", ""]
    if mocs:
        lines.append("## 📌 MOCs / ดัชนีหลัก")
        lines.extend(f"- [[{title}]]" for title, _ in mocs)
        lines.append("")
    if notes:
        lines.append("## 📄 หมายเหตุทั้งหมด")
        lines.extend(f"- [[{title}]]" for title, _ in notes)

    result = "\n".join(lines) + "\n"
    if output_file:
        output_file.write_text(result, encoding="utf-8")
        print(f"✅ บันทึกสารบัญที่: {output_file}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="สร้างสารบัญ Obsidian อัตโนมัติ")
    parser.add_argument("--vault", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    vault = args.vault.resolve()
    out = (args.output or vault / "INDEX_AUTO.md").resolve()
    generate_index(vault, out)


if __name__ == "__main__":
    main()
