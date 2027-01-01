#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

if [ -d ".github/workflows" ]; then
  if grep -rnE "setup-python@v[123]($|[^0-9])" .github/workflows; then
    echo "::error::Found deprecated setup-python action in .github/workflows"
    exit 1
  fi
fi

if [ -d "test" ] && find test -maxdepth 2 -type f -name "setup-python@v3*" | grep -q .; then
  echo "::error::Remove stray 'setup-python@v3...' file from test/"
  exit 1
fi

python3 - <<'PY'
import pathlib
import sys

pages_dir = pathlib.Path("pages")
app_dir = pathlib.Path("app")
errors = []

if pages_dir.is_dir():
    index_html = pages_dir / "index.html"
    index_code = [
        p for ext in ("tsx", "ts", "jsx", "js")
        if (p := pages_dir / f"index.{ext}").exists()
    ]
    if index_html.exists() and index_code:
        print(f"::warning::Conflicting index files in pages/: {index_html}, {', '.join(map(str, index_code))}")

    api_dir = pages_dir / "api"
    pages_health = [p for p in api_dir.rglob("*") if p.is_file() and p.stem == "health"] if api_dir.is_dir() else []
else:
    pages_health = []

app_health = [
    p for p in (
        app_dir / "api" / "health" / "route.ts",
        app_dir / "api" / "health" / "route.js",
        app_dir / "api" / "health.ts",
        app_dir / "api" / "health.js",
    )
    if p.exists()
] if app_dir.is_dir() else []

if len(pages_health) > 1:
    errors.append("Duplicate health endpoints in pages/api/: " + ", ".join(map(str, pages_health)))
if pages_health and app_health:
    print("::warning::Duplicate /api/health across Pages Router and App Router")

if errors:
    for e in errors:
        print(f"::error::{e}")
    sys.exit(1)
PY

echo "Hook guard-workflows passed."
