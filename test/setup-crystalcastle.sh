#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "[CrystalCastle] Checking required tools..."
for cmd in git node pnpm python3; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "::error::Missing required command: $cmd" >&2
    exit 1
  fi
done

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp ".env.example" ".env"
  echo "[CrystalCastle] Created .env from .env.example (fill secrets before running live checks)."
fi

echo "[CrystalCastle] Installing Node dependencies..."
pnpm install --frozen-lockfile

if [ -d "backend" ] || [ -f "pyproject.toml" ]; then
  echo "[CrystalCastle] Checking Python tooling..."
  python3 -m pip --version >/dev/null 2>&1 || true
fi

echo "[CrystalCastle] Running baseline checks..."
pnpm --filter "@repo/web..." typecheck || true
echo "[CrystalCastle] Setup complete."
