#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PY_FILES=(
  "scripts/check-trivyignore-expiry.py"
  "scripts/test_check_trivyignore_expiry.py"
  "scripts/check-docs.py"
  "scripts/test_check_docs.py"
)
NODE_FILES=(
  "scripts/trivyignore-issue-helper.mjs"
  "scripts/trivyignore-issue-helper.test.mjs"
)

echo "==> [Node] Syntax check & unit tests"
node --check "${NODE_FILES[@]}"
node --test scripts/trivyignore-issue-helper.test.mjs

echo "==> [Python] Ruff lint & format check"
ruff check --config scripts/pyproject.toml "${PY_FILES[@]}"
ruff format --check --config scripts/pyproject.toml "${PY_FILES[@]}"

echo "==> [Python] Pyright typecheck"
pyright -p scripts/pyrightconfig.json

echo "==> [Python] Pytest"
pytest scripts/test_check_trivyignore_expiry.py scripts/test_check_docs.py -v
