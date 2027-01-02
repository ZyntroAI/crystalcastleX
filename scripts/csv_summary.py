#!/usr/bin/env python3
"""อ่าน CSV แบบ streaming และสรุปจำนวนแถว/คอลัมน์"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path


def summarize_csv(file_path: Path, sample_rows: int = 3) -> None:
    if not file_path.exists():
        print(f"❌ ไม่พบไฟล์: {file_path}")
        return

    with file_path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        headers = next(reader, [])
        samples: list[list[str]] = []
        row_count = 0
        for row in reader:
            row_count += 1
            if len(samples) < sample_rows:
                samples.append(row)

    print(f"📊 {file_path.name}")
    print(f"คอลัมน์: {len(headers)} | แถวข้อมูล: {row_count}")
    print(f"หัวตาราง: {', '.join(headers)}\n")
    if samples:
        print(f"🔹 ตัวอย่าง {len(samples)} แถวแรก:")
        for row in samples:
            print("  | " + " | ".join(str(c)[:24].replace("\n", " ") for c in row))


def main() -> None:
    parser = argparse.ArgumentParser(description="สรุปข้อมูล CSV")
    parser.add_argument("file", nargs="?", type=Path)
    args = parser.parse_args()

    target = args.file or next(Path.cwd().glob("*.csv"), None)
    if not target:
        print("⚠️ ไม่พบไฟล์ .csv")
        return
    summarize_csv(target.resolve())


if __name__ == "__main__":
    main()
