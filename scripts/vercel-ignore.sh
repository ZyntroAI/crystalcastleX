#!/usr/bin/env bash
set -euo pipefail

# Usage: bash scripts/vercel-ignore.sh <pkg-name> <path1> [path2 ...]
shift
PATHS=("$@")

# Build เสมอหากเทียบ commit ไม่ได้ (เช่น shallow clone / commit แรก)
if [ -z "${VERCEL_GIT_PREVIOUS_SHA:-}" ] || ! git cat-file -e "${VERCEL_GIT_PREVIOUS_SHA}^{commit}" 2>/dev/null; then
  exit 1
fi

# ตรวจว่ามีการแก้ไฟล์ในแอปหรือ shared packages ที่อ้างถึงหรือไม่
if git diff --quiet "${VERCEL_GIT_PREVIOUS_SHA}" "${VERCEL_GIT_COMMIT_SHA:-HEAD}" -- "${PATHS[@]}"; then
  echo "No relevant changes for ${PATHS[*]}; skipping build."
  exit 0 # 0 = cancel / ignore build
fi

exit 1 # 1 = proceed with build
