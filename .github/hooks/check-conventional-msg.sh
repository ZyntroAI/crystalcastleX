#!/usr/bin/env bash
set -euo pipefail

MSG_FILE="${1:-}"
if [ -z "$MSG_FILE" ] || [ ! -f "$MSG_FILE" ]; then
  echo "Usage: $0 <commit-msg-file>" >&2
  exit 1
fi

FIRST_LINE="$(head -n 1 "$MSG_FILE" | tr -d '\r')"

if [[ "$FIRST_LINE" =~ ^(Merge|Revert|fixup!|squash!) ]]; then
  exit 0
fi

PATTERN='^(feat|fix|chore|docs|refactor|test|ci|perf|build|style)(\([a-z0-9._/-]+\))?!?: .{1,100}$'
if ! [[ "$FIRST_LINE" =~ $PATTERN ]]; then
  echo "Commit message does not match Conventional Commits:" >&2
  echo "  $FIRST_LINE" >&2
  echo "Example: feat(api): add sha header to /api/health" >&2
  exit 1
fi
