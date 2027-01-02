#!/usr/bin/env sh
set -eu

COMMIT_MSG="$(git log -1 --pretty=%s 2>/dev/null || true)"

# 1. ข้าม build สำหรับ release commits ของ semantic-release / bot
case "$COMMIT_MSG" in
  "chore(release):"*)
    echo "Skipping Vercel build: release commit ($COMMIT_MSG)"
    exit 0
    ;;
esac

# 2. หากเป็น shallow clone ให้ดึงประวัติเพิ่มเล็กน้อยเพื่อเทียบ diff ได้แม่นยำ
if ! git rev-parse --verify HEAD~1 >/dev/null 2>&1; then
  git fetch --depth=2 origin HEAD >/dev/null 2>&1 || true
fi

# 3. ตรวจรายการไฟล์ที่เปลี่ยนเทียบกับ commit ก่อนหน้า
if git rev-parse --verify HEAD~1 >/dev/null 2>&1; then
  CHANGED_FILES="$(git diff --name-only HEAD~1 HEAD)"
else
  CHANGED_FILES=""
fi

if [ -n "$CHANGED_FILES" ]; then
  NON_DOC_CHANGES="$(
    printf '%s\n' "$CHANGED_FILES" | grep -vE \
      '^(CHANGELOG\.md|README\.md|docs/|\.github/|\.githooks/|release\.config\.(js|cjs|mjs)|\.releaserc(\.(json|ya?ml))?)$' \
      || true
  )"
  if [ -z "$NON_DOC_CHANGES" ]; then
    echo "Skipping Vercel build: only docs/changelog/release config changed."
    exit 0
  fi
fi

echo "Proceeding with Vercel build."
exit 1
