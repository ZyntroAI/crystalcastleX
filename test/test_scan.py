import os
import tempfile
from pathlib import Path
import subprocess
import json
import pytest
from scripts.scan_paths import find_abs_paths_in_text, parse_codeowners, match_codeowners, scan_repo

def test_find_abs_paths_basic():
    text = "Please check /etc/nginx/nginx.conf and https://example.com/page"
    hits = find_abs_paths_in_text(text)
    assert "/etc/nginx/nginx.conf" in hits
    # URL should not be included
    assert not any(h.startswith("http") for h in hits)

def test_codeowners_parse_and_match(tmp_path):
    co = tmp_path / "CODEOWNERS"
    co.write_text("/src/ @alice @bob
/docs/* @docowner
")
    entries = parse_codeowners(co)
    owners = match_codeowners("src/app/main.py", entries)
    assert "alice" in owners and "bob" in owners
    owners2 = match_codeowners("docs/readme.md", entries)
    assert "docowner" in owners2

def test_scan_integration(tmp_path):
    repo = tmp_path
    # create files
    (repo / "app").mkdir()
    f = repo / "app" / "script.py"
    f.write_text('CONFIG = "/etc/app/conf.yml"
# example /home/user/test
')
    (repo / "CODEOWNERS").write_text("/app/ @appteam
")
    entries = parse_codeowners(repo / "CODEOWNERS")
    results = scan_repo(repo, entries)
    assert "app/script.py" in results
    entries_for_file = results["app/script.py"]
    assert any("/etc/app/conf.yml" in hit for (_, _line, hit, _owners) in entries_for_file)
    # owners attached
    assert any("appteam" in owners for (_, _line, _hit, owners) in entries_for_file)

from __future__ import annotations

import ast
from pathlib import Path
import re

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("github_pat", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("openai_key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("private_key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")),
)

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".next", "dist"}


def scan_secrets(root: Path) -> list[str]:
    findings: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".ttf", ".lock"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                findings.append(f"{path}: potential {label}")
    return findings


def test_no_hardcoded_secrets_in_repo() -> None:
    root = Path(__file__).resolve().parent.parent
    assert scan_secrets(root) == []


def test_alembic_migrations_have_upgrade_and_downgrade() -> None:
    root = Path(__file__).resolve().parent.parent
    for mig in root.rglob("alembic/versions/*.py"):
        tree = ast.parse(mig.read_text(encoding="utf-8"))
        funcs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        assert {"upgrade", "downgrade"}.issubset(funcs), f"Missing upgrade/downgrade in {mig}"
