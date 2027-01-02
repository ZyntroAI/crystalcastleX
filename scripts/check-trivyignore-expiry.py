#!/usr/bin/env python3
"""Validate expiration dates (exp:YYYY-MM-DD) in .trivyignore."""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

EXP_RE = re.compile(r"\bexp:(\d{4}-\d{2}-\d{2})\b")
RULE_RE = re.compile(r"^\s*(CVE-\d{4}-\d+|GHSA-[a-zA-Z0-9-]+|AVD-[A-Z]+-\d+|DS\d+|CKV_[A-Z0-9_]+)\b")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--file",
        default=".trivyignore",
        help="Path to .trivyignore file (default: .trivyignore)",
    )
    parser.add_argument(
        "--warn-days",
        type=int,
        default=14,
        help="Warn when an entry expires within N days (default: 14)",
    )
    parser.add_argument(
        "--today",
        default=None,
        help="Override today's date (YYYY-MM-DD) for deterministic testing",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    path = Path(args.file)

    if not path.exists():
        print(f"INFO: {path} not found; skipping expiry check.")
        return 0

    if args.today:
        today = dt.date.fromisoformat(args.today)
    else:
        today = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date()

    warn_cutoff = today + dt.timedelta(days=args.warn_days)

    errors: list[str] = []
    warnings: list[str] = []

    lines = path.read_text(encoding="utf-8").splitlines()
    for lineno, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue

        # ข้ามคอมเมนต์ระดับหัวข้อที่ไม่ใช่ entry
        if stripped.startswith("#"):
            # ถ้าเป็นบรรทัดที่ระบุ ID แบบ comment เช่น "# CVE-2026-00000 exp:2027-03-31"
            candidate = stripped.lstrip("#").strip()
            if not RULE_RE.match(candidate):
                continue
            target_text = candidate
        else:
            target_text = stripped

        match = EXP_RE.search(target_text)
        if not match:
            errors.append(f"{path}:{lineno}: missing required exp:YYYY-MM-DD -> {raw_line}")
            continue

        exp_str = match.group(1)
        try:
            exp_date = dt.date.fromisoformat(exp_str)
        except ValueError:
            errors.append(f"{path}:{lineno}: invalid exp date '{exp_str}' -> {raw_line}")
            continue

        if exp_date < today:
            errors.append(f"{path}:{lineno}: EXPIRED on {exp_date} (today: {today}) -> {raw_line}")
        elif exp_date <= warn_cutoff:
            days_left = (exp_date - today).days
            warnings.append(
                f"{path}:{lineno}: expiring in {days_left}d ({exp_date}) -> {raw_line}"
            )

    for w in warnings:
        print(f"::warning::{w}")

    for e in errors:
        print(f"::error::{e}")

    if errors:
        print(f"Found {len(errors)} expired/invalid .trivyignore entries.")
        return 1

    print(f"OK: Checked {path} against {today} ({len(warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
