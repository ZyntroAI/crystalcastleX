"""CLI entrypoint for ccx-tools."""
from __future__ import annotations

import argparse
from pathlib import Path

from ccx_tools.commands import (
    DEFAULT_EXCLUDES,
    cmd_cleanup,
    cmd_csv_summary,
    cmd_index,
    cmd_links,
    cmd_probe,
    cmd_search,
    cmd_secrets,
    cmd_stats,
    cmd_tree,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ccx-tools", description="CrystalCastleX utility CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_tree = sub.add_parser("tree", help="1. แสดงโครงสร้างโฟลเดอร์")
    p_tree.add_argument("--root", type=Path, default=Path.cwd())
    p_tree.add_argument("--depth", type=int, default=4)
    p_tree.add_argument("--exclude", nargs="*", default=[])

    p_stats = sub.add_parser("stats", help="2. นับจำนวนไฟล์และขนาดรวม")
    p_stats.add_argument("--root", type=Path, default=Path.cwd())
    p_stats.add_argument("--exclude", nargs="*", default=[])

    p_search = sub.add_parser("search", help="3. ค้นหาข้อความในไฟล์")
    p_search.add_argument("keyword")
    p_search.add_argument("--root", type=Path, default=Path.cwd())
    p_search.add_argument("--ext", nargs="*", default=[".py", ".md", ".txt", ".ts", ".tsx", ".json"])
    p_search.add_argument("--regex", action="store_true")

    p_index = sub.add_parser("index", help="4. สร้างสารบัญ Markdown/Obsidian")
    p_index.add_argument("--vault", type=Path, default=Path.cwd())
    p_index.add_argument("--output", type=Path, default=None)

    p_links = sub.add_parser("links", help="5. ตรวจ wikilink เสียใน Markdown")
    p_links.add_argument("--vault", type=Path, default=Path.cwd())
    p_links.add_argument("--strict", action="store_true")

    p_probe = sub.add_parser("probe", help="6. ทดสอบ HTTP endpoint พร้อม latency")
    p_probe.add_argument("url", nargs="?", default="https://httpbin.org/get")
    p_probe.add_argument("--method", default="GET")
    p_probe.add_argument("--data", default=None)
    p_probe.add_argument("--timeout", type=float, default=30.0)

    p_csv = sub.add_parser("csv-summary", help="7. สรุปข้อมูล CSV")
    p_csv.add_argument("file", nargs="?", type=Path, default=None)

    p_secrets = sub.add_parser("secrets", help="8. สแกนหา secret ในโค้ด")
    p_secrets.add_argument("--root", type=Path, default=Path.cwd())
    p_secrets.add_argument("files", nargs="*", type=Path)
    p_secrets.add_argument("--json", action="store_true")
    p_secrets.add_argument("--strict", action="store_true")

    p_cleanup = sub.add_parser("cleanup", help="9. ลบไฟล์แคช/ชั่วคราว")
    p_cleanup.add_argument("--root", type=Path, default=Path.cwd())
    p_cleanup.add_argument("--apply", action="store_true")
    p_cleanup.add_argument("--yes", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "tree":
        return cmd_tree(args.root, args.depth, DEFAULT_EXCLUDES | set(args.exclude))
    if args.command == "stats":
        return cmd_stats(args.root, DEFAULT_EXCLUDES | set(args.exclude))
    if args.command == "search":
        exts = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in args.ext}
        return cmd_search(args.root, args.keyword, exts, DEFAULT_EXCLUDES, args.regex)
    if args.command == "index":
        return cmd_index(args.vault, args.output)
    if args.command == "links":
        return cmd_links(args.vault, args.strict)
    if args.command == "probe":
        return cmd_probe(args.url, args.method, args.data, args.timeout)
    if args.command == "csv-summary":
        return cmd_csv_summary(args.file)
    if args.command == "secrets":
        return cmd_secrets(args.root, args.files or None, args.json, args.strict)
    if args.command == "cleanup":
        return cmd_cleanup(args.root, args.apply, args.yes)

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
