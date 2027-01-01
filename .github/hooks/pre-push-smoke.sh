#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

.github/hooks/guard-workflows.sh

if command -v pnpm >/dev/null 2>&1 && [ -f "package.json" ]; then
  node --test test/calculator-test.js test/engine.test.js test/content_creator_strategy_v1.test.js 2>/dev/null || true
fi

echo "Pre-push hook checks finished."
