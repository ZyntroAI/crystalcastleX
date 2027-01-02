#!/usr/bin/env python3
"""ลบ cache/temp artifacts โดยเริ่มจาก dry-run เสมอและไม่ตาม symlink"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

FILE_PATTERNS = ("*.pyc", "*.pyo", "*.tmp", ".DS_Store")
DIR_NAMES = {"__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache"}
PROTECTED_DIRS = {".git", "node_modules", ".venv", "venv"}


def cleanup(root: Path, dry_run: bool = True) -> list[str]:
    removed: list[str] = []

    for path in root.rglob("*"):
        if any(part in PROTECTED_DIRS for part in path.parts) or path.is_symlink():
            continue
        rel = path.relative_to(root).as_posix()

        if path.is_dir() and path.name in DIR_NAMES:
            if not dry_run:
                shutil.rmtree(path, ignore_errors=True)
            removed.append(f"{rel}/")
        elif path.is_file() and (
            path.name in FILE_PATTERNS
            or any(path.match(pat) for pat in FILE_PATTERNS)
        ):
            if not dry_run:
                path.unlink(missing_ok=True)
            removed.append(rel)

    return sorted(set(removed))


def main() -> None:
    parser = argparse.ArgumentParser(description="ทำความสะอาดไฟล์แคชและไฟล์ชั่วคราว")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--apply", action="store_true", help="ลบจริง (ค่าเริ่มต้นคือ dry-run)")
    parser.add_argument("--yes", action="store_true", help="ข้าม prompt ยืนยัน (ใช้ใน CI)")
    args = parser.parse_args()

    root = args.root.resolve()
    preview = cleanup(root, dry_run=True)
    print(f"🧹 พบ {len(preview)} รายการ:")
    for item in preview[:20]:
        print(f"  - {item}")
    if len(preview) > 20:
        print(f"  ... และอีก {len(preview) - 20} รายการ")

    if not args.apply:
        print("\nℹ️ โหมด dry-run เท่านั้น (ใส่ --apply เพื่อลบจริง)")
        return

    if not args.yes:
        confirm = input("\n⚠️ ยืนยันการลบ? (yes/y): ").strip().lower()
        if confirm not in ("yes", "y"):
            print("❌ ยกเลิก")
            return

    deleted = cleanup(root, dry_run=False)
    print(f"\n✅ ลบแล้ว {len(deleted)} รายการ")


if __name__ == "__main__":
    main()
