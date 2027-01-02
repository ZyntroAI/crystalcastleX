#!/usr/bin/env python3
"""สแกนหา secret patterns แบบระบุ exception ชัดเจนและรองรับ --json / --strict"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

PATTERNS: dict[str, re.Pattern[str]] = {
    "API Key": re.compile(r"(?i)(api[_-]?key|secret|token)\s*[:=]\s*['\"][A-Za-z0-9\-_]{20,}['\"]"),
    "Private Key": re.compile(r"-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----"),
    "GitHub Token": re.compile(r"\bgh[porsu]_[A-Za-z0-9]{36,}\b"),
    "Slack Webhook": re.compile(r"https://hooks\.slack\.com/services/[A-Za-z0-9/_-]+"),
}

DEFAULT_EXCLUDES = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}
MAX_FILE_BYTES = 1_000_000


def scan_secrets(root: Path, excludes: set[str]) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    for path in root.rglob("*"):
        if any(part in excludes for part in path.parts):
            continue
        if not path.is_file() or path.is_symlink():
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                continue
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, PermissionError, OSError):
            continue

        for line_no, line in enumerate(text.splitlines(), 1):
            for name, pattern in PATTERNS.items():
                if pattern.search(line):
                    findings.append({
                        "file": path.relative_to(root).as_posix(),
                        "line": line_no,
                        "type": name,
                    })
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="สแกนหาความลับในโค้ด")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--json", action="store_true", help="พิมพ์ผลเป็น JSON")
    parser.add_argument("--strict", action="store_true", help="exit 1 เมื่อพบรายการ")
    args = parser.parse_args()

    findings = scan_secrets(args.root.resolve(), DEFAULT_EXCLUDES)
    if args.json:
        print(json.dumps({"count": len(findings), "findings": findings}, ensure_ascii=False, indent=2))
    elif findings:
        print(f"⚠️ พบสิ่งที่อาจเป็นความลับ {len(findings)} รายการ:")
        for item in findings:
            print(f"  - {item['file']}:{item['line']} [{item['type']}]")
    else:
        print("✅ ไม่พบรูปแบบที่น่าสงสัย")

    if args.strict and findings:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
