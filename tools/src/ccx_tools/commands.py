"""Core implementations for all 9 utility commands (stdlib-only)."""
from __future__ import annotations

import csv
import json
import re
import shutil
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path
from time import perf_counter

DEFAULT_EXCLUDES = {
    ".git",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    ".next",
    "dist",
    "build",
    ".ruff_cache",
    ".pytest_cache",
    ".mypy_cache",
}

FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.DOTALL)
MOC_TYPE_RE = re.compile(r"(?im)^type\s*:\s*['\"]?moc['\"]?\s*$")
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)

SECRET_PATTERNS: dict[str, re.Pattern[str]] = {
    "API Key": re.compile(
        r"(?i)(api[_-]?key|secret|token)\s*[:=]\s*['\"][A-Za-z0-9\-_]{20,}['\"]"
    ),
    "Private Key": re.compile(r"-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----"),
    "GitHub Token": re.compile(r"\bgh[porsu]_[A-Za-z0-9]{36,}\b"),
    "Slack Webhook": re.compile(r"https://hooks\.slack\.com/services/[A-Za-z0-9/_-]+"),
}

CLEANUP_FILE_PATTERNS = ("*.pyc", "*.pyo", "*.tmp", ".DS_Store")
CLEANUP_DIR_NAMES = {"__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache"}
PROTECTED_DIRS = {".git", "node_modules", ".venv", "venv"}


def human_readable_size(size_bytes: int) -> str:
    value = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{int(value)} B" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{size_bytes} B"


def cmd_tree(root: Path, max_depth: int, excludes: set[str]) -> int:
    resolved = root.resolve()
    print(f"📂 {resolved}\n")

    def _walk(directory: Path, prefix: str, depth: int) -> None:
        if depth <= 0:
            return
        try:
            entries = list(directory.iterdir())
        except PermissionError:
            print(f"{prefix}└── [permission denied]")
            return

        items = sorted(
            (p for p in entries if p.name not in excludes and not p.name.startswith(".")),
            key=lambda x: (not x.is_dir(), x.name.lower()),
        )
        for i, item in enumerate(items):
            is_last = i == len(items) - 1
            connector = "└── " if is_last else "├── "
            suffix = "/" if item.is_dir() else ""
            print(f"{prefix}{connector}{item.name}{suffix}")
            if item.is_dir() and not item.is_symlink():
                extension = "    " if is_last else "│   "
                _walk(item, prefix + extension, depth - 1)

    _walk(resolved, "", max_depth)
    return 0


def cmd_stats(root: Path, excludes: set[str]) -> int:
    resolved = root.resolve()
    stats: dict[str, dict[str, int]] = defaultdict(lambda: {"count": 0, "size": 0})

    for path in resolved.rglob("*"):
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

    print(f"📊 สถิติโฟลเดอร์: {resolved}\n")
    for ext in sorted(stats.keys()):
        print(
            f"{ext:18} {stats[ext]['count']:>6} ไฟล์  "
            f"{human_readable_size(stats[ext]['size']):>10}"
        )

    total_files = sum(s["count"] for s in stats.values())
    total_size = sum(s["size"] for s in stats.values())
    print("=" * 48)
    print(f"รวมทั้งหมด: {total_files} ไฟล์  {human_readable_size(total_size)}")
    return 0


def cmd_search(
    root: Path,
    keyword: str,
    extensions: set[str],
    excludes: set[str],
    use_regex: bool,
) -> int:
    resolved = root.resolve()
    pattern = re.compile(keyword, re.IGNORECASE) if use_regex else None
    needle = keyword.lower()
    results: list[tuple[Path, int, str]] = []

    for path in resolved.rglob("*"):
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

    if not results:
        print(f"❌ ไม่พบ '{keyword}'")
        return 0

    print(f"🔍 พบ '{keyword}' ใน {len(results)} ตำแหน่ง:\n")
    for path, ln, line in results:
        print(f"📄 {path.relative_to(resolved)}:{ln}\n   {line[:200]}")
    return 0


def _is_moc_note(content: str) -> bool:
    match = FRONTMATTER_RE.match(content)
    if not match:
        return False
    return bool(MOC_TYPE_RE.search(match.group(1)))


def cmd_index(vault: Path, output: Path | None) -> int:
    resolved_vault = vault.resolve()
    out_file = (output or resolved_vault / "INDEX_AUTO.md").resolve()

    mocs: list[str] = []
    notes: list[str] = []

    for md_file in sorted(resolved_vault.rglob("*.md")):
        if any(part.startswith(".") for part in md_file.parts) or md_file.is_symlink():
            continue
        if md_file.resolve() == out_file:
            continue
        try:
            content = md_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        if _is_moc_note(content):
            mocs.append(md_file.stem)
        else:
            notes.append(md_file.stem)

    lines = ["# 🗺️ สารบัญรวม", ""]
    if mocs:
        lines.append("## 📌 MOCs / ดัชนีหลัก")
        lines.extend(f"- [[{title}]]" for title in mocs)
        lines.append("")
    if notes:
        lines.append("## 📄 หมายเหตุทั้งหมด")
        lines.extend(f"- [[{title}]]" for title in notes)

    out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"✅ บันทึกสารบัญที่: {out_file}")
    return 0


def cmd_links(vault: Path, strict: bool) -> int:
    resolved_vault = vault.resolve()
    md_files = [
        f
        for f in resolved_vault.rglob("*.md")
        if not any(part.startswith(".") for part in f.parts) and not f.is_symlink()
    ]
    by_stem = {f.stem.lower() for f in md_files}
    by_rel = {f.relative_to(resolved_vault).with_suffix("").as_posix().lower() for f in md_files}

    broken: list[tuple[str, str]] = []
    for md_file in md_files:
        try:
            raw = md_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        stripped = FENCED_CODE_RE.sub("", raw)
        rel_source = md_file.relative_to(resolved_vault).as_posix()

        for match in WIKILINK_RE.finditer(stripped):
            target = match.group(1).strip().lstrip("/")
            key = target.lower()
            if key not in by_stem and key not in by_rel:
                broken.append((rel_source, target))

    if broken:
        print(f"⚠️ พบลิงก์เสีย {len(broken)} รายการ:\n")
        for source, target in broken:
            print(f"  ใน '{source}' → [[{target}]]")
        return 1 if strict else 0

    print("✅ ไม่พบลิงก์เสีย")
    return 0


def cmd_probe(url: str, method: str, data_raw: str | None, timeout: float) -> int:
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    payload = None
    if data_raw is not None:
        payload = json.dumps(json.loads(data_raw)).encode("utf-8")

    start = perf_counter()
    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method=method.upper())
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            latency_ms = (perf_counter() - start) * 1000
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                body = json.dumps(json.loads(raw), ensure_ascii=False, indent=2)
            except json.JSONDecodeError:
                body = raw
            cache_ctl = resp.headers.get("Cache-Control", "-")
            print(f"✅ {resp.status} | ⏱️ {latency_ms:.1f}ms | Cache-Control: {cache_ctl}")
            print(body[:1000])
            return 0 if resp.status < 400 else 1
    except urllib.error.HTTPError as exc:
        latency_ms = (perf_counter() - start) * 1000
        err_body = exc.read().decode("utf-8", errors="replace")
        print(f"❌ {exc.code} {exc.reason} | ⏱️ {latency_ms:.1f}ms")
        print(err_body[:1000])
        return 1
    except Exception as exc:
        print(f"❌ {type(exc).__name__}: {exc}")
        return 1


def cmd_csv_summary(file_path: Path | None, sample_rows: int = 3) -> int:
    target = file_path or next(Path.cwd().glob("*.csv"), None)
    if target is None or not target.exists():
        print("⚠️ ไม่พบไฟล์ .csv")
        return 0

    resolved = target.resolve()
    with resolved.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        headers = next(reader, [])
        samples: list[list[str]] = []
        row_count = 0
        for row in reader:
            row_count += 1
            if len(samples) < sample_rows:
                samples.append(row)

    print(f"📊 {resolved.name}")
    print(f"คอลัมน์: {len(headers)} | แถวข้อมูล: {row_count}")
    print(f"หัวตาราง: {', '.join(headers)}\n")
    if samples:
        print(f"🔹 ตัวอย่าง {len(samples)} แถวแรก:")
        for row in samples:
            print("  | " + " | ".join(str(c)[:24].replace("\n", " ") for c in row))
    return 0


def cmd_secrets(
    root: Path,
    files: list[Path] | None,
    as_json: bool,
    strict: bool,
    max_bytes: int = 1_000_000,
) -> int:
    resolved_root = root.resolve()
    targets: list[Path]

    if files:
        targets = [p.resolve() for p in files if p.exists() and p.is_file() and not p.is_symlink()]
    else:
        targets = [
            p
            for p in resolved_root.rglob("*")
            if not any(part in DEFAULT_EXCLUDES for part in p.parts)
            and p.is_file()
            and not p.is_symlink()
        ]

    findings: list[dict[str, object]] = []
    for path in targets:
        try:
            if path.stat().st_size > max_bytes:
                continue
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, PermissionError, OSError):
            continue

        try:
            rel = path.relative_to(resolved_root).as_posix()
        except ValueError:
            rel = path.as_posix()

        for line_no, line in enumerate(text.splitlines(), 1):
            for name, pattern in SECRET_PATTERNS.items():
                if pattern.search(line):
                    findings.append({"file": rel, "line": line_no, "type": name})

    if as_json:
        print(json.dumps({"count": len(findings), "findings": findings}, ensure_ascii=False, indent=2))
    elif findings:
        print(f"⚠️ พบสิ่งที่อาจเป็นความลับ {len(findings)} รายการ")
        print("  - รายละเอียดถูกปกปิดเพื่อความปลอดภัย (ใช้โหมด JSON หากต้องการประมวลผลต่ออย่างระมัดระวัง)")
    else:
        print("✅ ไม่พบรูปแบบที่น่าสงสัย")

    return 1 if (strict and findings) else 0


def cmd_cleanup(root: Path, apply: bool, yes: bool) -> int:
    resolved = root.resolve()

    def _collect(execute: bool) -> list[str]:
        removed: list[str] = []
        for path in resolved.rglob("*"):
            if any(part in PROTECTED_DIRS for part in path.parts) or path.is_symlink():
                continue
            rel = path.relative_to(resolved).as_posix()
            if path.is_dir() and path.name in CLEANUP_DIR_NAMES:
                if execute:
                    shutil.rmtree(path, ignore_errors=True)
                removed.append(f"{rel}/")
            elif path.is_file() and (
                path.name in CLEANUP_FILE_PATTERNS
                or any(path.match(pat) for pat in CLEANUP_FILE_PATTERNS)
            ):
                if execute:
                    path.unlink(missing_ok=True)
                removed.append(rel)
        return sorted(set(removed))

    preview = _collect(execute=False)
    print(f"🧹 พบ {len(preview)} รายการ:")
    for item in preview[:20]:
        print(f"  - {item}")
    if len(preview) > 20:
        print(f"  ... และอีก {len(preview) - 20} รายการ")

    if not apply:
        print("\nℹ️ โหมด dry-run เท่านั้น (ใส่ --apply เพื่อลบจริง)")
        return 0

    if not yes:
        confirm = input("\n⚠️ ยืนยันการลบ? (yes/y): ").strip().lower()
        if confirm not in ("yes", "y"):
            print("❌ ยกเลิก")
            return 0

    deleted = _collect(execute=True)
    print(f"\n✅ ลบแล้ว {len(deleted)} รายการ")
    return 0
